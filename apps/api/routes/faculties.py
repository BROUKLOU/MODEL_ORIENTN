from pathlib import Path

import pandas as pd
from fastapi import APIRouter

router = APIRouter(prefix="/faculties", tags=["faculties"])
CSV = Path("data/curated/faculties_2026.csv")


@router.get("")
def list_faculties():
    if not CSV.exists():
        return []
    df = pd.read_csv(CSV, dtype=str).fillna("")
    return df.to_dict(orient="records")