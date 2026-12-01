"""Facultés informatique du guide officiel, avec score 2025 de référence."""

import csv
from pathlib import Path

CSV = Path("data/curated/scores_2025_info.csv")


def _charger() -> list[dict]:
    if not CSV.exists():
        return []

    lignes: list[dict] = []
    with CSV.open(encoding="utf-8", newline="") as fichier:
        for ligne in csv.DictReader(fichier):
            filiere = ligne.get("filiere", "")
            score = ligne.get("score_2025", "").strip()
            if "informatique" not in filiere.lower():
                continue
            if not score.replace(".", "", 1).isdigit():
                continue
            lignes.append(
                {
                    "filiere": filiere,
                    "etablissement": ligne.get("etablissement", ""),
                    "code": ligne.get("code", ""),
                    "score_2025": float(score),
                }
            )

    vus: set[str] = set()
    uniques = []
    for ligne in lignes:
        cle = ligne["etablissement"][:40]
        if cle not in vus:
            vus.add(cle)
            uniques.append(ligne)
    return uniques


def proposer_facultes(
    score: float | None = None,
    limite: int = 4,
    mot_cle: str = "",
) -> list[dict]:
    """Propose des filières. Si un score est donné, privilégie celles à portée."""
    lignes = _charger()
    if mot_cle:
        cible = mot_cle.lower()
        lignes = [l for l in lignes if cible in l["filiere"].lower()]
    if not lignes:
        return []
    if score is None:
        return sorted(lignes, key=lambda x: x["score_2025"], reverse=True)[:limite]

    possibles = [l for l in lignes if l["score_2025"] <= score]
    possibles.sort(key=lambda x: x["score_2025"], reverse=True)
    if len(possibles) >= limite:
        return possibles[:limite]

    proches = [
        l for l in lignes if l["score_2025"] > score
    ]
    proches.sort(key=lambda x: x["score_2025"])
    return (possibles + proches)[:limite]
