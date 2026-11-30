"""Formules Globales officielles du guide de l'orientation 2026."""

SERIES = {
    "sciences": {
        "label": "Sciences (maths + physique-chimie)",
        "formule": "4MG + 2M + 1,5 SP + 0,5 SVT + 1F + 1PH + Max(12×Ang/3 ; 0)",
        "champs": ("mg", "m", "sp", "svt", "f", "ph", "ang"),
    },
    "svt": {
        "label": "Sciences (SVT)",
        "formule": "4MG + 1 M + 1,5 SP + 1,5 SVT + 1F + 1Ang",
        "champs": ("mg", "m", "sp", "svt", "f", "ang"),
    },
    "techno": {
        "label": "Technologique / économie",
        "formule": "4MG + 1,5 TE + 1,5 M + 1 SP + 1F + 1Ang",
        "champs": ("mg", "te", "m", "sp", "f", "ang"),
    },
    "lettres": {
        "label": "Lettres / philosophie",
        "formule": "4MG + 1,5 A + 1,5 PH + 1 HG + 1F + 1Ang",
        "champs": ("mg", "a", "ph", "hg", "f", "ang"),
    },
    "economie": {
        "label": "Sciences économiques",
        "formule": "4MG + 1,5Ec + 1,5 Ge + 0,5 M + 0,5 HG + 1F + 1Ang",
        "champs": ("mg", "ec", "ge", "m", "hg", "f", "ang"),
    },
    "sport": {
        "label": "Sport",
        "formule": "4MG + 1,5 SB + 1 Sp-sport + 0,5 EP + 0,5 SP + 0,5 PH + 1F + 1Ang",
        "champs": ("mg", "sb", "sp_sport", "ep", "sp", "ph", "f", "ang"),
    },
    "info": {
        "label": "Informatique / STI",
        "formule": "4MG + 1,5 M + 1,5 Algo + 0,5 SP + 0,5 STI + 1F + 1Ang",
        "champs": ("mg", "m", "algo", "sp", "sti", "f", "ang"),
    },
}


def calculer_fg(series: str, notes: dict) -> float:
    """Calcule la Formule Globale selon la spécialité du bac."""
    series = series.lower().strip()
    if series not in SERIES:
        raise ValueError(f"Série inconnue : {series}")

    champs = SERIES[series]["champs"]
    valeurs = [float(notes.get(c, 0)) for c in champs]

    if series == "sciences":
        mg, m, sp, svt, f, ph, ang = valeurs
        ang_bonus = max(12 * ang / 3, 0)
        return round(4 * mg + 2 * m + 1.5 * sp + 0.5 * svt + f + ph + ang_bonus, 2)
    if series == "svt":
        mg, m, sp, svt, f, ang = valeurs
        return round(4 * mg + m + 1.5 * sp + 1.5 * svt + f + ang, 2)
    if series == "techno":
        mg, te, m, sp, f, ang = valeurs
        return round(4 * mg + 1.5 * te + 1.5 * m + sp + f + ang, 2)
    if series == "lettres":
        mg, a, ph, hg, f, ang = valeurs
        return round(4 * mg + 1.5 * a + 1.5 * ph + hg + f + ang, 2)
    if series == "economie":
        mg, ec, ge, m, hg, f, ang = valeurs
        return round(4 * mg + 1.5 * ec + 1.5 * ge + 0.5 * m + 0.5 * hg + f + ang, 2)
    if series == "sport":
        mg, sb, sp_sport, ep, sp, ph, f, ang = valeurs
        return round(4 * mg + 1.5 * sb + sp_sport + 0.5 * ep + 0.5 * sp + 0.5 * ph + f + ang, 2)
    if series == "info":
        mg, m, algo, sp, sti, f, ang = valeurs
        return round(4 * mg + 1.5 * m + 1.5 * algo + 0.5 * sp + 0.5 * sti + f + ang, 2)

    raise ValueError(f"Série non gérée : {series}")


def calculer_score_officiel(series: str, notes: dict, matieres_specifiques: dict) -> tuple[float, float]:
    """Retourne (FG, T) où T = FG + moyenne des matières spécifiques."""
    fg = calculer_fg(series, notes)
    if matieres_specifiques:
        moyenne = sum(matieres_specifiques.values()) / len(matieres_specifiques)
    else:
        moyenne = 0.0
    t = round(fg + moyenne, 2)
    return fg, t
