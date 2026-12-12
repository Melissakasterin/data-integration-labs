# Lab 5 · Task 7 · Source Check

Geprüfte Quelle unseres Teams: die englischen Wikipedia-Seiten der Tourneen unserer fünf Künstler.

1. **Quelle:** `https://en.wikipedia.org/wiki/<Tour>`, 9 Seiten: Reputation Stadium Tour, The Eras Tour (Taylor Swift), ÷ Tour, Mathematics Tour (Ed Sheeran), Joanne World Tour, The Chromatica Ball, The Mayhem Ball (Lady Gaga), Farewell Yellow Brick Road (Elton John), Springsteen and E Street Band 2023–2025 Tour. Wir brauchen aus den Tabellen der Konzerte Datum, Stadt, Land und Spielort, um die Konzerte pro Monat in Deutschland zu zählen.
2. **Datenleiter:** Für die Tabellen gibt es keinen CSV-Download. Die MediaWiki-API liefert dasselbe HTML, liegt aber unter `/w/api.php`. Die Datenbank-Dumps sind für 9 Seiten viel zu groß. Die Tabellen gibt es also nur als HTML.
3. **robots.txt:** Geprüft am 12.12.2026 unter https://en.wikipedia.org/robots.txt. Für `User-agent: *` sind `/w/` (also auch `/w/api.php`), `/api/`, `/trap/` und die Spezialseiten unter `/wiki/Special:` gesperrt. Normale Artikelseiten unter `/wiki/` sind erlaubt. Ein `Crawl-delay` ist nicht angegeben. Wir rufen deshalb nur die Artikelseiten ab, nicht die API.
4. **Nutzungsbedingungen:** Die Texte stehen unter CC BY-SA 4.0. Wir müssen Wikipedia nennen und die Seiten verlinken. Eine aus den Tabellen erstellte Bearbeitung müssen wir unter derselben Lizenz weitergeben (ShareAlike). Die Wikimedia User-Agent Policy verlangt einen aussagekräftigen User-Agent mit Kontakt. Es gibt keinen Login, keine Paywall und kein CAPTCHA.
5. **Personenbezogene Daten:** Nur Namen von Künstlern und Vorgruppen in ihrer öffentlichen Rolle, keine Daten über Besucher. Wir behalten nur die Spalten, die wir brauchen.
6. **Technik:** Die Tabellen stehen im Quelltext der Seite, JavaScript ist nicht nötig. Wir nutzen `requests` und Beautiful Soup, weil viele Zellen über mehrere Zeilen gehen (`rowspan`), etwa eine Besucherzahl für mehrere Abende. Das Skript liegt im Gruppen-Repo unter `src/scrape_tours.py`.
7. **Aufwand:** Pro Tour eine Seite, also 9 Requests plus 1 für robots.txt. Mit 2 Sekunden Pause dauert das etwa 20 Sekunden. Jede Seite wird nur einmal geladen und in `data/raw/` gespeichert.
8. **Urteil:** Scrapen, aber höflich: nur Seiten unter `/wiki/`, mit User-Agent, 2 Sekunden Pause, jede Seite einmal. Danach vergleichen wir die Zahl der Konzerte pro Tour mit der Seite.
