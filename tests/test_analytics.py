import json
import unittest
from datetime import date
from decimal import Decimal
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

import analytics


REFERENCE_DATE = date(2026, 12, 9)
APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
HEADER = "order_id,days_ago,category,region,revenue\n"
YESTERDAY_REFERENCES = {
    "All regions": ("1562.71", 15, "104.18"),
    "Bavaria": ("1053.12", 7, "150.45"),
    "North Rhine-Westphalia": ("269.99", 3, "90.00"),
    "Hesse": ("40.02", 1, "40.02"),
    "Berlin": ("199.58", 4, "49.90"),
}
REGIONAL_30_DAY_REVENUE = {
    "Bavaria": 10565.31,
    "North Rhine-Westphalia": 11158.42,
    "Hesse": 7100.49,
    "Berlin": 4318.66,
}


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        source = StringIO(
            HEADER
            + "1001,1,Supplements,Bavaria,10.10\n"
            + "1002,1,Equipment,Berlin,24.30\n"
            + "1003,2,Equipment,Bavaria,35.00\n"
            + "1004,30,Sportswear,Berlin,50.00\n"
            + "1005,31,Accessories,Bavaria,8.00\n"
        )
        self.orders = analytics.load_sales(REFERENCE_DATE, source)
        self.dates = analytics.completed_days(REFERENCE_DATE, 30)

    def test_yesterday_kpis(self):
        yesterday = self.dates[-1]
        orders = analytics.filter_dates(self.orders, yesterday, yesterday)
        self.assertEqual(list(orders["order_id"]), [1001, 1002])
        self.assertEqual(
            analytics.calculate_kpis(orders), (Decimal("34.40"), 2, Decimal("17.20"))
        )

    def test_empty_selection_returns_zero_kpis_and_charts(self):
        orders = analytics.filter_region(self.orders, "Hesse")
        self.assertTrue(orders.empty)
        self.assertEqual(analytics.calculate_kpis(orders), (Decimal(0), 0, Decimal(0)))
        self.assertEqual(list(analytics.daily_revenue(orders, self.dates)["revenue_eur"]), [0] * 30)
        self.assertEqual(list(analytics.category_revenue(orders)["revenue_eur"]), [0] * 4)

    def test_region_filter(self):
        orders = analytics.filter_region(self.orders, "Berlin")
        self.assertEqual(list(orders["order_id"]), [1002, 1004])

    def test_all_regions(self):
        pd.testing.assert_frame_equal(
            analytics.filter_region(self.orders, "All regions"), self.orders
        )

    def test_exact_30_day_window_and_current_day_excluded(self):
        current_day_order = self.orders.iloc[:1].assign(date=pd.Timestamp("2026-12-09"))
        orders = pd.concat([current_day_order, self.orders], ignore_index=True)
        self.assertEqual(len(self.dates), 30)
        self.assertEqual(self.dates[0], pd.Timestamp("2026-11-09"))
        self.assertEqual(self.dates[-1], pd.Timestamp("2026-12-08"))
        selected = analytics.filter_dates(orders, self.dates[0], self.dates[-1])
        self.assertEqual(list(selected["order_id"]), [1001, 1002, 1003, 1004])

    def test_daily_revenue_aggregation_sorting_and_missing_days(self):
        chart = analytics.daily_revenue(self.orders, self.dates)
        self.assertEqual(list(chart["date"]), list(self.dates))
        self.assertTrue(chart["date"].is_monotonic_increasing)
        revenue = chart.set_index("date")["revenue_eur"]
        self.assertEqual(revenue.loc["2026-11-09"], 50.00)
        self.assertEqual(revenue.loc["2026-12-06"], 0.00)
        self.assertEqual(revenue.loc["2026-12-07"], 35.00)
        self.assertAlmostEqual(revenue.loc["2026-12-08"], 34.40, places=2)

    def test_category_aggregation_and_shared_chart_period(self):
        orders = analytics.filter_dates(self.orders, self.dates[0], self.dates[-1])
        daily = analytics.daily_revenue(orders, self.dates)
        categories = analytics.category_revenue(orders)
        self.assertEqual(
            list(categories["category"]), ["Equipment", "Sportswear", "Supplements", "Accessories"]
        )
        self.assertEqual(list(categories["revenue_eur"]), [59.30, 50.00, 10.10, 0.00])
        self.assertAlmostEqual(daily["revenue_eur"].sum(), 119.40, places=2)
        self.assertAlmostEqual(categories["revenue_eur"].sum(), 119.40, places=2)

    def test_month_and_year_boundaries(self):
        for today, start, yesterday in (
            (date(2024, 3, 1), "2024-01-31", "2024-02-29"),
            (date(2027, 1, 1), "2026-12-02", "2026-12-31"),
        ):
            with self.subTest(today=today):
                dates = analytics.completed_days(today, 30)
                self.assertEqual((dates[0], dates[-1]), (pd.Timestamp(start), pd.Timestamp(yesterday)))
                source = StringIO(HEADER + "1001,1,Equipment,Berlin,40.00\n")
                self.assertEqual(analytics.load_sales(today, source)["date"].iloc[0], dates[-1])

    def test_empty_csv_and_invalid_header(self):
        for csv_text, message in (
            ("", "CSV is empty"),
            (HEADER, "contains no orders"),
            ("order_id,days_ago\n1001,1\n", "header must be"),
            ("order_id,days_ago,category,region,region\n", "header must be"),
            ("days_ago,order_id,category,region,revenue\n", "header must be"),
            ("order_id,days_ago,category,region,revenue,extra\n", "header must be"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    analytics.load_sales(REFERENCE_DATE, StringIO(csv_text))

    def test_extra_and_missing_fields_are_rejected(self):
        for row, width in (
            ("extra,1001,1,Equipment,Berlin,40.00\n", 6),
            ("1001,1,Equipment,Berlin,40.00,extra\n", 6),
            ("1001,1,Equipment,Berlin\n", 4),
        ):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, f"line 2 must have 5 fields, found {width}"):
                    analytics.load_sales(REFERENCE_DATE, StringIO(HEADER + row))

    def test_quoted_fields_are_accepted(self):
        quoted_header = '"order_id","days_ago","category","region","revenue"\r\n'
        source = StringIO(quoted_header + '"1001","1","Equipment","Berlin","40.00"\r\n')
        orders = analytics.load_sales(REFERENCE_DATE, source)
        self.assertEqual(list(orders["region"]), ["Berlin"])
        self.assertEqual(analytics.calculate_kpis(orders), (Decimal("40.00"), 1, Decimal("40.00")))

    def test_malformed_quoting_is_rejected(self):
        source = StringIO(HEADER + '1001,1,Equipment,"Berlin,40.00\n')
        with self.assertRaisesRegex(ValueError, "Invalid CSV near line 2"):
            analytics.load_sales(REFERENCE_DATE, source)

    def test_invalid_csv_values(self):
        for row, message in (
            ("invalid,1,Equipment,Berlin,40.00", "order_id"),
            ("1001,1.5,Equipment,Berlin,40.00", "days_ago"),
            ("1001,91,Equipment,Berlin,40.00", "days_ago"),
            ("1001,1,Equipment,Berlin,invalid", "revenue"),
            ("1001,1,Equipment,Berlin,0.00", "positive revenue"),
            ("1001,1,Equipment,,40.00", "unknown category or region"),
        ):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, message):
                    analytics.load_sales(REFERENCE_DATE, StringIO(HEADER + row + "\n"))

    def test_overflow_inputs_are_rejected_before_cent_conversion(self):
        for revenue in ("350.01", "92233720368547758.07", "92233720368547758.08"):
            with self.subTest(revenue=revenue):
                source = StringIO(
                    HEADER + f"1001,1,Equipment,Berlin,{revenue}\n"
                    "1002,1,Equipment,Berlin,0.01\n"
                )
                with self.assertRaisesRegex(ValueError, "must not exceed EUR 350.00"):
                    analytics.load_sales(REFERENCE_DATE, source)

    def test_total_cents_guard_and_exact_aggregation(self):
        csv_text = HEADER + "1001,1,Equipment,Berlin,350.00\n1002,1,Equipment,Berlin,0.01\n"
        # A lower technical limit makes the overflow guard testable with two plausible orders.
        with patch.object(analytics, "MAX_TOTAL_CENTS", 35_000):
            with self.assertRaisesRegex(ValueError, "Total sales revenue exceeds"):
                analytics.load_sales(REFERENCE_DATE, StringIO(csv_text))
        with patch.object(analytics, "MAX_TOTAL_CENTS", 35_001):
            orders = analytics.load_sales(REFERENCE_DATE, StringIO(csv_text))
        self.assertEqual(analytics.calculate_kpis(orders), (Decimal("350.01"), 2, Decimal("175.005")))
        self.assertEqual(analytics.daily_revenue(orders, self.dates)["revenue_eur"].sum(), 350.01)
        self.assertEqual(analytics.category_revenue(orders)["revenue_eur"].sum(), 350.01)


class CsvIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orders = analytics.load_sales(REFERENCE_DATE)
        cls.dates = analytics.completed_days(REFERENCE_DATE, 30)

    def test_all_90_days_and_last_30_days(self):
        self.assertEqual(analytics.calculate_kpis(self.orders)[:2], (Decimal("91086.22"), 900))
        window = analytics.filter_dates(self.orders, self.dates[0], self.dates[-1])
        self.assertEqual(analytics.calculate_kpis(window)[:2], (Decimal("33142.88"), 312))

    def test_yesterday_reference_kpis_for_all_selections(self):
        for region, (revenue, count, average) in YESTERDAY_REFERENCES.items():
            with self.subTest(region=region):
                regional_orders = analytics.filter_region(self.orders, region)
                yesterday = analytics.filter_dates(regional_orders, self.dates[-1], self.dates[-1])
                actual_revenue, actual_count, actual_average = analytics.calculate_kpis(yesterday)
                self.assertEqual(actual_revenue, Decimal(revenue))
                self.assertEqual(actual_count, count)
                self.assertEqual(f"{actual_average:.2f}", average)

    def test_both_charts_follow_the_region_and_match_the_window(self):
        for region, expected_revenue in {"All regions": 33142.88, **REGIONAL_30_DAY_REVENUE}.items():
            with self.subTest(region=region):
                regional_orders = analytics.filter_region(self.orders, region)
                window = analytics.filter_dates(regional_orders, self.dates[0], self.dates[-1])
                daily = analytics.daily_revenue(window, self.dates)
                categories = analytics.category_revenue(window)
                self.assertEqual(list(daily["date"]), list(self.dates))
                self.assertEqual(len(categories), 4)
                self.assertAlmostEqual(daily["revenue_eur"].sum(), expected_revenue, places=2)
                self.assertAlmostEqual(categories["revenue_eur"].sum(), expected_revenue, places=2)


class DashboardTests(unittest.TestCase):
    def test_dashboard_starts_shows_both_charts_and_updates_region_kpis(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(len(app.selectbox), 1)
        self.assertEqual(app.selectbox[0].label, "Region")
        self.assertEqual(app.selectbox[0].options, list(YESTERDAY_REFERENCES))
        self.assertEqual(app.selectbox[0].value, "All regions")
        self.assertEqual(
            [metric.label for metric in app.metric],
            ["Yesterday's Revenue", "Yesterday's Orders", "Yesterday's Average Order Value"],
        )
        charts = app.get("vega_lite_chart")
        self.assertEqual(len(charts), 2)
        line, bar = [json.loads(chart.proto.spec) for chart in charts]
        self.assertEqual(line["mark"]["type"], "line")
        self.assertEqual(line["encoding"]["x"]["scale"]["type"], "utc")
        self.assertEqual(bar["mark"]["type"], "bar")
        self.assertEqual(bar["encoding"]["x"]["title"], "Revenue (EUR)")
        self.assertEqual(bar["encoding"]["y"]["title"], "Product category")
        self.assertEqual(bar["encoding"]["y"]["sort"], "-x")
        for chart_spec in (line, bar):
            tooltip = chart_spec["encoding"]["tooltip"][-1]
            self.assertEqual(tooltip["title"], "Revenue (EUR)")
            self.assertEqual(tooltip["format"], ",.2f")

        default_chart_data = [self.chart_data(chart) for chart in charts]
        for region, (revenue, count, average) in YESTERDAY_REFERENCES.items():
            with self.subTest(region=region):
                app.selectbox[0].select(region).run()
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                self.assertEqual(
                    [metric.value for metric in app.metric],
                    [f"€{Decimal(revenue):,.2f}", str(count), f"€{average}"],
                )
                updated_charts = app.get("vega_lite_chart")
                self.assertEqual(len(updated_charts), 2)
                if region != "All regions":
                    for chart, default_data in zip(updated_charts, default_chart_data, strict=True):
                        self.assertNotEqual(self.chart_data(chart), default_data)

    @staticmethod
    def chart_data(chart):
        # Streamlit sends the two chart types' tables in different protobuf fields.
        return chart.proto.data.data or chart.proto.datasets[0].data.data

    def test_dashboard_handles_unavailable_sales_file(self):
        with patch.object(analytics, "load_sales", side_effect=FileNotFoundError):
            app = AppTest.from_file(str(APP_PATH)).run()
        self.assertFalse(app.exception)
        self.assertIn("Sales data is missing", app.error[0].value)

    def test_dashboard_explains_a_malformed_sales_record(self):
        source = StringIO(HEADER + "extra,1001,1,Equipment,Berlin,40.00\n")
        load_sales = analytics.load_sales
        with patch.object(
            analytics, "load_sales", side_effect=lambda reference_date: load_sales(reference_date, source)
        ):
            app = AppTest.from_file(str(APP_PATH)).run()
        self.assertFalse(app.exception)
        self.assertIn("line 2 must have 5 fields, found 6", app.error[0].value)

    def test_dashboard_shows_zero_when_a_region_has_no_orders(self):
        source = StringIO(HEADER + "1001,1,Equipment,Berlin,40.00\n")
        orders = analytics.load_sales(REFERENCE_DATE, source)
        with patch.object(analytics, "berlin_today", return_value=REFERENCE_DATE):
            with patch.object(analytics, "load_sales", return_value=orders):
                app = AppTest.from_file(str(APP_PATH)).run()
                app.selectbox[0].select("Hesse").run()
        self.assertFalse(app.exception)
        self.assertIn("no orders for the selected region", app.info[0].value)
        self.assertEqual([metric.value for metric in app.metric], ["€0.00", "0", "€0.00"])
        self.assertEqual(len(app.get("vega_lite_chart")), 2)


if __name__ == "__main__":
    unittest.main()
