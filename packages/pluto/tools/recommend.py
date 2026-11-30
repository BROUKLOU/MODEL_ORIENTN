from packages.recommendation.engine import recommander


def outil_recommendation(
    total: float, filieres: list[dict], limite: int = 5
) -> list[dict]:
    return recommander(total, filieres, limite=limite)