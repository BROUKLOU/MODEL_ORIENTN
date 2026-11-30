def moyenne_specifique(notes: dict, coefficients: dict) -> float:
    poids = sum(coefficients.get(matiere, 1) for matiere in notes)
    if poids == 0:
        return 0.0
    return sum(
        notes[matiere] * coefficients.get(matiere, 1) for matiere in notes
    ) / poids


def calculer_total(fg: float, notes: dict, coefficients: dict) -> float:
    return round(fg + moyenne_specifique(notes, coefficients), 2)
