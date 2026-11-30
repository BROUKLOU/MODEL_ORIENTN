from pydantic import BaseModel, ConfigDict, Field


class ScoreIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fg: float = Field(ge=0, le=20)
    notes: dict[str, float]
    filiere: str = ""


class ScoreOut(BaseModel):
    filiere: str | None = None
    total: float | None = None
    filieres: dict[str, float] | None = None


class AskIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str


class AskOut(BaseModel):
    cas: str
    reponse: str
    sources: list[str] = []
    videos: list[dict] = []