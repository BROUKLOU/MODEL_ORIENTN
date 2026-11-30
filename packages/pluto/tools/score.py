from packages.scoring.engine import score_filiere, score_toutes_filieres


def outil_score(fg: float, notes: dict, filiere: str = "") -> dict:
    if filiere:
        total = score_filiere(fg, notes, filiere)
        return {"filiere": filiere, "total": total}

    return {"filieres": score_toutes_filieres(fg, notes)}