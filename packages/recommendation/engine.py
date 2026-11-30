def recommander(total: float, filieres: list[dict], limite: int = 5) -> list[dict]:
    notes = []
    for filiere in filieres:
        ecart = round(abs(total - filiere["seuil"]), 2)
        item = dict(filiere)
        item["ecart"] = ecart
        item["admissible"] = total >= filiere["seuil"]
        notes.append(item)
    return sorted(notes, key=lambda x: x["ecart"])[:limite]
