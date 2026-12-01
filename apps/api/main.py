import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apps.api.routes.faculties import router as faculties_router
from apps.api.routes.pluto import router as pluto_router
from apps.api.routes.recommend import router as recommend_router
from apps.api.routes.score import router as score_router

app = FastAPI(title="ORIENTn", version="1.0.0")
origines_web = os.getenv("ORIENTN_WEB_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origine.strip() for origine in origines_web.split(",") if origine.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(faculties_router)
app.include_router(score_router)
app.include_router(recommend_router)
app.include_router(pluto_router)


@app.get("/health")
def health():
    return {"status": "ok", "edition": 2026}
