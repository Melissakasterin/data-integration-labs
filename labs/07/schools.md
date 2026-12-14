# Lab 7 · Teil B · Task 6: Die Schulen in NRW auf der Kommandozeile

**Daten:** [Schulgrunddaten NRW](https://open.nrw/dataset/schulgrunddaten_nrw_1572515479) · Ministerium für Schule und Bildung des Landes Nordrhein-Westfalen · Download von `https://www.schulministerium.nrw.de/BiPo/OpenData/Schuldaten` (`schuldaten.csv` und drei Schlüsseltabellen) am 14.12.2026 um 11:37 · Lizenz: [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0)

Melissa Kasterin · alle Befehle ausgeführt in `labs/07` auf macOS (BSD-`grep`/`sed`, mit `LC_ALL=C`). Die Rohdaten liegen in `data/raw/` und werden nicht committet. Lange Ausgaben sind mit `head` gekürzt. Die Daten ändern sich täglich, meine Zahlen gelten für den Stand vom 14.12.2026.

## 1 · Erster Blick

```console
$ head -n 3 data/raw/schuldaten.csv
sep=;
Schulnummer;Schulform;Schulbezeichnung_1;Schulbezeichnung_2;Schulbezeichnung_3;Kurzbezeichnung;Bezirksregierung;PLZ;Ort;Strasse;Telefonvorwahl;Telefon;Faxvorwahl;Fax;E-Mail;Homepage;Rechtsform;Traegernummer;Gemeindeschluessel;Schulbetriebsschluessel;Schulbetriebsdatum;EPSG;UTMRechtswert;UTMHochwert;
"100000";"25";"Studienkolleg des Ökumenischen";"Studienwerks e.V. für ausländische";"Studierende";"Bochum, WBK KOL Studienkolleg";"9";"44799";"Bochum";"Girondelle 80";"0234";"9388231";"0234";"9388260";"100000@schule.nrw.de";"https://www.studienkolleg-bochum.de";"2";"10100";"05911000";"6";"01.01.1974";"EPSG:25832";"378180";"5701853"

$ file data/raw/schuldaten.csv
data/raw/schuldaten.csv: Unicode text, UTF-8 text, with very long lines (410)

$ iconv -f UTF-8 -t UTF-8 data/raw/schuldaten.csv > /dev/null && echo gültiges UTF-8
gültiges UTF-8

$ wc -l data/raw/schuldaten.csv
    5653 data/raw/schuldaten.csv

$ awk -F';' '{print NF}' data/raw/schuldaten.csv | sort | uniq -c
   1 2
5651 24
   1 25

$ awk -F';' 'NF!=24 {print NR": "NF" Felder"}' data/raw/schuldaten.csv
1: 2 Felder
2: 25 Felder

$ sed -n 2p data/raw/schuldaten.csv | tr ';' '\n' | cat -n
     1	Schulnummer
     2	Schulform
     3	Schulbezeichnung_1
     4	Schulbezeichnung_2
     5	Schulbezeichnung_3
     6	Kurzbezeichnung
     7	Bezirksregierung
     8	PLZ
     9	Ort
    10	Strasse
    11	Telefonvorwahl
    12	Telefon
    13	Faxvorwahl
    14	Fax
    15	E-Mail
    16	Homepage
    17	Rechtsform
    18	Traegernummer
    19	Gemeindeschluessel
    20	Schulbetriebsschluessel
    21	Schulbetriebsdatum
    22	EPSG
    23	UTMRechtswert
    24	UTMHochwert
    25	

$ head -n 2 data/raw/schuldaten.csv | od -c | tail -n 3
0000440    s   w   e   r   t   ;   U   T   M   H   o   c   h   w   e   r
0000460    t   ;  \n                                                    
0000463
```

**Antwort**

- **Wie viele Schulen?** Die Datei hat 5.653 Zeilen. Davon sind 2 Kopfzeilen, also stehen **5.651 Schulen** (Zeilen) darin.
- **Wofür ist die erste Zeile?** `sep=;` ist ein Hinweis für Excel, dass das Trennzeichen ein Semikolon ist. Zu den Daten gehört sie nicht. Erst Zeile 2 enthält die Spaltennamen.
- **Welche Zeilen haben eine andere Anzahl Felder, und warum?** Alle 5.651 Datenzeilen haben 24 Felder. Nur Zeile 1 (`sep=;`, 2 Felder) und Zeile 2 (25 Felder) weichen ab. Die Kopfzeile endet mit einem `;`, deshalb zählt `awk` dahinter ein leeres 25. Feld. In pandas wird daraus eine leere letzte Spalte.
- **Weitere Befunde:** Die Datei ist gültiges UTF-8. `od -c` zeigt am Zeilenende nur `\n`, also keine Windows-Zeilenenden (`\r\n`).

## 2 · Gierig

```console
$ grep -o '^".*"' data/raw/schuldaten.csv | head -n 3
"100000";"25";"Studienkolleg des Ökumenischen";"Studienwerks e.V. für ausländische";"Studierende";"Bochum, WBK KOL Studienkolleg";"9";"44799";"Bochum";"Girondelle 80";"0234";"9388231";"0234";"9388260";"100000@schule.nrw.de";"https://www.studienkolleg-bochum.de";"2";"10100";"05911000";"6";"01.01.1974";"EPSG:25832";"378180";"5701853"
"100010";"20";"Gymnasium Claudia Agrippina Privat";"schule als priv.Ersatzsch. d. Sek.I u.II";"d. CAPS Privatschu gGmbH";"Köln, Gym Gymnasium Claudia Agrippina";"3";"50933";"Köln";"Stolberger Str. 112";"0221";"37996433";"0221";"37990671";"100010@schule.nrw.de";"http://www.claudia-agrippina-privatschule.de";"2";"83150";"05315000";"1";"01.08.2016";"EPSG:25832";"352258";"5645500"
"100011";"15";"Städt. Gesamtschule";"Schule d. Sekundarstufe I u. II";"";"Haan, GE Walder Straße";"1";"42781";"Haan";"Walder Str. 15";"02129";"3754950";"02129";"37545999";"100011@schule.nrw.de";"http://www.gesamtschule-haan.de";"1";"11435";"05158008";"1";"01.08.2017";"EPSG:25832";"361466";"5673192"

$ grep -Eo '^"[^"]*"' data/raw/schuldaten.csv | head -n 3
"100000"
"100010"
"100011"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f1 | sort | uniq -d | wc -l
       0

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f1 | sort | uniq -d | head
```

**Antwort**

- `grep -o '^".*"'` ist **gierig**: `.*` nimmt so viel wie möglich. Der Treffer geht also vom ersten Anführungszeichen bis zum **letzten** in der Zeile, und das ist die ganze Zeile.
- `grep -Eo '^"[^"]*"'` erlaubt zwischen den Anführungszeichen nur Zeichen, die **kein** `"` sind. Der Treffer endet deshalb am ersten schließenden Anführungszeichen, und übrig bleibt nur die Schulnummer, z. B. `"100000"`. Die Klasse `[^"]` erledigt hier, was ein fauler Quantor `.*?` tun würde, und funktioniert in jedem `grep`.
- **Doppelte Schulnummern:** `uniq -d` gibt nichts aus (`0`). Keine Schulnummer kommt doppelt vor.

## 3 · Nicht jede Zeile ist eine Schule

```console
$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f2 | sort | uniq -c | sort -rn
2822 "02"
 633 "20"
 454 "08"
 386 "15"
 366 "10"
 357 "30"
 158 "04"
 115 "14"
  59 "0A"
  42 "17"
  38 "83"
  38 "25"
  33 "50"
  31 "56"
  28 "51"
  19 "88"
  19 "53"
  15 "52"
  13 "58"
  13 "19"
   5 "13"
   2 "81"
   2 "06"
   1 "87"
   1 "85"
   1 "18"

$ cat data/raw/key_schulformschluessel.csv
sep=;
Schluessel;Schulform;
"02";"Grundschule";
"04";"Hauptschule";
"06";"Volksschule";
"08";"Förderschule";
"0A";"Schulaufsicht";
"10";"Realschule";
"13";"Primus (Schulversuch)";
"14";"Sekundarschule";
"15";"Gesamtschule";
"16";"Gemeinschaftsschule (Schulversuch)";
"17";"Waldorfschule";
"18";"Hiberniaschule";
"19";"Freie Waldorfförderschule";
"20";"Gymnasium";
"25";"Weiterbildungskolleg";
"30";"Berufskolleg";
"50";"ZfsL";
"51";"Seminar Grundschule";
"52";"Seminar sonderpädagogische Förderung";
"53";"Seminar Haupt-, Real- und Gesamtschulen";
"56";"Seminar Gymnasien und Gesamtschulen";
"58";"Seminar Berufskolleg";
"81";"Schulischer Lernort";
"83";"Klinikschule";
"85";"Förderschule im Bereich der Realschule";
"87";"Förderschule im Bereich des Gymnasiums";
"88";"Förderschule im Bereich des Berufskollegs";
```

**Antwort**

Die Datei enthält 26 verschiedene Codes in der Spalte `Schulform`. Mit `key_schulformschluessel.csv` lassen sich die Zeilen einordnen, die **keine Schulen** beschreiben:

| Code | Bedeutung | Zeilen |
| --- | --- | ---: |
| `0A` | Schulaufsicht | 59 |
| `50` | ZfsL (Zentrum für schulpraktische Lehrerausbildung) | 33 |
| `51` | Seminar Grundschule | 28 |
| `52` | Seminar sonderpädagogische Förderung | 15 |
| `53` | Seminar Haupt-, Real- und Gesamtschulen | 19 |
| `56` | Seminar Gymnasien und Gesamtschulen | 31 |
| `58` | Seminar Berufskolleg | 13 |
| `81` | Schulischer Lernort | 2 |
| | **zusammen** | **200** |

**Unsichere Codes, meine Entscheidung:**
- `81` (Schulischer Lernort) zähle ich **nicht** als Schule. Es ist ein Ort, an dem unterrichtet wird, aber keine eigene Schule mit eigenen Schülerinnen und Schülern. Ohne `81` wären es 198 Zeilen.
- `83` (Klinikschule, 38) und `25` (Weiterbildungskolleg, 38) zähle ich **als Schulen**. Dort wird regulär unterrichtet, nur für besondere Gruppen: Kinder im Krankenhaus bzw. Erwachsene.
- `06` (Volksschule, 2) ist eine alte Schulform, aber auch eine Schule.

Damit bleiben 5.651 − 200 = **5.451 Zeilen**, die Schulen beschreiben. Dabei ist noch nicht berücksichtigt, ob die Schule in Betrieb ist (siehe Frage 7).

## 4 · Homepages

```console
$ tail -n +3 data/raw/schuldaten.csv | grep -Eo '"https?://[^"]*"' | head -n 5
"https://www.studienkolleg-bochum.de"
"http://www.claudia-agrippina-privatschule.de"
"http://www.gesamtschule-haan.de"
"http://www.ggs-am-friedenspark.com"
"https://www.kolibri-schule-herne.de/"

$ tail -n +3 data/raw/schuldaten.csv | grep -Eo '"https?://[^"]*"' | wc -l
    5440

$ tail -n +3 data/raw/schuldaten.csv | grep -Eo '"https://[^"]*"' | wc -l
    1319

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f16 | grep -vc '^""$'
5440

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f16 | grep -v '^""$' | grep -Ev '^"https?://' | head -n 10

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f16 | grep -v '^""$' | grep -Ev '^"https?://' | wc -l
       0

$ tail -n +3 data/raw/schuldaten.csv | grep -Eo '"https?://[^/"]+' | sed -E 's/.*\.//' | sort | uniq -c | sort -rn
5178 de
  80 com
  47 org
  36 eu
  33 net
  26 schule
  21 info
   7 koeln
   4 nrw
   3 online
   1 ruhr
   1 one
   1 ms
   1 education
   1 biz
```

**Antwort**

- **Wie viele Schulen nennen eine Homepage?** **5.440** von 5.651. Ein einziges `grep -Eo '"https?://[^"]*"'` findet genau so viele Adressen, wie die Spalte 16 nicht leer ist. Jede angegebene Homepage beginnt also mit `http://` oder `https://`.
- **Wie viele mit `https`?** Nur **1.319** der 5.440 Adressen, also rund 24 %. Die übrigen 4.121 stehen mit `http://` im Register.
- **Andere Top-Level-Domains als `.de`:** `.com` 80, `.org` 47, `.eu` 36, `.net` 33, `.schule` 26, `.info` 21, `.koeln` 7, `.nrw` 4, `.online` 3 sowie je einmal `.ruhr`, `.one`, `.ms`, `.education` und `.biz`. Zusammen mit `.de` (5.178) ergibt das wieder 5.440.

## 5 · Eine Regel mit Rückverweis

```console
$ tail -n +3 data/raw/schuldaten.csv | grep -v '^"\([0-9]\{6\}\)";.*"\1@schule\.nrw\.de"' | wc -l
       0

$ tail -n +3 data/raw/schuldaten.csv | grep -v '^"\([0-9]\{6\}\)";.*"\1@schule\.nrw\.de"' | cut -d';' -f1,2,3,6,15
```

**Antwort**

Die Regel lautet: Die E-Mail-Adresse ist die Schulnummer, gefolgt von `@schule.nrw.de`. Das Muster `^"\([0-9]\{6\}\)";` fängt die sechsstellige Schulnummer aus dem ersten Feld in Gruppe 1 ein. Danach muss später in der Zeile `"\1@schule\.nrw\.de"` folgen, also genau dieselbe Nummer. Die Punkte sind maskiert, sonst stünde `.` für ein beliebiges Zeichen. Mit `-v` zeige ich die Zeilen, die die Regel **brechen**.

**Ergebnis:** `0` Zeilen. Mein Befehl meldet keine einzige Zeile, alle 5.651 Zeilen halten die Regel ein. Das ist also kein Problem. Die E-Mail-Adresse ist in diesem Register vollständig aus der Schulnummer abgeleitet, enthält also keine zusätzliche Information.

## 6 · Str. oder Straße?

```console
$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | head -n 5
"Girondelle 80"
"Stolberger Str. 112"
"Walder Str. 15"
"Netzestr. 12"
"Jean-Vogel-Str. 36"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep -c 'Str\.'
1334

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep -c 'str\.'
2470

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep -ic 'straße'
1

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep -ic 'strasse'
0

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | sed -E 's/([Ss])tr\./\1traße/g' | grep -c '[Ss]tr\.'
0

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | sed -E 's/([Ss])tr\./\1traße/g' | grep -ic 'straße'
3805

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep '[Ss]tr\.' | head -n 4
"Stolberger Str. 112"
"Walder Str. 15"
"Netzestr. 12"
"Jean-Vogel-Str. 36"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f10 | grep '[Ss]tr\.' | head -n 4 | sed -E 's/([Ss])tr\./\1traße/g'
"Stolberger Straße 112"
"Walder Straße 15"
"Netzestraße 12"
"Jean-Vogel-Straße 36"

$ tail -n +3 data/raw/schuldaten.csv | sed -E 's/([Ss])tr\./\1traße/g' | cut -d';' -f16 > /tmp/hp_nachher.txt; tail -n +3 data/raw/schuldaten.csv | cut -d';' -f16 > /tmp/hp_vorher.txt; diff /tmp/hp_vorher.txt /tmp/hp_nachher.txt | head -n 12
124c124
< "https://www.gymnasium-aachener-str.de"
---
> "https://www.gymnasium-aachener-straßede"
164c164
< "https://gy-bernburger-str.eschool.de/"
---
> "https://gy-bernburger-straßeeschool.de/"
256c256
< "https://www.kgs-fuldaerstr.de/"
---
> "https://www.kgs-fuldaerstraßede/"

$ diff /tmp/hp_vorher.txt /tmp/hp_nachher.txt | grep -c '^<'
30

$ tail -n +3 data/raw/schuldaten.csv | sed -E 's/([Ss])tr\./\1traße/g' > /tmp/alle_nachher.txt; tail -n +3 data/raw/schuldaten.csv | diff - /tmp/alle_nachher.txt | grep -c '^<'
3808
```

**Antwort**

- **Wie werden Straßen geschrieben?** Fast immer abgekürzt: **1.334** Zeilen enthalten `Str.` (als eigenes Wort, z. B. `Stolberger Str. 112`), **2.470** Zeilen `str.` (angehängt, z. B. `Netzestr. 12`). Ausgeschrieben als *Straße* ist nur **1** Zeile, `Strasse` kommt gar nicht vor. `grep -c` zählt Zeilen, nicht Treffer.
- **Ausschreiben:** `sed -E 's/([Ss])tr\./\1traße/g'` merkt sich in Gruppe 1, ob das `S` groß oder klein war, und setzt es mit `\1` wieder ein. So wird `Str.` zu `Straße` und `str.` zu `straße`. Danach findet `grep -c '[Ss]tr\.'` **0** Abkürzungen. *Straße* steht jetzt in **3.805** Zeilen, das sind genau 1.334 + 2.470 + 1.
- **Warum erst die Spalte ausschneiden?** Weil `sed` sonst in **jeder** Spalte ersetzt, nicht nur in `Strasse`. Auf der ganzen Datei ändern sich 3.808 Zeilen statt nur der Straßen. Unter anderem werden **30 Homepages** kaputt: Aus `https://www.gymnasium-aachener-str.de` wird `https://www.gymnasium-aachener-straßede`. Der Punkt nach `str` ist dort kein Abkürzungspunkt, sondern trennt die Domain. Ein Muster weiß nicht, in welcher Spalte es steht. Deshalb wende ich es nur auf die Spalte an, für die es gedacht ist.

## 7 · Datumsangaben

```console
$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | head -n 3
"01.01.1974"
"01.08.2016"
"01.08.2017"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/' | head -n 3
1974-01-01
2016-08-01
2017-08-01

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/' | sort | uniq -c | sort -rn | head -n 5
4081 1973-08-01
 139 2004-02-01
  75 2013-08-01
  64 2012-08-01
  54 2014-08-01

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/' | grep -vc '^[0-9]\{4\}-[0-9]\{2\}-[0-9]\{2\}$'
0

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/' | sort | head -n 3
1971-08-01
1972-08-01
1973-07-01

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/' | sort | tail -n 3
2029-08-01
2033-07-31
2034-07-31

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sort | head -n 3
"01.01.1974"
"01.01.1974"
"01.01.1977"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f21 | sort | tail -n 3
"31.07.2033"
"31.07.2034"
"31.12.2024"

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f1,3,20,21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"$/\3-\2-\1/' | sort -t';' -k4 | tail -n 12
"100271";"Fahrendeller Grundschule";"3";2027-08-01
"100273";"Städt. Gesamtschule an der Eschenstraße";"3";2027-08-01
"127693";"Grundschulverbund Bonhoeffer-Heinrich";"2";2028-07-31
"159529";"Diedrich-Uhlhorn-Realschule";"2";2028-07-31
"162784";"Johann-Gutenberg-Realschule";"2";2028-07-31
"195900";"Semper Berufskolleg f.Kosmetiku.Gestalt.";"2";2028-07-31
"198948";"Sekundarschule Wermelskirchen";"2";2028-07-31
"197051";"Sekundarschule Wickede (Ruhr)";"2";2029-07-31
"198651";"Sekundarschule Höxter";"2";2029-07-31
"100272";"Förderschule Auf der Leibzucht";"3";2029-08-01
"198511";"PRIMUS-Schule Viersen";"2";2033-07-31
"197695";"Gesamtschule Bad Driburg";"2";2034-07-31

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f20 | sort | uniq -c | sort -rn
5605 "1"
  14 "9"
  11 "3"
   9 "2"
   5 "6"
   5 "0"
   2 "4"

$ cat data/raw/key_schulbetriebsschluessel.csv
sep=;
Schluessel;Schulbetrieb;
"0";"Schule wird zum Ende des laufenden Schuljahres aufgelöst";
"1";"Schule hat Schulbetrieb";
"2";"Schule wird zu einem späteren Zeitpunkt als zum Ende des laufenden Schuljahres aufgelöst";
"3";"Schule nimmt den Schulbetrieb auf ab (Datum)";
"4";"Schulbetrieb ruht";
"5";"Gelöschte Schule, die für die Stellendatei (STD) noch bestehen bleiben muss";
"6";"Wie Schulbetriebsschlüssel 1, nimmt jedoch nur an bestimmten Erhebungen teil (nicht ASD). Erhält Schulmail";
"9";"Aufgelöste Schule, die für Zwecke der ASD noch bestehen bleiben muss";

$ tail -n +3 data/raw/schuldaten.csv | cut -d';' -f20,21 | sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"$/\3-\2-\1/' | sort -t';' -k2 | tail -n 30 | cut -d';' -f1 | sort | uniq -c
   5 "0"
   4 "1"
   9 "2"
  11 "3"
   1 "4"
```

**Antwort**

- **Umwandlung:** `sed -E 's/"([0-9]{2})\.([0-9]{2})\.([0-9]{4})"/\3-\2-\1/'` dreht Tag, Monat und Jahr um, aus `"01.08.2016"` wird `2016-08-01`. Danach ist keine Zeile mehr im alten Format (`grep -vc` → `0`).
- **Häufigstes Datum:** **1973-08-01** steht bei **4.081** von 5.651 Zeilen, das sind rund 72 %, also bei sieben von zehn Schulen. Es ist sicher nicht der echte Gründungstag so vieler Schulen. Vermutlich wurde es als Standardwert für alle Schulen eingetragen, die schon bestanden, als das Register angelegt wurde. Danach folgen 2004-02-01 (139) und mehrere 1. August, an dem das Schuljahr beginnt.
- **Frühestes und spätestes Datum:** Das früheste ist 1971-08-01, das späteste **2034-07-31**.
- **Warum findet `sort` sie erst nach der Umwandlung?** `sort` vergleicht Text Zeichen für Zeichen. Im Format `TT.MM.JJJJ` steht der Tag vorne. Deshalb kommt `"01.01.1974"` zuerst und `"31.12.2024"` zuletzt, obwohl 2034 später ist. Im Format ISO 8601 (`JJJJ-MM-TT`) steht das Jahr vorne, dann ist die Textreihenfolge auch die zeitliche Reihenfolge.
- **Die spätesten Daten:** Die zwölf spätesten Zeilen liegen alle in der Zukunft (2027 bis 2034) und haben den `Schulbetriebsschluessel` `2` oder `3`. Laut `key_schulbetriebsschluessel.csv` bedeutet `3` „Schule nimmt den Schulbetrieb auf ab (Datum)“: Das Datum ist dort der **Start** einer neuen Schule, z. B. die Fahrendeller Grundschule am 2027-08-01. `2` bedeutet „Schule wird zu einem späteren Zeitpunkt … aufgelöst“: Dort ist das Datum das **Ende**, z. B. die Gesamtschule Bad Driburg am 2034-07-31, dem letzten Tag eines Schuljahres. Unter den 30 spätesten Daten kommen außerdem `0` (wird zum Ende des Schuljahres aufgelöst) und `4` (Schulbetrieb ruht) vor.
- **Was bedeutet das Datum also?** Je nach Schlüssel etwas anderes: Beginn des Schulbetriebs, Datum der Auflösung oder ein Platzhalter. Die Spalte lässt sich nur zusammen mit `Schulbetriebsschluessel` lesen.
