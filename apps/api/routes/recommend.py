from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from packages.pluto.tools.recommend import outil_recommendation

router = APIRouter(prefix="/recommend", tags=["recommend"])


class FiliereIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nom: str
    seuil: float = Field(ge=0)


class RecommendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    total: float
    filieres: list[FiliereIn]
    limite: int = 5


@router.post("")
def recommander_filieres(donnees: RecommendIn):
    filieres = [f.model_dump() for f in donnees.filieres]
    return outil_recommendation(donnees.total, filieres, donnees.limite)