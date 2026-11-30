import csv
from pathlib import Path
def load_score_config(path: str = "data/curated/score_config_2026.csv") -> dict:
 config: dict = {}
 with Path(path).open(encoding="utf-8", newline="") as fichier:
    for ligne in csv.DictReader(fichier):
        if ligne["verified"] != "oui":
            continue
        config.setdefault(ligne["filiere"], {})[ligne["matiere"]] = int(ligne["coefficient"])
 return config
