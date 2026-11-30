import unicodedata
from pathlib import Path

import pandas as pd

CSV = Path("data/curated/faculties_2026.csv")


def _sans_accents(texte: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c)
    )


def chercher_facultes(
    gouvernorat: str = "", nom: str = "", limite: int = 10
) -> list[dict]:
    if not CSV.exists():
        return []

    df = pd.read_csv(CSV, dtype=str).fillna("")
    if gouvernorat:
        cible = _sans_accents(gouvernorat).lower()
        masque = df["gouvernorat"].map(
            lambda valeur: cible in _sans_accents(valeur).lower()
        )
        df = df[masque]
    if nom:
        cible_nom = _sans_accents(nom).lower()
        masque = df["nom"].map(
            lambda valeur: cible_nom in _sans_accents(valeur).lower()
        )
        df = df[masque]

    return df.head(limite).to_dict(orient="records")
