from fastapi import APIRouter

from packages.pluto.schemas import ScoreIn, ScoreOut
from packages.pluto.tools.score import outil_score

router = APIRouter(prefix="/score", tags=["score"])


@router.post("", response_model=ScoreOut)
def calculer_score(donnees: ScoreIn) -> ScoreOut:
    return ScoreOut(**outil_score(donnees.fg, donnees.notes, donnees.filiere))