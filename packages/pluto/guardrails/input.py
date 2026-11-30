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
)


class QuestionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str
    historique: list[dict] = []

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
