from fastapi import APIRouter

from packages.pluto.guardrails.input import (
    QuestionIn,
    nettoyer_question,
    question_suspecte,
)
from packages.pluto.guardrails.scope import REPONSE_HORS_SUJET, hors_sujet
from packages.pluto.orchestrator import orchestrer
from packages.pluto.schemas import AskOut

router = APIRouter(prefix="/pluto", tags=["pluto"])


@router.post("/ask", response_model=AskOut)
def ask(donnees: QuestionIn) -> AskOut:
    question = nettoyer_question(donnees.question)

    if question_suspecte(question):
        return AskOut(
            cas="refuse",
            reponse="Je ne peux pas répondre à cette question.",
        )

    if hors_sujet(question, donnees.historique):
        return AskOut(cas="refuse", reponse=REPONSE_HORS_SUJET)

    resultat = orchestrer(question, donnees.historique)
    return AskOut(
        cas=resultat.get("cas", "roadmap"),
        reponse=resultat.get("reponse") or resultat.get("regle", ""),
        sources=resultat.get("sources", []),
        videos=resultat.get("videos", []),
    )