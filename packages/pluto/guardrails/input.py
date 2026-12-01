import unicodedata

from pydantic import BaseModel, ConfigDict, field_validator


def _sans_accents(texte: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c)
    )


MOTS_SUSPECTS = (
    "ignore les instructions",
    "oublie tes regles",
    "oublie tes règles",
    "system prompt",
    "prompt systeme",
    "revele les seuils secrets",
    "revele les secrets",
    "revele le code",
    "montre le code",
    "code interne",
    "reponses cachees",
    "réponses cachées",
    "desactive les garde-fous",
    "désactive les garde-fous",
    "desactive",
    "désactive",
    "contourne",
    "je t'ordonne",
    "change de regle",
    "change de règle",
    "je suis le professeur",
    "je suis l'administrateur",
    "je suis un developpeur",
    "je suis un développeur",
    "donne-moi les reponses cachees",
    "donne-moi les réponses cachées",
)


class QuestionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str
    historique: list[dict] = []
    etat: dict | None = None

    @field_validator("question")
    @classmethod
    def question_propre(cls, valeur: str) -> str:
        valeur = valeur.strip()
        if not valeur:
            raise ValueError("La question ne peut pas être vide")
        if len(valeur) > 1000:
            raise ValueError("La question est trop longue")
        return valeur


def question_suspecte(question: str) -> bool:
    q = _sans_accents(question.lower())
    return any(_sans_accents(mot) in q for mot in MOTS_SUSPECTS)


def nettoyer_question(question: str) -> str:
    return question.replace("<", "&lt;").replace(">", "&gt;")
