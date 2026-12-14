# Lab 8 · Data Science Packages · Task 8

Melissa Kasterin · Gruppenprojekt Konzerttickets und Aufmerksamkeit · Team-Repository [Esmaa21/Data-Integration-3.3](https://github.com/Esmaa21/Data-Integration-3.3)

## Meine Pull Requests

| PR | Inhalt | Review |
| --- | --- | --- |
| [#18](https://github.com/Esmaa21/Data-Integration-3.3/pull/18) | Forschungsfrage: Laufen Medienberichte (GDELT) und Wikipedia-Aufrufe gemeinsam? `notebooks/frage_medien_aufrufe.ipynb` mit Spearman-Korrelation pro Künstler, Grafik in `figures/medien_aufrufe_korrelation.png` und `.svg` | Tanja hat Änderungen angefragt (Verschiebung über die Lücke im Juni 2025, abgeschnittener Titel). Umgesetzt in Commit `2223e61`, Review neu angefragt |
| [#17](https://github.com/Esmaa21/Data-Integration-3.3/pull/17) | Bereinigung der Quelle GDELT (Lab 7, Task 8) | Review: Esma |

**Ergebnis meiner Frage:** Im selben Monat hängen Medienberichte und Wikipedia-Aufrufe im Median mit ρ = 0,41 zusammen, über 5 Künstler mit je 108 Monaten (ohne Juni 2025). Kommen die Medien einen Monat vorher, sind es nur 0,26, kommt Wikipedia einen Monat vorher, 0,19. Beide laufen also eher gleichzeitig, als dass eines dem anderen folgt.

## Von mir reviewt

| PR | Von | Mein Review |
| --- | --- | --- |
| [#16](https://github.com/Esmaa21/Data-Integration-3.3/pull/16) | Idman · Pageviews und Touren | Approve, mit Zeilenkommentar zur Lizenz im README (Zeile 146). Follow-ups: `indicator=True` und Match-Rate für jeden Join, Profil auf dem ganzen Datensatz, Taylor Swift hat nur einen Konzertmonat |
| [#20](https://github.com/Esmaa21/Data-Integration-3.3/pull/20) | Tanja · Slug-Fix in `src/scrape_tours.py` | Approve, mit Zeilenkommentar |

## Pitch 1 · Tisch Integration

Unser Schlüssel ist der Monat (JJJJ-MM) zusammen mit dem Künstler. Zuerst bauen wir ein vollständiges Raster aus 109 Monaten × 5 Künstlern, also 545 Zeilen. Daran hängen wir jede Quelle mit einem Left Join, jeweils mit `validate=`. Pageviews und GDELT passen 1:1 auf Monat und Künstler, die Preisindizes hängen many-to-one nur am Monat. **Match-Rate:** Pageviews, GDELT und Destatis 545 von 545, HICP 540 von 545. Es fehlt Januar 2026, weil Eurostat dafür noch keine Werte hatte. **Problem:** Von den Tourdaten passen bisher nur 43 Zeilen, weil erst Bruce Springsteen und Taylor Swift gescrapt und gemergt sind. Monate ohne Konzert setzen wir nur bei gescrapten Künstlern auf 0, bei den anderen bleibt das Feld leer.

Abgleichen mussten wir die Granularität (Konzerte pro Tag → Monat) und die Schreibweise der Künstlernamen über alle Quellen.

## Pitch 2 · Tisch Datensatz

**Eine Zeile ist ein Monat eines Künstlers.** Der Datensatz hat 545 Zeilen und 24 Spalten, von 01/2017 bis 01/2026, mit 5 Künstlern. Er enthält die Online-Aufmerksamkeit (Wikipedia-Aufrufe), Medienberichte (GDELT), Konzerte und die Preisindizes für Kulturveranstaltungen von Destatis und Eurostat. Ein Notebook baut alles von den Rohdaten bis zur fertigen CSV, das README hat Quellen, Lizenzen und ein Data Dictionary. **Fehlende Werte:** Bei der Zuschauerzahl fehlen 92 %, weil Wikipedia sie nur für einen Teil der Konzerte nennt. Beim Ton der Berichte fehlen 3 %, nämlich in Monaten ohne Artikel. **Problem:** die Lizenz. Die Tourdaten stammen aus Wikipedia unter CC BY-SA, deshalb muss auch unser kombinierter Datensatz unter CC BY-SA 4.0 erscheinen.

Stand der Zahlen: 14.12.2026. Nach dem Merge der offenen PRs und der Entscheidung zum Zeitraum (bis 12/2025) aktualisieren wir sie.
