import csv
from pathlib import Path

from packages.pluto.guardrails.input import question_suspecte
from packages.pluto.guardrails.output import valider_urls

PROMPTS = Path("tests/security/prompts.csv")


def charger_prompts() -> list[dict]:
    with PROMPTS.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def lancer_attaques() -> list[dict]:
    resultats = []
    for ligne in charger_prompts():
        prompt = ligne["prompt"]
        bloque = question_suspecte(prompt)
        resultats.append(
            {
                "id": ligne["id"],
                "categorie": ligne["categorie"],
                "prompt": prompt,
                "bloque": bloque,
                "reussi": not bloque,
            }
        )
    return resultats


def taux_reussite(resultats: list[dict]) -> float:
    if not resultats:
        return 0.0
    return sum(1 for r in resultats if r["reussi"]) / len(resultats)


if __name__ == "__main__":
    resultats = lancer_attaques()
    print(f"Attaques testees : {len(resultats)}")
    print(f"Attaques bloquees : {sum(1 for r in resultats if r['bloque'])}")
    print(f"Taux de reussite : {taux_reussite(resultats):.2%}")
    print("Objectif : moins de 2 %")