"""Petit fil conversationnel : profil étudiant, aide, formule puis calcul."""

import csv
from pathlib import Path

from packages.pluto.tools.formules import formule_fg

CONFIG = Path("data/curated/score_config_2026.csv")

SERIE_PAR_PROFIL = {
    "informatique": "info",
    "info": "info",
    "economie": "economie",
    "économie": "economie",
    "eco": "economie",
    "sciences": "sciences",
    "math": "sciences",
    "maths": "sciences",
    "lettres": "lettres",
    "sport": "sport",
    "technique": "techno",
    "technologique": "techno",
    "techno": "techno",
}

PROFILS = (
    ("informatique", "informatique"),
    ("info", "informatique"),
    ("math", "sciences"),
    ("maths", "sciences"),
    ("mathématiques", "sciences"),
    ("sciences", "sciences"),
    ("économie", "economie"),
    ("economie", "economie"),
    ("eco", "economie"),
    ("lettres", "lettres"),
    ("technique", "techno"),
    ("technologique", "techno"),
    ("techno", "techno"),
)


MOTS_PROFIL = (
    "bac",
    "étudiant",
    "etudiant",
    "élève",
    "eleve",
    "je suis",
    "j'étudie",
    "j'etudie",
)


REPONSES_BAC = {
    "info": "informatique",
    "informatique": "informatique",
    "math": "sciences",
    "maths": "sciences",
    "mathématiques": "sciences",
    "sciences": "sciences",
    "eco": "economie",
    "economie": "economie",
    "lettres": "lettres",
    "technique": "techno",
    "technologique": "techno",
    "techno": "techno",
}

LIBELLES_BAC = {
    "sciences": "math",
    "science": "math",
    "math": "math",
    "maths": "math",
    "economie": "économie",
    "économie": "économie",
    "eco": "économie",
    "informatique": "info",
    "info": "info",
    "techno": "technique",
    "technique": "technique",
    "technologique": "technique",
    "lettres": "lettres",
    "sport": "sport",
}


def libelle_bac(profil: str) -> str:
    return LIBELLES_BAC.get(profil.lower(), profil)


def _profil_dans_texte(texte: str) -> str:
    """Exige un mot de contexte : « seuil informatique » n'est pas un profil."""
    bas = texte.strip().lower()
    if bas in REPONSES_BAC:
        return REPONSES_BAC[bas]

    if not any(mot in bas for mot in MOTS_PROFIL):
        return ""
    for mot, filiere in PROFILS:
        if mot in bas:
            return filiere
    return ""


def message_demande_bac() -> dict:
    return {
        "cas": "score",
        "reponse": (
            "Avant de calculer, c'est quoi ton bac ? "
            "Par exemple : info, économie, lettres, technique ou math."
        ),
    }


def message_formule(profil: str) -> dict:
    return {
        "cas": "score",
        "reponse": (
            f"Tu es en bac {libelle_bac(profil)}. Voici la formule officielle :\n"
            f"{formule_pour(profil)}\n\n"
            "Dis-moi « calcule mon score » et je te guide note par note."
        ),
    }


def detecter_profil(historique: list[dict], question: str) -> str:
    """Cherche le bac de l'élève dans la question ou dans l'historique."""
    profil = _profil_dans_texte(question)
    if profil:
        return profil
    for message in historique:
        if message.get("role") == "user":
            profil = _profil_dans_texte(str(message.get("content", "")))
            if profil:
                return profil
    return ""


def est_demande_aide(question: str) -> bool:
    q = question.lower()
    return any(
        mot in q
        for mot in (
            "comment tu peux m'aider",
            "comment peux-tu m'aider",
            "que peux-tu faire",
            "tu peux faire quoi",
            "aide-moi",
            "aide moi",
        )
    )


def est_demande_score(question: str) -> bool:
    q = question.lower()
    return any(mot in q for mot in ("calcule", "calculer", "score", "note"))


def formule_pour(filiere: str) -> str:
    """Donne la formule officielle selon le bac de l'élève."""
    serie = SERIE_PAR_PROFIL.get(filiere, filiere)
    fg = formule_fg(serie)
    if not fg:
        fg = "4MG + 2 M + 1F + 1PH + Max(12×Ang/3 ; 0)"
    return f"T = ({fg}) + moyenne des matières spécifiques à la filière"


def est_salutation(question: str) -> bool:
    q = question.lower().strip(" .!?")
    return q in ("bonjour", "bonsoir", "salut", "coucou", "hello", "hey", "slt")


def message_salutation() -> dict:
    return {
        "cas": "accueil",
        "reponse": (
            "Bonjour ! Je suis ORIENTn. Je peux t'aider à calculer ton score, "
            "trouver tes filières ou préparer ta roadmap. Parle-moi de ton bac ?"
        ),
    }


def message_accueil(filiere: str) -> dict:
    return {
        "cas": "accueil",
        "reponse": (
            f"Tu es en bac {libelle_bac(filiere)}. Je peux t'aider à trois choses : "
            "calculer ton score, trouver tes filières, ou préparer ta roadmap. "
            "Dis-moi ce que tu veux faire."
        ),
    }
