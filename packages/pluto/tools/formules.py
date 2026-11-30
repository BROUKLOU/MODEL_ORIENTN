"""Formules de score par type de bac, extraites du guide officiel 2026."""

import csv
import unicodedata
from pathlib import Path

CSV = Path("data/curated/formules_par_bac.csv")

FORMULE_LAUREATS = (
    "Score = 5MG + 2M + 2PC + 1F + 1PH + Max(12×Ang/3 ; 0)"
)


def _sans_accents(texte: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c)
    )


def charger() -> list[dict]:
    if not CSV.exists():
        return []
    with CSV.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def formules_pour(type_bac: str = "", limite: int = 5) -> list[dict]:
    """Renvoie les formules d'un type de bac, ou la formule générale."""
    lignes = charger()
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
