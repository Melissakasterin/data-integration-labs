# Lab 7 · Data Cleaning

## Task 8 · Eine Quelle unseres Projekts bereinigen

- Mein Pull Request: [#17 Bereinigung Quelle C: GDELT](https://github.com/Esmaa21/Data-Integration-3.3/pull/17)
- Von mir reviewt: [#16 Bereinigung Quellen B und F, Profil- und Join-Notebook](https://github.com/Esmaa21/Data-Integration-3.3/pull/16)

Ich habe unsere Quelle C bereinigt, die GDELT-Artikel pro Monat und Künstler, mit acht Regeln als `assert` in `src/clean_gdelt.py`. Auf den echten Daten hat keine Regel angeschlagen. Dass die Regeln wirklich scheitern können, zeigt das Skript bei jedem Lauf: Bei einem doppelten Schlüssel greift Regel 1. Gefunden habe ich dabei drei Dinge: Der Original-Export aus BigQuery mit 527 Zeilen liegt nicht mehr vor, 18 Monate haben 0 Artikel und deshalb keinen Ton, und der Juni 2025 ist wegen eines Ausfalls bei GDELT zu niedrig. Ich habe entschieden, die vorhandene Datei nur zu lesen und nicht neu abzufragen (282 GB), die fehlenden Töne leer zu lassen statt sie mit 0 zu füllen, beides mit den Spalten `no_articles` und `gdelt_outage` zu markieren und alles in der README des Projekts zu dokumentieren. Im Review von #16 habe ich einen Widerspruch bei der Lizenz gefunden: Die Tourtabellen stehen unter CC BY-SA, die README nannte aber kein Share-Alike.
