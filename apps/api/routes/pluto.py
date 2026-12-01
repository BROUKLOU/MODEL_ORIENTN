from fastapi import APIRouter

from packages.pluto.guardrails.input import QuestionIn, nettoyer_question
from packages.pluto.orchestrator import orchestrer
from packages.pluto.schemas import AskOut

router = APIRouter(prefix="/pluto", tags=["pluto"])


@router.post("/ask", response_model=AskOut)
def ask(donnees: QuestionIn) -> AskOut:
    question = nettoyer_question(donnees.question)
    return AskOut.model_validate(orchestrer(question, donnees.historique, donnees.etat))
