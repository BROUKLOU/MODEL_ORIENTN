"""Formules de score par type de bac, extraites du guide officiel 2026."""

import csv
import unicodedata
from pathlib import Path

CSV_FORMULES = Path("data/curated/formules_par_bac.csv")
CSV_FG = Path("data/curated/fg_par_bac.csv")

SERIES = {
    "sciences": "sciences_math_pc",
    "math": "sciences_math_pc",
    "maths": "sciences_math_pc",
    "physique": "sciences_math_pc",
    "svt": "sciences_svt",
    "techno": "technologique_economie",
    "technologique": "technologique_economie",
    "économie": "sciences_economiques",
    "economie": "sciences_economiques",
    "lettres": "lettres_philosophie",
    "philosophie": "lettres_philosophie",
    "sport": "sport",
    "info": "informatique_sti",
    "informatique": "informatique_sti",
    "sti": "informatique_sti",
    "laureats": "laureats",
    "laureat": "laureats",
}


def _sans_accents(texte: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c)
    )


def charger_formules() -> list[dict]:
    if not CSV_FORMULES.exists():
        return []
    with CSV_FORMULES.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def charger_fg() -> list[dict]:
    if not CSV_FG.exists():
        return []
    with CSV_FG.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def formules_pour(type_bac: str = "", limite: int = 5) -> list[dict]:
    """Formules de score (T) pour un type de bac."""
    lignes = charger_formules()
    if not type_bac:
        return lignes[:limite]

    cible = _sans_accents(type_bac).lower()
    correspondances = [
        ligne
        for ligne in lignes
        if cible in _sans_accents(ligne["type_bac"]).lower()
    ]
    if not correspondances:
        return lignes[:limite]

    vues: set[str] = set()
    uniques = []
    for ligne in correspondances:
        if ligne["formule"] not in vues:
            vues.add(ligne["formule"])
            uniques.append(ligne)
    return uniques[:limite]


def formule_fg(series: str = "") -> str:
    """Formule Globale (FG) pour une série de bac."""
    if not series:
        return "FG = 4MG + 2 M + 1,5 SP + 0,5 SVT + 1F + 1PH + Max(12×Ang/3 ; 0)"

    cible = SERIES.get(_sans_accents(series).lower())
    if not cible:
        return ""

    for ligne in charger_fg():
        if ligne["serie"] == cible:
            return ligne["formule_fg"]
    return ""
