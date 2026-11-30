"""Mots-clés partagés entre le routeur et l'orchestrateur agent."""

MOTS_ROADMAP = ("summer", "prépar", "roadmap", "préparation")
MOTS_RECOMMAND = (
    "seuil",
    "recommand",
    "recommande",
    "conseil",
    "filière",
    "filiere",
    "orient",
)
MOTS_SCORE = ("score", "note")
MOTS_WEB = (
    "club",
    "événement",
    "evenement",
    "actualité",
    "actualite",
    "site officiel",
    "internet",
    "web",
    "vie étudiante",
    "vie etudiante",
)
MOTS_FACULTY = (
    "facult",
    "universit",
    "carte",
    "institut",
    "établissement",
    "etablissement",
)


def _contient(question: str, mots: tuple[str, ...]) -> bool:
    q = question.lower()
    return any(mot in q for mot in mots)


def router(question: str) -> str:
    """Choisis l'outil principal. L'ordre définit la priorité."""
    if _contient(question, MOTS_ROADMAP):
        return "roadmap"
    if _contient(question, MOTS_RECOMMAND):
        return "recommend"
    if _contient(question, MOTS_SCORE):
        return "score"
    if _contient(question, MOTS_WEB):
        return "web"
    if _contient(question, MOTS_FACULTY):
        return "faculty"
    return "rag"
