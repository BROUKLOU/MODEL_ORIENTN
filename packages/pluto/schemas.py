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


class AskAction(BaseModel):
    label: str
    message: str


class AskLink(BaseModel):
    label: str
    url: str


class AskOut(BaseModel):
    cas: str
    reponse: str
    sources: list[str] = Field(default_factory=list)
    videos: list[dict] = Field(default_factory=list)
    actions: list[AskAction] = Field(default_factory=list)
    links: list[AskLink] = Field(default_factory=list)
    etat: dict | None = None
