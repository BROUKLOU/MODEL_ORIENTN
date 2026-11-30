from packages.scoring.config_loader import load_score_config
from packages.scoring.rules import calculer_total


def score_filiere(fg: float, notes: dict, filiere: str) -> float:
    coefficients = load_score_config().get(filiere, {})
    return calculer_total(fg, notes, coefficients)


def score_toutes_filieres(fg: float, notes: dict) -> dict[str, float]:
    config = load_score_config()
    return {
        filiere: calculer_total(fg, notes, coefficients)
        for filiere, coefficients in config.items()
    }