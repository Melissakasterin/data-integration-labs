# NHL-Teamstatistiken 1990–2011 und Oscar-Filme 2010–2015, bereinigt

Lab 7, Teil A · Melissa Kasterin · `labs/07/nhl/`

Zwei Tabellen aus Lab 5, bereinigt mit einem Skript, geprüft mit Regeln als Code und dokumentiert:

- `data/processed/nhl.csv`: eine Zeile pro Team und Saison, 582 Zeilen, 12 Spalten
- `data/processed/oscars.csv`: eine Zeile pro Film und Jahr, 87 Zeilen, 5 Spalten

## Quelle

| | NHL | Oscars |
|---|---|---|
| Seite | <https://www.scrapethissite.com/pages/forms/> | <https://www.scrapethissite.com/pages/ajax-javascript/> |
| Abruf | 29.11.2026, 00:12–00:17 Uhr (Zeitstempel von `page_1.html` bis `page_24.html` im Cache von Lab 5), 24 Seiten | 30.11.2026, 00:12 Uhr, über die JSON-API der Seite, ein Aufruf pro Jahr (`films_2010.json` bis `films_2015.json` im Cache von Lab 5) |
| User-Agent | `Melissa - TH Koeln Data Integration Lab` | derselbe |
| robots.txt | `/pages/forms/` erlaubt, `/lessons/` und `/faq/` gesperrt, kein `Crawl-delay` (geprüft am 29./30.11.2026) | `/pages/ajax-javascript/` erlaubt |

Die Seite *Scrape This Site* ist eine öffentliche Übungsseite für Web Scraping. `data/raw/` enthält `nhl.csv` und `oscars.csv` aus `labs/05/` unverändert und ist schreibgeschützt (`chmod a-w`).

## Neu aufbauen

```bash
cd labs/07/nhl
mkdir -p data/raw
cp ../../05/nhl.csv ../../05/oscars.csv data/raw/   # Ergebnis von Lab 5 (labs/05/nhl.ipynb)
chmod a-w data/raw/*
rm -rf data/processed
python src/clean.py                                  # schreibt data/processed/ und prüft alle Regeln
```

`src/clean.py` braucht pandas und NumPy. Die Rohdaten selbst entstehen in Lab 5 mit `labs/05/nhl.ipynb` (Scraping mit Cache).

## Bereinigung

Log von `python src/clean.py` (Zeilen nach jedem Schritt):

```text
  582  nhl: Rohdatei gelesen
  582  nhl: Spalten umbenannt, Typen gesetzt
  582  nhl: Spalten games und ties berechnet
  582  nhl: exakte Duplikate entfernt
  589  nhl: franchises.csv verknüpft (vor dem Filtern)
  582  nhl: auf den Zeitraum des Namens gefiltert
  582  nhl: data/processed/nhl.csv geschrieben
   87  oscars: Rohdatei gelesen
   87  oscars: Titel gestrippt
   87  oscars: best_picture als True/False
   87  oscars: exakte Duplikate entfernt
   87  oscars: data/processed/oscars.csv geschrieben
```

Keine Zeile ging verloren oder wurde verdoppelt. Die 589 Zeilen nach dem Join kommen von den Winnipeg Jets, die in `franchises.csv` zwei Zeiträume haben: Jede ihrer 7 Zeilen wird erst verdoppelt und dann auf den passenden Zeitraum gefiltert.

Was `check_nhl()` garantiert (jede Regel ist ein `assert`, das Skript schreibt nichts, wenn eine Regel scheitert):

- alle Spalten vorhanden; Siege, Niederlagen, Tore, Spiele und Unentschieden sind ganze Zahlen, `ot_losses` ist `Int64`
- Teamnamen ohne Leerzeichen am Rand
- eine Zeile pro Team und Saison
- jede Saison von 1990 bis 2011 außer 2004
- keine negativen Zahlen, `win_pct` zwischen 0 und 1
- `goals_for` − `goals_against` = `goal_diff`
- `win_pct` = `wins` / `games`, bis auf 0,0005 (Rundung auf drei Stellen)
- `ot_losses` fehlt vor 1999 und ist ab 1999 immer vorhanden
- keine negativen Unentschieden, ab 2005 keine Unentschieden
- Siege + Niederlagen + OT-Niederlagen + Unentschieden = Spiele
- pro Saison: alle Teams spielen gleich viele Spiele
- pro Saison: Summe der Siege = Summe der Niederlagen + OT-Niederlagen
- pro Saison: Summe der Tore = Summe der Gegentore
- jede Zeile hat eine Franchise, eine Zeile pro Franchise und Saison, 30 Franchises

Was `check_oscars()` garantiert:

- ein Film pro Titel und Jahr, Titel ohne Leerzeichen am Rand
- `best_picture` ist True/False, genau ein Best Picture pro Jahr
- mindestens ein Oscar pro Film, nicht mehr Oscars als Nominierungen

## Bekannte Probleme

- **Leere OT-Niederlagen vor 1999.** Die Liga zählt Niederlagen in der Verlängerung erst ab der Saison 1999/2000 extra ([Wikipedia: Overtime (ice hockey)](https://en.wikipedia.org/wiki/Overtime_(ice_hockey))). Vorher stecken sie in `losses`. Die Zellen bleiben leer (`Int64` mit `pd.NA`), denn 0 würde behaupten, dass es keine gab.
- **Die Saison 2004 fehlt.** Die Saison 2004/05 fiel wegen eines Lockouts komplett aus ([Wikipedia: NHL lockout](https://en.wikipedia.org/wiki/NHL_lockout)). Es gibt keine Zeile. Wer Werte pro Saison mittelt oder als Linie zeichnet, sollte mit `reindex(range(1990, 2012))` arbeiten, sonst verbindet die Linie 2003 direkt mit 2005.
- **Abgeleitete Spalten.** `games` (= `wins` / `win_pct`, gerundet) und `ties` (= `games` − `wins` − `losses` − `ot_losses`, leere OT-Niederlagen als 0) stehen so nicht auf der Seite, ich habe sie berechnet.
- **Spiele pro Saison:**

  | Saisons (`year`) | Spiele pro Team |
  |---|---|
  | 1990, 1991 | 80 |
  | 1992, 1993 | 84 |
  | 1994 | 48 |
  | 1995–2011 (ohne 2004) | 82 |

  Die Saison 1994/95 war so kurz, weil ein Lockout der Spieler durch die Teambesitzer bis zum 11. Januar 1995 dauerte. Die Saison begann erst am 20. Januar und wurde von 84 auf 48 Spiele gekürzt ([Wikipedia: 1994–95 NHL season](https://en.wikipedia.org/wiki/1994%E2%80%9395_NHL_season)).
- **Unentschieden bis 2003, keine ab 2005.** Bis 2003/04 endete ein Spiel unentschieden, wenn auch die Verlängerung kein Tor brachte. Seit 2005/06 entscheidet ein Penaltyschießen jedes Spiel ([Wikipedia: 2005–06 NHL season](https://en.wikipedia.org/wiki/2005%E2%80%9306_NHL_season)).
- **Zwei Winnipeg Jets.** Der Name steht für zwei verschiedene Teams: 1990–1995 für die Franchise, die 1996 nach Phoenix zog (Phoenix Coyotes), und 2011 für die umgezogenen Atlanta Thrashers. `franchise` unterscheidet sie.
- **`year` ist das Startjahr der Saison**, `year` = 1990 heißt Saison 1990/91.
- **Win % ist gerundet.** Bei sieben Teams (1990 und 1991) liegt der exakte Quotient genau auf …5 in der vierten Stelle. pandas' `round(3)` rundet diese Fälle anders als die Seite, deshalb prüft `check_nhl()` mit einer Toleranz von 0,0005.
- **Oscars:** 11 Titel aus 2015 hatten Leerzeichen am Rand (entfernt). Eine leere Zelle in `best_picture` heißt „kein Best Picture“: Die API schickt `"best_picture": true` nur für den Gewinner, bei allen anderen Filmen fehlt der Schlüssel ganz (zum Beispiel in `films_2015.json`). Die leere Zelle ist also kein unbekannter Wert, sondern `False`.

## Spalten

`data/processed/nhl.csv` (beim Einlesen `dtype={"ot_losses": "Int64"}` angeben, eine CSV speichert keine Typen):

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `team` | Text | | Name des Teams in dieser Saison |
| `year` | ganze Zahl | Jahr | Startjahr der Saison (1990 = 1990/91) |
| `wins` | ganze Zahl | Spiele | Siege |
| `losses` | ganze Zahl | Spiele | Niederlagen (vor 1999 einschließlich Niederlagen in der Verlängerung) |
| `ot_losses` | ganze Zahl mit Lücken (`Int64`) | Spiele | Niederlagen in der Verlängerung, ab 2005 auch im Penaltyschießen; leer vor 1999 (nicht erfasst) |
| `win_pct` | Kommazahl | Anteil 0–1 | Siege / Spiele, auf drei Stellen gerundet |
| `goals_for` | ganze Zahl | Tore | erzielte Tore |
| `goals_against` | ganze Zahl | Tore | Gegentore |
| `goal_diff` | ganze Zahl | Tore | `goals_for` − `goals_against` |
| `games` | ganze Zahl | Spiele | berechnet: `wins` / `win_pct`, gerundet |
| `ties` | ganze Zahl | Spiele | berechnet: Spiele ohne Sieg und ohne Niederlage; ab 2005 immer 0 |
| `franchise` | Text | | Franchise, benannt wie 2011, aus `franchises.csv` |

`data/processed/oscars.csv`:

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `title` | Text | | Filmtitel, ohne Leerzeichen am Rand |
| `year` | ganze Zahl | Jahr | Jahr der Filme (die Verleihung ist im Jahr darauf) |
| `awards` | ganze Zahl | Oscars | gewonnene Oscars |
| `nominations` | ganze Zahl | Nominierungen | Oscar-Nominierungen |
| `best_picture` | True/False | | True, wenn der Film den Oscar als bester Film gewann |

## Zuordnung: `franchises.csv`

Eine Zeile pro Teamname und Zeitraum, 36 Zeilen, 30 Franchises:

| Spalte | Bedeutung |
|---|---|
| `team` | Teamname wie in `nhl.csv` |
| `first_year`, `last_year` | erste und letzte Saison, in der dieser Name für diese Franchise steht |
| `franchise` | Name der Franchise in der Saison 2011 |

Den Entwurf (Name, erste und letzte Saison) habe ich mit `groupby()` aus den Daten erzeugt. Die Franchise hinter jedem Namen kommt aus der [Liste der aufgelösten und umgezogenen NHL-Teams](https://en.wikipedia.org/wiki/List_of_defunct_and_relocated_National_Hockey_League_teams) (Wikipedia): Minnesota North Stars → Dallas Stars (1993), Quebec Nordiques → Colorado Avalanche (1995), Winnipeg Jets → Phoenix Coyotes (1996), Hartford Whalers → Carolina Hurricanes (1997), Mighty Ducks of Anaheim → Anaheim Ducks (Umbenennung 2006), Atlanta Thrashers → Winnipeg Jets (2011).
