# AI prompt for synthetic data generation

The block below reproduces the complete German Phase 2 request supplied to OpenAI Codex and used to implement the generator and produce the CSV. ChatGPT prepared the development plan and data-generation prompt, as reported by the project owner. The earlier ChatGPT conversation was unavailable to Codex.

## Prompt

```text
Phase 1 wurde erfolgreich abgeschlossen.

Beginne jetzt ausschließlich mit Phase 2:
Generierung und Validierung synthetischer Verkaufsdaten.

PROJEKTKONTEXT

Arbeitsverzeichnis:
C:\Users\jmmbu\OneDrive\Desktop\Worksheet_9\ecs-kpi-dashboard

Repository:
jmmbuchner-design/ecs-kpi-dashboard

Branch: main
Python: 3.13.7

Lies zuerst:
- AGENTS.md
- PROJECT_STATUS.md
- README.md
- AI_USAGE.md

Überprüfe erneut den Projektpfad und den Git-Remote.

Verwende ausschließlich den Interpreter der bestehenden
lokalen virtuellen Python-Umgebung:

.\.venv\Scripts\python.exe

Installiere keine zusätzlichen Bibliotheken für diese
Phase, sofern sie nicht zwingend erforderlich sind.
Bevorzuge die Python-Standardbibliothek.

WORKSHEET-ANFORDERUNG

"Please generate the dummy data (at least 500 data
entries) with an AI tool of your choice."

Der vollständige tatsächlich verwendete
Datengenerierungs-Prompt muss für die spätere Abgabe
dokumentiert werden.

DATENSATZ

Erstelle einen synthetischen Verkaufsdatensatz für einen
fiktiven Sport- und Fitness-Onlineshop.

Generiere exakt 900 Bestellungen über 90 abgeschlossene
Kalendertage.

Jede Zeile repräsentiert genau eine Bestellung.

Verwende folgende CSV-Spalten in dieser Reihenfolge:

order_id
days_ago
category
region
revenue

ORDER ID

- Positive, eindeutige Bestellnummern.
- Beginne bei 1001.
- Keine Duplikate.

DAYS AGO

- Ganzzahliger Wert von 1 bis 90.
- 1 bezeichnet gestern.
- 90 bezeichnet den ältesten verfügbaren Tag.
- Jeder der 90 Tage muss mindestens eine Bestellung
  enthalten.
- Der aktuelle Tag darf nicht enthalten sein.
- Die Bestellanzahl soll zwischen den Tagen variieren.

PRODUCT CATEGORIES

Verwende ausschließlich:

- Supplements
- Sportswear
- Equipment
- Accessories

Ungefähre Wahrscheinlichkeiten:

Supplements: 40 %
Sportswear: 25 %
Equipment: 20 %
Accessories: 15 %

Ungefähre Bestellwertbereiche in EUR:

Supplements: 15 bis 150
Sportswear: 25 bis 180
Equipment: 20 bis 350
Accessories: 5 bis 80

Die Wahrscheinlichkeiten müssen nicht zu exakt diesen
Anteilen im fertigen Datensatz führen.

REGIONS

Verwende ausschließlich:

- Bavaria
- North Rhine-Westphalia
- Hesse
- Berlin

Ungefähre Wahrscheinlichkeiten:

Bavaria: 35 %
North Rhine-Westphalia: 30 %
Hesse: 20 %
Berlin: 15 %

REVENUE

- Positive Bestellwerte.
- EUR als einheitliche Währung.
- Genau zwei Nachkommastellen in der CSV.
- Unterschiedliche und plausible Bestellwerte.
- Keine fehlenden oder ungültigen Werte.
- Keine unrealistischen Ausreißer.
- Keine personenbezogenen Informationen.

REALISMUS

Erzeuge plausible Unterschiede zwischen Tagen,
Produktkategorien und Regionen.

Vermeide:
- identische Umsätze für jeden Tag
- identische Bestellzahlen für jeden Tag
- unrealistisch gleichmäßige Verteilungen
- unnötig komplexe Simulationen
- manuell erfundene echte Kundendaten

Die Daten müssen klar als synthetisch dokumentiert werden.

REPRODUZIERBARKEIT

Verwende einen festen Random Seed.

Die erneute Ausführung des Generators muss bei gleicher
Python-Version dieselbe CSV erzeugen.

DATEIEN

Erstelle:

generate_data.py
data/sales.csv
DATA_GENERATION_PROMPT.md

generate_data.py soll:
- einfach verständlichen Python-Code enthalten
- die Python-Standardbibliothek verwenden
- die Bestelldaten erzeugen
- die Daten als UTF-8-CSV speichern
- unabhängig vom aufrufenden Arbeitsverzeichnis den
  richtigen Ausgabepfad innerhalb des Projekts verwenden
- keine Dateien außerhalb des Projekts erzeugen

DATA_GENERATION_PROMPT.md soll:
- den tatsächlich verwendeten Datengenerierungs-Prompt
  vollständig und wahrheitsgemäß dokumentieren
- keine nachträglich erfundenen Prompts enthalten
- direkt als Grundlage für das Feld "AI prompt" in
  Task 1 des Worksheets verwendbar sein

Falls dir der vollständige ursprüngliche Prompt technisch
nicht verfügbar ist, dokumentiere diese Einschränkung,
anstatt einen angeblich wortgetreuen Prompt zu erfinden.

VALIDIERUNG

Führe eine tatsächliche Validierung der erzeugten CSV durch.

Überprüfe:

1. Exakt 900 Bestellungen.
2. Exakt die fünf definierten CSV-Spalten.
3. Eindeutige Bestellnummern.
4. Keine fehlenden Werte.
5. Keine ungültigen Datentypen.
6. Alle Umsätze positiv.
7. Umsätze mit zwei Nachkommastellen.
8. Umsätze innerhalb des jeweiligen Kategoriepreisbereichs.
9. days_ago ausschließlich zwischen 1 und 90.
10. Vollständige Abdeckung aller 90 Tage.
11. Alle vier Produktkategorien vorhanden.
12. Alle vier Regionen vorhanden.
13. Keine unbekannten Kategorien oder Regionen.
14. Unterschiedliche Bestellzahlen je Tag.
15. Bestellungen von gestern vorhanden.
16. Mindestens eine gestrige Bestellung pro Region.
17. Reproduzierbarkeit der CSV durch erneute Generierung
    und Vergleich der SHA-256-Dateihashes.

Falls eine Prüfung fehlschlägt, korrigiere den Generator
und wiederhole die Validierung.

ZEITLICHE SEMANTIK FÜR SPÄTERE PHASEN

Dokumentiere folgende verbindliche Entscheidungen in
PROJECT_STATUS.md:

- Timezone: Europe/Berlin
- Yesterday: previous calendar day
- Last 30 Days: previous 30 completed calendar days
- Category revenue chart: previous 30 completed days
- Last 7 Days: previous 7 completed calendar days
- Previous Week: previous full Monday-to-Sunday week
- Currency: EUR

Die Anwendung wird später die relativen days_ago-Werte
in konkrete Kalendertage umrechnen.

Die mitlaufende Natur der synthetischen Demo-Daten muss
später in der Benutzeroberfläche sichtbar sein.

DOKUMENTATION

Aktualisiere:

- PROJECT_STATUS.md
- README.md
- AI_USAGE.md

Erfasse die tatsächlich erfolgte KI-Unterstützung bei
der Datengenerierung.

Dokumentiere auch, dass ChatGPT den Entwicklungsplan
und den Datengenerierungs-Prompt erstellt hat, während
Codex den Generator und Datensatz implementiert.

Erfinde keine Prozentangaben oder Testergebnisse.

ABSCHLUSSBERICHT

Berichte:

- Erstellte und geänderte Dateien
- Anzahl der Datensätze
- Gesamtumsatz aller 900 Bestellungen
- Umsatz, Bestellanzahl und durchschnittlichen
  Bestellwert von gestern über alle Regionen
- Dieselben gestrigen KPIs je Region
- Bestellanzahl je Produktkategorie
- Umsatz je Produktkategorie
- Bestellanzahl je Region
- Umsatz je Region
- Umsatz der letzten 30 abgeschlossenen Tage
- Anzahl bestandener und fehlgeschlagener Prüfungen
- SHA-256-Nachweis der Reproduzierbarkeit
- Aktuellen Git-Status
- Offene Punkte und mögliche Einschränkungen
- Bereitschaft für Phase 3

Die berichteten Kennzahlen dienen später als
Referenzwerte für die Dashboard-Implementierung.

Führe keine Commits, Pushes oder Deployments durch.

Implementiere noch kein Dashboard und keinen
KI-Assistenten.

Stoppe nach Abschluss von Phase 2.
```
