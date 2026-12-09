"""Streamlit interface for the Commerce Analytics dashboard."""

from zoneinfo import ZoneInfoNotFoundError

import streamlit as st

import analytics


REVENUE_TOOLTIP = {
    "field": "revenue_eur", "type": "quantitative", "title": "Revenue (EUR)", "format": ",.2f",
}


def show_daily_revenue(daily):
    # ISO dates and a UTC display scale keep Berlin calendar labels stable in any browser.
    daily = daily.assign(date=daily["date"].dt.strftime("%Y-%m-%d"))
    st.vega_lite_chart(
        daily,
        {
            "mark": {"type": "line", "point": True},
            "encoding": {
                "x": {"field": "date", "type": "temporal", "title": "Date",
                      "scale": {"type": "utc"}, "axis": {"format": "%b %d"}},
                "y": {"field": "revenue_eur", "type": "quantitative", "title": "Revenue (EUR)"},
                "tooltip": [
                    {"field": "date", "type": "nominal", "title": "Date"},
                    REVENUE_TOOLTIP,
                ],
            },
        },
        width="stretch",
        height=280,
        alt="Daily revenue in euros for the selected region.",
    )


def show_category_revenue(categories):
    st.vega_lite_chart(
        categories,
        {
            "mark": {"type": "bar", "color": st.get_option("theme.primaryColor") or "#204673"},
            "encoding": {
                "x": {"field": "revenue_eur", "type": "quantitative", "title": "Revenue (EUR)"},
                "y": {"field": "category", "type": "nominal", "title": "Product category",
                      "sort": "-x"},
                "tooltip": [
                    {"field": "category", "type": "nominal", "title": "Product category"},
                    REVENUE_TOOLTIP,
                ],
            },
        },
        width="stretch",
        height=240,
        alt="Revenue in euros for each product category in the selected region.",
    )


def main():
    st.set_page_config(page_title="Commerce Analytics", layout="wide")
    with st.container(gap="xsmall"):
        st.title("Commerce Analytics")
        st.subheader("Store Performance Dashboard")
        st.caption(
            "Synthetic demo data. Dates are relative to the current date in Europe/Berlin "
            "and do not represent actual transactions."
        )

    try:
        reference_date = analytics.berlin_today()
        orders = analytics.load_sales(reference_date)
    except FileNotFoundError:
        st.error("Sales data is missing. Restore data/sales.csv and reload the dashboard.")
        return
    except ZoneInfoNotFoundError:
        st.error("Europe/Berlin time zone data is missing. Install the project requirements.")
        return
    except (OSError, UnicodeError):
        st.error("The sales CSV could not be read. Check that data/sales.csv is a valid UTF-8 CSV.")
        return
    except (ValueError, OverflowError) as error:
        st.error(f"Could not load sales data. {error}")
        return

    region = st.selectbox("Region", (analytics.ALL_REGIONS, *analytics.REGIONS), width=360)
    regional_orders = analytics.filter_region(orders, region)

    dates = analytics.completed_days(reference_date, 30)
    yesterday = dates[-1]
    yesterday_orders = analytics.filter_dates(regional_orders, yesterday, yesterday)
    chart_orders = analytics.filter_dates(regional_orders, dates[0], yesterday)
    if regional_orders.empty:
        st.info("There are no orders for the selected region.")
    elif chart_orders.empty:
        st.info("There are no orders in the last 30 completed days.")
    elif yesterday_orders.empty:
        st.info("There were no orders yesterday for this selection.")

    st.caption(f"Yesterday · {yesterday:%b %d, %Y}")
    revenue, order_count, average_order_value = analytics.calculate_kpis(yesterday_orders)
    revenue_card, orders_card, average_card = st.columns(3)
    revenue_card.metric("Yesterday's Revenue", f"€{revenue:,.2f}", border=True)
    orders_card.metric("Yesterday's Orders", f"{order_count:,}", border=True)
    average_card.metric("Yesterday's Average Order Value", f"€{average_order_value:,.2f}", border=True)

    period = f"Last 30 completed days · {dates[0]:%b %d, %Y} to {yesterday:%b %d, %Y}"
    st.subheader("Daily Revenue")
    st.caption(period)
    show_daily_revenue(analytics.daily_revenue(chart_orders, dates))

    st.subheader("Revenue by Product Category")
    st.caption(period)
    show_category_revenue(analytics.category_revenue(chart_orders))


if __name__ == "__main__":
    main()
