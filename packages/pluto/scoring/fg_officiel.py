"""Formules du baccalauréat tunisien, guide de l'orientation 2026, p. 16."""

from math import isfinite

GUIDE = "https://www.reviserbac.tn/pdf/guide2026.pdf"

SERIES = {
    "math": ("Mathématiques", "math|maths|mathematiques|رياضيات", {"MG": 4, "M": 2, "SP": 1.5, "SVT": .5, "F": 1, "ANG": 1}),
    "sciences": ("Sciences expérimentales", "sciences|sciences experimentales|sciences exp|science exp|svt|علوم تجريبية", {"MG": 4, "M": 1, "SP": 1.5, "SVT": 1.5, "F": 1, "ANG": 1}),
    "technique": ("Sciences techniques", "technique|techniques|techno|sciences techniques|العلوم التقنية|علوم تقنية", {"MG": 4, "TE": 1.5, "M": 1.5, "SP": 1, "F": 1, "ANG": 1}),
    "eco": ("Économie et gestion", "eco|economie|economie gestion|economie et gestion|اقتصاد وتصرف", {"MG": 4, "ECO": 1.5, "GEST": 1.5, "M": .5, "HG": .5, "F": 1, "ANG": 1}),
    "info": ("Sciences de l’informatique", "info|informatique|sciences de l informatique|علوم الاعلامية", {"MG": 4, "M": 1.5, "ALGO": 1.5, "SP": .5, "STI": .5, "F": 1, "ANG": 1}),
    "lettres": ("Lettres", "lettre|lettres|adab|اداب", {"MG": 4, "AR": 1.5, "PH": 1.5, "HG": 1, "F": 1, "ANG": 1}),
    "sport": ("Sport", "sport|sports|رياضة", {"MG": 4, "SB": 1.5, "SPT": 1, "EP": .5, "SP": .5, "PH": .5, "F": 1, "ANG": 1}),
}


def formule_fg(section: str) -> str:
    _, _, coefficients = SERIES[section]
    return " + ".join(
        f"{coefficient:g}{champ}" if coefficient != 1 else champ
        for champ, coefficient in coefficients.items()
    ).replace(".", ",")


def calculer_fg(section: str, notes: dict[str, float]) -> float:
    _, _, coefficients = SERIES[section]
    for champ in coefficients:
        if champ not in notes or not isfinite(notes[champ]) or not 0 <= notes[champ] <= 20:
            raise ValueError(f"Note manquante ou invalide : {champ}")
    return sum(notes[champ] * coefficient for champ, coefficient in coefficients.items())
