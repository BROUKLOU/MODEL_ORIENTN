from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apps.api.routes.faculties import router as faculties_router
from apps.api.routes.pluto import router as pluto_router
from apps.api.routes.recommend import router as recommend_router
from apps.api.routes.score import router as score_router

app = FastAPI(title="Pluto Orientation", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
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