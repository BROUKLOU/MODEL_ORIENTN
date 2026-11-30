"""Petit fil conversationnel : profil étudiant, aide, formule puis calcul."""

import csv
from pathlib import Path

CONFIG = Path("data/curated/score_config_2026.csv")

PROFILS = (
    ("informatique", "informatique"),
    ("info", "informatique"),
    ("économie", "economie"),
    ("economie", "economie"),
    ("eco", "economie"),
    ("droit", "droit"),
    ("médecine", "medecine"),
    ("medecine", "medecine"),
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
    "eco": "economie",
    "economie": "economie",
    "droit": "droit",
    "medecine": "medecine",
    "médecine": "medecine",
}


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
            "Par exemple : info, économie, droit ou médecine."
        ),
    }


def message_formule(profil: str) -> dict:
    return {
        "cas": "score",
        "reponse": (
            f"Tu es en bac {profil}. Voici la formule : {formule_pour(profil)}. "
            "Donne-moi ton FG et tes notes, je calcule tout de suite."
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
    """Lit la formule dans le CSV, même si les coefficients ne sont pas validés."""
    if not CONFIG.exists():
        return "T = FG + moyenne de tes notes"

    coefficients: dict[str, str] = {}
    with CONFIG.open(encoding="utf-8", newline="") as fichier:
        for ligne in csv.DictReader(fichier):
            if ligne.get("filiere") == filiere:
                coefficients[ligne["matiere"]] = ligne["coefficient"]

    if not coefficients:
        return "T = FG + moyenne de tes notes"

    noms = {
        "mathematiques": "M",
        "n_sc_inf": "N.Sc.Inf",
        "francais": "Français",
        "physique": "PC",
        "svt": "SVT",
    }
    parties = " + ".join(
        noms.get(matiere, matiere)
        if coefficient == "1"
        else f"{coefficient}×{noms.get(matiere, matiere)}"
        for matiere, coefficient in coefficients.items()
    )
    poids = sum(int(valeur) for valeur in coefficients.values())
    return f"T = FG + ({parties}) / {poids}"


def est_salutation(question: str) -> bool:
    q = question.lower().strip(" .!?")
    return q in ("bonjour", "bonsoir", "salut", "coucou", "hello", "hey", "slt")


def message_salutation() -> dict:
    return {
        "cas": "accueil",
        "reponse": (
            "Bonjour ! Je suis Pluto. Je peux t'aider à calculer ton score, "
            "trouver tes filières ou préparer ta roadmap. Parle-moi de ton bac ?"
        ),
    }


def message_accueil(filiere: str) -> dict:
    return {
        "cas": "accueil",
        "reponse": (
            f"Tu es en bac {filiere}. Je peux t'aider à trois choses : "
            "calculer ton score, trouver tes filières, ou préparer ta roadmap. "
            "Dis-moi ce que tu veux faire."
        ),
    }
