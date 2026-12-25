# Lab 8 · Data Science Packages · Task 8

Melissa Kasterin · Gruppenprojekt Konzerttickets und Aufmerksamkeit · Team-Repository [Esmaa21/Data-Integration-3.3](https://github.com/Esmaa21/Data-Integration-3.3)

## Meine Pull Requests

| PR | Inhalt | Review |
| --- | --- | --- |
| [#18](https://github.com/Esmaa21/Data-Integration-3.3/pull/18) | Forschungsfrage: Laufen Medienberichte (GDELT) und Wikipedia-Aufrufe gemeinsam? `notebooks/frage_medien_aufrufe.ipynb` mit Spearman-Korrelation pro Künstler, Grafik in `figures/medien_aufrufe_korrelation.png` und `.svg` | Tanja hat Änderungen angefragt (Verschiebung über die Lücke im Juni 2025, abgeschnittener Titel). Umgesetzt in Commit `2223e61`, gemergt am 16.12.2026 |
| [#17](https://github.com/Esmaa21/Data-Integration-3.3/pull/17) | Bereinigung der Quelle GDELT (Lab 7, Task 8) | Review: Esma, gemergt am 15.12.2026 |

**Ergebnis meiner Frage:** Im selben Monat hängen Medienberichte und Wikipedia-Aufrufe im Median mit ρ = 0,40 zusammen, über 5 Künstler mit je 107 Monaten (ohne Juni 2025). Kommen die Medien einen Monat vorher, sind es nur 0,29, kommt Wikipedia einen Monat vorher, 0,17. Beide laufen also eher gleichzeitig, als dass eines dem anderen folgt.

## Von mir reviewt

| PR | Von | Mein Review |
| --- | --- | --- |
| [#16](https://github.com/Esmaa21/Data-Integration-3.3/pull/16) | Idman · Pageviews und Touren | Approve, mit Zeilenkommentar zur Lizenz im README (Zeile 146). Follow-ups: `indicator=True` und Match-Rate für jeden Join, Profil auf dem ganzen Datensatz, Taylor Swift hat nur einen Konzertmonat |
| [#20](https://github.com/Esmaa21/Data-Integration-3.3/pull/20) | Tanja · Slug-Fix in `src/scrape_tours.py` | Approve, mit Zeilenkommentar |

## Pitch 1 · Tisch Integration

Unser Schlüssel ist der Monat (JJJJ-MM) zusammen mit dem Künstler. Zuerst bauen wir ein vollständiges Raster aus 108 Monaten × 5 Künstlern, also 540 Zeilen. Daran hängen wir jede Quelle mit einem Join, jeweils mit `validate=` und `indicator=True`. Pageviews und GDELT passen 1:1 auf Monat und Künstler, die Preisindizes hängen many-to-one nur am Monat. **Match-Rate:** Pageviews, GDELT, Destatis und HICP 540 von 540, Touren 153 von 540 (28 %). Das ist kein Fehler: Die Tourtabelle enthält nur Monate mit Konzert, die anderen 387 Monate setzen wir auf 0 Konzerte. **Problem:** Zeilen, die nur in der Quelle stehen, fallen am Ende still raus. Durch `indicator=True` haben wir gesehen, dass bei den Pageviews 5 Zeilen vom Januar 2026 übrig bleiben, also außerhalb unseres Zeitraums.

Abgleichen mussten wir die Granularität (Konzerte pro Tag → Monat) und die Schreibweise der Künstlernamen über alle Quellen.

## Pitch 2 · Tisch Datensatz

**Eine Zeile ist ein Monat eines Künstlers.** Der Datensatz hat 540 Zeilen und 24 Spalten, von 01/2017 bis 12/2025, mit 5 Künstlern. Er enthält die Online-Aufmerksamkeit (Wikipedia-Aufrufe), Medienberichte (GDELT), Konzerte und die Preisindizes für Kulturveranstaltungen von Destatis und Eurostat. Das README hat Quellen, Lizenzen und ein Data Dictionary, der Datensatz liegt auf [Zenodo](https://zenodo.org/records/25328176). **Fehlende Werte:** Die Zuschauerzahl ist zu 72 % leer, nämlich in den 387 Monaten ohne Konzert. In 6 Konzertmonaten steht in Version 1.0 fälschlich 0 statt leer, das korrigieren wir noch. Beim Ton der Berichte fehlen 3 %, nämlich in Monaten ohne Artikel. **Problem:** die Lizenz. Die Tourdaten stammen aus Wikipedia unter CC BY-SA, deshalb steht auch unser kombinierter Datensatz unter CC BY-SA 4.0.

Stand der Zahlen: 25.12.2026 (Datensatz Version 1.0).
