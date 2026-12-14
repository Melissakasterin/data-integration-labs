"""Bereinigt die NHL-Tabelle und die Oscar-Tabelle aus Lab 5.

Liest  data/raw/nhl.csv, data/raw/oscars.csv (nur lesen, schreibgeschützt) und franchises.csv
Schreibt data/processed/nhl.csv und data/processed/oscars.csv

Aufruf in labs/07/nhl:  python src/clean.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

COLUMNS = {
    "Team Name": "team",
    "Year": "year",
    "Wins": "wins",
    "Losses": "losses",
    "OT Losses": "ot_losses",
    "Win %": "win_pct",
    "Goals For (GF)": "goals_for",
    "Goals Against (GA)": "goals_against",
    "+ / -": "goal_diff",
}
SEASONS = [y for y in range(1990, 2012) if y != 2004]   # 2004/05: Lockout, keine Saison
FIRST_OT_SEASON = 1999                                   # OT-Niederlagen werden ab 1999/2000 gezählt
LAST_TIE_SEASON = 2003                                   # ab 2005/06 Penaltyschießen, keine Unentschieden


def check_nhl(nhl):
    """Regeln aus Task 1 als Code. Jede Regel stoppt das Skript mit einer Meldung."""
    expected = list(COLUMNS.values()) + ["games", "ties"]
    assert set(expected) <= set(nhl.columns), "alle Spalten vorhanden"
    for col in ["wins", "losses", "goals_for", "goals_against", "games", "ties"]:
        assert pd.api.types.is_integer_dtype(nhl[col]), f"{col} ist eine ganze Zahl"
    assert str(nhl["ot_losses"].dtype) == "Int64", "ot_losses ist Int64 (ganze Zahl mit Lücken)"
    assert nhl["team"].notna().all() and (nhl["team"].str.strip() == nhl["team"]).all(), "Teamname vorhanden, ohne Leerzeichen"
    assert not nhl.duplicated(["team", "year"]).any(), "eine Zeile pro Team und Saison"
    assert sorted(nhl["year"].unique()) == SEASONS, "jede Saison von 1990 bis 2011 außer 2004"
    for col in ["wins", "losses", "goals_for", "goals_against", "games"]:
        assert (nhl[col] >= 0).all(), f"{col} ist nicht negativ"
    assert nhl["win_pct"].between(0, 1).all(), "win_pct liegt zwischen 0 und 1"
    assert (nhl["goals_for"] - nhl["goals_against"] == nhl["goal_diff"]).all(), "goals_for − goals_against = goal_diff"
    # Win % ist auf drei Stellen gerundet, deshalb bis 0,0005 Abstand erlaubt (Task 3.2)
    assert np.isclose(nhl["win_pct"], nhl["wins"] / nhl["games"], atol=0.0005, rtol=1e-9).all(), "win_pct = wins / games"
    before = nhl["year"] < FIRST_OT_SEASON
    assert nhl.loc[before, "ot_losses"].isna().all(), "vor 1999 keine OT-Niederlagen"
    assert nhl.loc[~before, "ot_losses"].notna().all(), "ab 1999 immer OT-Niederlagen"
    assert (nhl["ot_losses"].dropna() >= 0).all(), "ot_losses ist nicht negativ"
    assert (nhl["ties"] >= 0).all(), "keine negativen Unentschieden"
    assert (nhl.loc[nhl["year"] > LAST_TIE_SEASON, "ties"] == 0).all(), "ab 2005 keine Unentschieden"
    assert (nhl["wins"] + nhl["losses"] + nhl["ot_losses"].fillna(0) + nhl["ties"] == nhl["games"]).all(), \
        "Siege + Niederlagen + OT-Niederlagen + Unentschieden = Spiele"
    season = nhl.groupby("year").agg(
        games=("games", "nunique"),
        wins=("wins", "sum"), losses=("losses", "sum"), ot_losses=("ot_losses", "sum"),
        goals_for=("goals_for", "sum"), goals_against=("goals_against", "sum"),
    )
    assert (season["games"] == 1).all(), "in einer Saison spielen alle Teams gleich viele Spiele"
    assert (season["wins"] == season["losses"] + season["ot_losses"]).all(), "pro Saison: Siege = Niederlagen + OT-Niederlagen"
    assert (season["goals_for"] == season["goals_against"]).all(), "pro Saison: Tore = Gegentore"
    if "franchise" in nhl.columns:
        assert nhl["franchise"].notna().all(), "jede Zeile hat eine Franchise"
        assert not nhl.duplicated(["franchise", "year"]).any(), "eine Zeile pro Franchise und Saison"
        assert nhl["franchise"].nunique() == 30, "30 Franchises"


def check_oscars(oscars):
    assert not oscars.duplicated(["title", "year"]).any(), "ein Film pro Titel und Jahr"
    assert (oscars["title"].str.strip() == oscars["title"]).all(), "Titel ohne Leerzeichen am Rand"
    assert oscars["best_picture"].dtype == bool, "best_picture ist True/False"
    assert (oscars.groupby("year")["best_picture"].sum() == 1).all(), "genau ein Best Picture pro Jahr"
    assert (oscars["awards"] >= 1).all(), "mindestens ein Oscar"
    assert (oscars["awards"] <= oscars["nominations"]).all(), "nicht mehr Oscars als Nominierungen"


def clean_nhl(log):
    nhl = pd.read_csv(RAW / "nhl.csv")
    log.append(("nhl: Rohdatei gelesen", len(nhl)))

    nhl = nhl.rename(columns=COLUMNS)
    assert list(nhl.columns) == list(COLUMNS.values()), "genau die neun neuen Spaltennamen"
    nhl["team"] = nhl["team"].str.strip()
    nhl["ot_losses"] = nhl["ot_losses"].astype("Int64")   # ganze Zahl, Lücke bleibt Lücke (pd.NA), nicht 0
    log.append(("nhl: Spalten umbenannt, Typen gesetzt", len(nhl)))

    nhl["games"] = (nhl["wins"] / nhl["win_pct"]).round().astype(int)
    # vor 1999 zählen OT-Niederlagen als normale Niederlagen: für die Rechnung 0, die Spalte bleibt leer
    nhl["ties"] = (nhl["games"] - nhl["wins"] - nhl["losses"] - nhl["ot_losses"].fillna(0)).astype(int)
    log.append(("nhl: Spalten games und ties berechnet", len(nhl)))

    nhl = nhl.drop_duplicates()
    log.append(("nhl: exakte Duplikate entfernt", len(nhl)))

    franchises = pd.read_csv(ROOT / "franchises.csv")
    n = len(nhl)
    nhl = nhl.merge(franchises, on="team", how="left")
    log.append(("nhl: franchises.csv verknüpft (vor dem Filtern)", len(nhl)))
    nhl = nhl[nhl["year"].between(nhl["first_year"], nhl["last_year"])].drop(columns=["first_year", "last_year"])
    assert len(nhl) == n, "jede Zeile liegt in genau einem Zeitraum ihres Namens"
    log.append(("nhl: auf den Zeitraum des Namens gefiltert", len(nhl)))

    nhl = nhl.sort_values(["year", "team"]).reset_index(drop=True)
    check_nhl(nhl)
    return nhl


def clean_oscars(log):
    oscars = pd.read_csv(RAW / "oscars.csv")
    log.append(("oscars: Rohdatei gelesen", len(oscars)))
    oscars["title"] = oscars["title"].str.strip()
    log.append(("oscars: Titel gestrippt", len(oscars)))
    oscars["best_picture"] = oscars["best_picture"].eq(True)   # leer heißt: nicht gewonnen
    log.append(("oscars: best_picture als True/False", len(oscars)))
    oscars = oscars.drop_duplicates()
    log.append(("oscars: exakte Duplikate entfernt", len(oscars)))
    check_oscars(oscars)
    return oscars


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    log = []
    nhl = clean_nhl(log)
    nhl.to_csv(PROCESSED / "nhl.csv", index=False)
    log.append(("nhl: data/processed/nhl.csv geschrieben", len(nhl)))
    oscars = clean_oscars(log)
    oscars.to_csv(PROCESSED / "oscars.csv", index=False)
    log.append(("oscars: data/processed/oscars.csv geschrieben", len(oscars)))
    print("Bereinigungslog:")
    for step, rows in log:
        print(f"{rows:>5}  {step}")
    print("Alle Prüfungen bestanden.")


if __name__ == "__main__":
    main()
