import re
import unicodedata
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
SORTIE = Path("data/curated/faculties_2026.csv")
SOURCE = (
    "https://catalog.data.gov.tn/fr/dataset/"
    "etablissements-publics-d-enseignement-superieur-en-tunisie"
)

ALIASES = {
    "nom": ["etablissement", "etablissements", "nom", "name", "libelle", "label_fr"],
    "universite": ["universite", "universite_rattachement", "etablissement_universite"],
    "gouvernorat": ["gouvernorat", "gouvernorat_sigle", "region"],
    "lat": ["latitude", "lat", "coord_y", "y"],
    "lon": ["longitude", "lon", "lng", "coord_x", "x"],
}


def normaliser(texte: str) -> str:
    texte = str(texte).strip().lower()
    texte = "".join(
        c for c in unicodedata.normalize("NFD", texte)
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[^a-z0-9]+", "_", texte).strip("_")


def lire_brut() -> pd.DataFrame:
    candidats = ["etablissements.csv", "etablissements.xlsx", "etablissements.xls"]
    for nom in candidats:
        chemin = RAW_DIR / nom
        if not chemin.exists():
            continue
        if chemin.suffix.lower() in {".xlsx", ".xls"}:
            return pd.read_excel(chemin)
        for encodage in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                return pd.read_csv(chemin, encoding=encodage)
            except UnicodeDecodeError:
                continue
    raise FileNotFoundError(
        "Aucun fichier trouve dans data/raw. Telecharge d'abord le fichier ouvert "
        "depuis la page data.gov.tn et enregistre-le sous data/raw/etablissements.csv"
    )


def main() -> None:
    df = lire_brut()
    print("Colonnes trouvees :", list(df.columns))

    par_norme = {normaliser(c): c for c in df.columns}
    correspondances = {}
    for cible, noms_possibles in ALIASES.items():
        for nom in noms_possibles:
            origine = par_norme.get(normaliser(nom))
            if origine is not None:
                correspondances[cible] = origine
                break
    print("Correspondances :", correspondances)

    sortie = pd.DataFrame()
    for cible in ("nom", "universite", "gouvernorat", "lat", "lon"):
        if cible in correspondances:
            sortie[cible] = df[correspondances[cible]].astype(str).str.strip()
        else:
            sortie[cible] = ""

    sortie["source"] = SOURCE
    sortie["trust"] = "official"
    sortie = sortie[sortie["nom"].ne("") & sortie["nom"].ne("nan")]
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    sortie.to_csv(SORTIE, index=False, encoding="utf-8")

    print(f"{len(sortie)} etablissements ecrits dans {SORTIE}")
    manquants = [c for c in ("lat", "lon") if c not in correspondances]
    if manquants:
        print(
            "Attention : colonnes non trouvees ->",
            ", ".join(manquants),
            ". La carte n'affichera pas ces points tant qu'ils ne sont pas renseignes.",
        )


if __name__ == "__main__":
    main()
