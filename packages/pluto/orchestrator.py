import re

from packages.pluto.conversation import (
    detecter_profil,
    est_demande_aide,
    est_demande_score,
    est_salutation,
    formule_pour,
    message_accueil,
    message_demande_bac,
    message_formule,
    message_salutation,
)
from packages.pluto.llm import formuler, generer, generer_web
from packages.pluto.router import (
    MOTS_FACULTY,
    MOTS_RECOMMAND,
    MOTS_ROADMAP,
    MOTS_SCORE,
    MOTS_WEB,
    _contient,
    router,
)
from packages.pluto.tools.faculty import chercher_facultes
from packages.pluto.tools.faculty_recommend import proposer_facultes
from packages.pluto.tools.formules import formules_pour
from packages.pluto.tools.recommend import outil_recommendation
from packages.pluto.tools.roadmap import summer_prep
from packages.pluto.tools.score import outil_score
from packages.scoring.config_loader import load_score_config

MATIERES = (
    "maths",
    "mathematiques",
    "physique",
    "francais",
    "arabe",
    "philosophie",
    "svt",
    "informatique",
)

# Les clés de droite reprennent exactement celles de score_config_2026.csv.
MATIERES_NOTES = (
    ("mathématiques", "mathematiques"),
    ("mathematiques", "mathematiques"),
    ("maths", "mathematiques"),
    ("m", "mathematiques"),
    ("n.sc.inf", "n_sc_inf"),
    ("n sc inf", "n_sc_inf"),
    ("nsi", "n_sc_inf"),
    ("nscinf", "n_sc_inf"),
    ("inf", "n_sc_inf"),
    ("informatique", "n_sc_inf"),
    ("physique", "physique"),
    ("français", "francais"),
    ("francais", "francais"),
    ("arabe", "arabe"),
    ("philosophie", "philosophie"),
    ("svt", "svt"),
    ("informatique", "informatique"),
)

EXEMPLE_SCORE = "fg 12 maths 14 nscinf 15"
EXEMPLE_CONSEIL = "conseil fg 12 maths 14 nscinf 15 seuil informatique 14 seuil droit 16"


def extraire_matiere(question: str) -> str:
    q = question.lower()
    for matiere in MATIERES:
        if matiere in q:
            return "maths" if matiere == "mathematiques" else matiere
    return "maths"


def extraire_niveau(question: str) -> str:
    q = question.lower()
    if "1ere" in q or "premiere" in q:
        return "1ere"
    if "bac+1" in q or "licence" in q:
        return "bac+1"
    return "terminale"


def _nombre(brut: str) -> float:
    """Accepte aussi bien 14 que 14,5."""
    return float(brut.replace(",", "."))


def extraire_score(question: str) -> dict:
    """Lit les nombres avec du code. Aucun appel au modèle ici."""
    q = question.lower().replace(",", ".")

    m_total = re.search(
        r"\b(?:mon score|score|total)\s*(?:est|de|vaut)?\s*[:=]?\s*"
        r"(\d+(?:[.,]\d+)?)\b",
        q,
    )
    if m_total:
        return {"total": _nombre(m_total.group(1))}

    if re.fullmatch(r"\s*\d+(?:[.,]\d+)?\s*", question):
        return {"total": _nombre(question.strip().replace(",", "."))}

    m_fg = re.search(r"\b(?:fg|note globale)\s*[:=]?\s*(\d+(?:\.\d+)?)\b", q)
    if not m_fg:
        return {"manque": "FG"}

    notes: dict[str, float] = {}
    for mot, cle in MATIERES_NOTES:
        m = re.search(rf"\b{mot}\s*[:=]?\s*(\d+(?:\.\d+)?)\b", q)
        if m and cle not in notes:
            notes[cle] = _nombre(m.group(1))
    if not notes:
        return {"manque": "notes"}

    m_filiere = re.search(r"\bfili[eè]re\s+([a-zà-ÿ\-]+)", q)
    return {
        "fg": _nombre(m_fg.group(1)),
        "notes": notes,
        "filiere": m_filiere.group(1) if m_filiere else "",
    }


def extraire_seuils(question: str) -> list[dict]:
    """Lit les seuils fournis par l'élève. Aucun seuil n'est inventé."""
    q = question.lower().replace(",", ".")
    motif = (
        r"\bseuils?\s*[:=]?\s*(?:de\s+)?"
        r"([a-zà-ÿ\-]+)\s*[:=]?\s*(\d+(?:\.\d+)?)\b"
    )
    seuils: dict[str, float] = {}
    for m in re.finditer(motif, q):
        seuils[m.group(1)] = _nombre(m.group(2))
    return [{"nom": nom, "seuil": valeur} for nom, valeur in seuils.items()]


def extraire_gouvernorat(question: str) -> str:
    q = question.lower()
    m = re.search(r"\b(?:gouvernorat|dans|à|a)\s+([a-zà-ÿ\-]+)", q)
    return m.group(1) if m else ""


def _calculer(fg: float, notes: dict, filiere: str) -> tuple[float, bool]:
    """Passe toujours par l'outil de score, jamais par le LLM."""
    config = load_score_config()
    resultat = outil_score(fg, notes, filiere or "indicatif")
    total = resultat["total"]
    if filiere and filiere != "indicatif":
        officiel = bool(config.get(filiere))
    else:
        officiel = bool(config)
    return total, officiel


def repondre_score(question: str) -> dict:
    donnees = extraire_score(question)

    if "manque" in donnees:
        return {
            "cas": "score",
            "reponse": (
                f"Il me manque ton {donnees['manque']}. "
                "Tu peux me le donner avec tes notes, par exemple fg 12 maths 14 nscinf 15 ?"
            ),
        }

    if "total" in donnees:
        return {
            "cas": "score",
            "reponse": (
                f"Ton total est {donnees['total']}. "
                "Tu veux qu'on le compare à des filières ?"
            ),
        }

    total, officiel = _calculer(
        donnees["fg"], donnees["notes"], donnees["filiere"]
    )
    prefixe = "Ton score" if officiel else "Ton score indicatif"
    notes = ", ".join(
        f"{cle}={valeur}" for cle, valeur in donnees["notes"].items()
    )
    return {
        "cas": "score",
        "reponse": (
            f"Valeurs lues : FG={donnees['fg']}, {notes}.\n"
            f"{prefixe} = {total}."
        ),
    }


def repondre_recommand(question: str) -> dict:
    seuils = extraire_seuils(question)
    if not seuils:
        return {
            "cas": "recommend",
            "reponse": (
                "Il me manque les seuils officiels pour comparer. "
                "Tu les as ? Donne-les moi et je te réponds tout de suite."
            ),
        }

    donnees = extraire_score(question)
    if "manque" in donnees:
        return {
            "cas": "recommend",
            "reponse": (
                f"Il me manque ton {donnees['manque']}. "
                "Tu veux me le donner ?"
            ),
        }

    if "total" in donnees:
        total = donnees["total"]
    else:
        total, _ = _calculer(
            donnees["fg"], donnees["notes"], donnees["filiere"]
        )

    resultats = outil_recommendation(total, seuils, limite=3)
    lignes = [
        f"- {r['nom']} : {'oui' if r['admissible'] else 'non'}"
        for r in resultats
    ]
    return {
        "cas": "recommend",
        "reponse": (
            "Voilà ce qui te correspond :\n"
            + "\n".join(lignes)
            + "\nTu veux qu'on regarde une autre filière ?"
        ),
    }


def repondre_faculty(question: str) -> dict:
    gouvernorat = extraire_gouvernorat(question)
    resultats = chercher_facultes(gouvernorat=gouvernorat, limite=5)
    if not resultats:
        return {
            "cas": "faculty",
            "reponse": (
                "Je n'ai rien trouvé là. "
                "Tu veux essayer un autre gouvernorat ?"
            ),
        }
    lignes = [f"- {f['nom']}" for f in resultats[:3]]
    return {
        "cas": "faculty",
        "reponse": (
            "J'ai trouvé ça :\n"
            + "\n".join(lignes)
            + "\nTu veux en voir d'autres ?"
        ),
    }


def detecter_intents(question: str) -> set[str]:
    """Une phrase peut demander plusieurs services à la fois."""
    intents: set[str] = set()
    if _contient(question, MOTS_ROADMAP):
        intents.add("roadmap")
    if _contient(question, MOTS_RECOMMAND):
        intents.add("recommend")
    if _contient(question, MOTS_SCORE):
        intents.add("score")
    if _contient(question, MOTS_WEB):
        intents.add("web")
    q = question.lower()
    if "web" in intents:
        # « événements universitaires » n'est pas une demande de liste de facultés.
        if _contient(
            question,
            ("facult", "carte", "institut", "établissement", "etablissement"),
        ):
            intents.add("faculty")
    elif _contient(question, MOTS_FACULTY):
        intents.add("faculty")

    if "astuce" in q or "guide" in q or "révis" in q or not intents:
        intents.add("rag")
    return intents


def _attend_bac(historique: list[dict]) -> bool:
    """Le dernier message du bot demandait-il le bac de l'élève ?"""
    for message in reversed(historique):
        if message.get("role") == "assistant":
            return "c'est quoi ton bac" in str(message.get("content", "")).lower()
    return False


def _style(
    question: str,
    cas: str,
    texte: str,
    sources: list[str] | None = None,
    videos: list[dict] | None = None,
) -> dict:
    """Fait reformuler un résultat déterministe par le modèle, avec repli."""
    try:
        reponse = formuler(question, [texte])
    except Exception:
        reponse = texte
    sortie: dict = {"cas": cas, "reponse": reponse}
    if sources is not None:
        sortie["sources"] = sources
    if videos is not None:
        sortie["videos"] = videos
    return sortie


def _lignes_facultes(total: float | None = None) -> list[str]:
    """Facultés et spécialités du guide, avec score 2025 de référence."""
    choix = total if total is not None and total >= 100 else None
    resultats = proposer_facultes(choix, limite=3)
    lignes = []
    for resultat in resultats:
        specialite = re.split(r"\s+\d+\s+Ans", resultat["filiere"])[0].strip()
        if len(specialite) > 75:
            specialite = specialite[:75] + "…"
        lignes.append(
            f"- {resultat['etablissement']} — {specialite} "
            f"(référence 2025 : {resultat['score_2025']})"
        )
    return lignes


def orchestrer(question: str, historique: list[dict] | None = None) -> dict:
    """Agent spécialisé : combine les outils nécessaires en une réponse."""
    historique = historique or []
    q = question.lower()

    if est_salutation(question):
        return _style(question, "accueil", message_salutation()["reponse"])

    profil_courant = detecter_profil([], question)
    profil = detecter_profil(historique, question) or profil_courant
    donnees_score = extraire_score(question)

    # 0aa. Formules de score par section de bac.
    if "formule" in q and any(
        mot in q for mot in ("bac", "section", "calcul", "score")
    ):
        type_bac = ""
        if "général" in q or "general" in q:
            type_bac = "GENERAL"
        elif "technologique" in q or "techno" in q:
            type_bac = "TECHNOLOGIQUE"
        elif "stm" in q:
            type_bac = "STMG"
        elif "professionnel" in q or " pro " in q:
            type_bac = "PROFESSIONNEL"

        formules = formules_pour(type_bac, limite=5)
        if formules:
            lignes = [
                f"- {f['formule']} (page {f['source_page']})" for f in formules
            ]
            titre = f"pour le bac {type_bac.lower()}" if type_bac else "du guide officiel"
            return _style(
                question,
                "score",
                f"Formules de score {titre} :\n" + "\n".join(lignes),
            )

    # 0a. « Propose des facultés selon mon score » : on passe par les filières.
    q = question.lower()
    if "propose" in q and "facult" in q:
        if not profil:
            return _style(question, "score", message_demande_bac()["reponse"])
        score = donnees_score.get("total") if "total" in donnees_score else None
        if score is None:
            for message in reversed(historique):
                if message.get("role") == "assistant":
                    correspondance = re.search(
                        r"score\s*(?:est|de)?\s*(\d+(?:[.,]\d+)?)",
                        str(message.get("content", "")).lower(),
                    )
                    if correspondance:
                        score = _nombre(correspondance.group(1))
                        break
        resultats = proposer_facultes(score, limite=3)
        if not resultats:
            return _style(
                question,
                "faculty",
                "Je n'ai pas de faculté informatique vérifiée à proposer.",
            )
        lignes = [
            f"- {r['etablissement']} (score 2025 : {r['score_2025']})"
            for r in resultats
        ]
        return _style(
            question,
            "faculty",
            f"Pour ton bac {profil}, voici des licences informatique :\n"
            + "\n".join(lignes),
        )

    # 0. Score demandé sans profil : on demande d'abord le bac.
    if est_demande_score(question) and not profil and "manque" in donnees_score:
        return _style(question, "score", message_demande_bac()["reponse"])

    # 0b. L'élève vient de répondre à la question sur son bac : on donne la formule.
    if profil and _attend_bac(historique):
        return _style(question, "score", message_formule(profil)["reponse"])

    # 1. L'élève se présente : on l'accueille et on lui propose un menu.
    if profil_courant and router(question) == "rag" and not est_demande_score(question):
        return _style(question, "accueil", message_accueil(profil_courant)["reponse"])

    # 2. Il demande de l'aide : même menu, avec le profil retenu.
    if profil and est_demande_aide(question):
        return _style(question, "accueil", message_accueil(profil)["reponse"])

    # 3. Il veut calculer : on donne la formule, puis on calcule si possible.
    if (
        profil
        and router(question) != "recommend"
        and (est_demande_score(question) or "manque" not in donnees_score)
    ):
        formule = formule_pour(profil)
        donnees = donnees_score
        if "manque" in donnees:
            return _style(question, "score", message_formule(profil)["reponse"])

        if "total" in donnees:
            total = donnees["total"]
            lignes = _lignes_facultes(total)
            return _style(
                question,
                "score",
                f"Ton score est {total}. Facultés et spécialités à explorer :\n"
                + "\n".join(lignes),
            )

        total, _ = _calculer(
            donnees["fg"], donnees["notes"], donnees.get("filiere") or profil
        )
        valeurs = (
            f"FG={donnees['fg']}, "
            f"M={donnees['notes'].get('mathematiques', '?')}, "
            f"N.Sc.Inf={donnees['notes'].get('n_sc_inf', '?')}"
        )
        lignes = _lignes_facultes(total)
        return _style(
            question,
            "score",
            f"Valeurs lues : {valeurs}.\n"
            f"Formule : {formule}\n"
            f"Résultat : ton score = {total}.\n"
            "Facultés et spécialités à explorer :\n"
            + "\n".join(lignes),
        )

    principal = router(question)
    intents = detecter_intents(question)

    morceaux: list[str] = []
    sources: list[str] = []
    videos: list[dict] = []
    deja_formule = False

    if "score" in intents:
        morceaux.append(repondre_score(question)["reponse"])

    if "recommend" in intents:
        morceaux.append(repondre_recommand(question)["reponse"])

    if "faculty" in intents:
        morceaux.append(repondre_faculty(question)["reponse"])

    if "roadmap" in intents:
        resultat = summer_prep(
            extraire_matiere(question), extraire_niveau(question), limit=3
        )
        etapes = [e["tache"] for e in resultat.get("etapes", [])]
        morceaux.append(
            "Roadmap courte : " + " ; ".join(etapes[:4])
            + ". Tu veux une autre matière ?"
        )

    if "web" in intents:
        resultat = generer_web(question)
        morceaux.append(resultat["reponse"])
        sources.extend(resultat.get("sources", []))
        deja_formule = True

    if "rag" in intents:
        resultat = generer(question)
        morceaux.append(resultat["reponse"])
        sources.extend(resultat.get("sources", []))
        deja_formule = True

    if not morceaux:
        return {
            "cas": principal,
            "reponse": "Cet outil n'est pas encore branché sur l'orchestrateur.",
        }

    texte = "\n\n".join(morceaux)
    if not deja_formule:
        texte = _style(question, principal, texte)["reponse"]

    return {
        "cas": principal,
        "reponse": texte,
        "sources": sources,
        "videos": videos,
    }
