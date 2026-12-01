"""Choix du tour principal et fiches des établissements du bac tunisien."""

import ast
import csv
import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from packages.pluto.score_flow import CHAMPS, Profil, normaliser

DATA = Path(__file__).resolve().parents[3] / "data"
CAPACITE = "https://www.reviserbac.tn/pdf/orientation/capacite-principale-2026.pdf"
ANNUAIRE = "https://catalog.data.gov.tn/fr/dataset/etablissements-publics-d-enseignement-superieur-en-tunisie"

DOMAINES = {
    "الآداب واللغات والمراحل التحضيرية الأدبية": ("Langues et lettres", "langues|lettres|traduction|litterature"),
    "العلوم الإنسانية والإجتماعية والدينية والتربية": ("Sciences humaines et éducation", "sciences humaines|sciences sociales|education|psychologie|sociologie"),
    "السياحة والتنشيط والرياضة والتربية البدنية": ("Tourisme et sport", "tourisme|sport|hotellerie"),
    "الثقافة والفنون الجميلة والفنون والحرف": ("Arts et design", "art|arts|design|cinema|musique"),
    "العلوم القانونية والعلوم السياسية": ("Droit et sciences politiques", "droit|juridique|sciences politiques"),
    "العلوم الإقتصادية وعلوم التصرف": ("Économie et gestion", "economie|gestion|commerce|finance|marketing"),
    "العلوم الصحيحة والتكنولوجيا": ("Sciences et technologies", "sciences et technologies|technologie|sciences exactes"),
    "الهندسة المعمارية والمراحل التحضيرية العلمية": ("Architecture et prépas scientifiques", "architecture|prepa|ingenierie|ingenieur"),
    "علوم الصحة والطب وطب الأسنان والصيدلة": ("Santé et médecine", "sante|medecine|pharmacie|soins"),
    "العلوم الفلاحية والبيوتكنولوجيا والبيئة": ("Agronomie et environnement", "agronomie|agriculture|environnement|biotechnologie"),
}

# Le suffixe est le code national de la filière dans le guide. Les autres
# intitulés restent affichés en arabe, tels qu'ils figurent dans le tableau.
FILIERES = {
    "101": "Licence en arabe", "102": "Licence en anglais", "103": "Licence en français",
    "104": "Licence en espagnol", "105": "Licence en italien", "106": "Licence en allemand",
    "107": "Licence en russe", "108": "Licence en chinois", "119": "Licence en langue des signes",
    "147": "Licence en traduction", "118": "Licence en anthropologie", "120": "Licence en sociologie",
    "121": "Licence en psychologie", "122": "Licence en philosophie", "123": "Licence en histoire",
    "124": "Licence en géographie", "125": "Licence en cartographie et SIG", "126": "Licence en restauration du patrimoine",
    "301": "Licence en droit", "346": "Licence en droit social",
    "311": "Licence en informatique de gestion", "312": "Licence en sciences économiques",
    "313": "Licence en finance islamique", "314": "Licence en analyse économique et des affaires",
    "318": "Licence en sciences de gestion", "347": "Licence en sciences du travail",
    "360": "Licence en gestion des technologies de l’information et de la communication",
    "377": "Bachelor en administration des affaires",
    "440": "Licence en animation touristique", "442": "Licence en animation jeunesse",
    "443": "Licence en médiation et animation culturelle", "450": "Licence en activités physiques et sportives",
    "452": "Licence en tourisme", "453": "Licence en hôtellerie",
    "470": "Licence en sciences de l’éducation", "473": "Licence en éducation spécialisée",
    "477": "Licence en éducation et enseignement",
    "200": "Licence en théâtre et arts du spectacle", "201": "Licence en musique et musicologie",
    "202": "Licence en arts plastiques", "203": "Architecture", "207": "Licence en design d’espace",
    "208": "Licence en design produit", "209": "Licence en design graphique",
    "244": "Licence en urbanisme et aménagement", "265": "Licence en cinéma et audiovisuel",
    "501": "Licence en chimie", "502": "Licence en physique-chimie", "503": "Licence en physique",
    "504": "Licence en physique et énergie", "505": "Licence en mathématiques appliquées",
    "506": "Licence en sciences des matériaux", "507": "Licence en mathématiques",
    "509": "Licence en sciences biologiques", "510": "Licence en sciences de la Terre",
    "511": "Licence en bioinformatique", "512": "Licence en biologie et environnement",
    "513": "Licence en sciences de la vie et de la Terre", "514": "Licence en chimie-biologie",
    "515": "Prépa intégrée en génie biologique et biomédical", "516": "Prépa intégrée en génie biomédical",
    "517": "Prépa intégrée en ingénierie des biotechnologies de la santé", "518": "Cycle préparatoire intégré",
    "519": "Cycle préparatoire scientifique intégré", "520": "Prépa intégrée en mathématiques, physique et informatique",
    "521": "Prépa intégrée en chimie et biologie appliquée", "522": "Cycle préparatoire scientifique",
    "523": "Licence en sciences de l’informatique", "524": "Licence en ingénierie des systèmes informatiques",
    "525": "Prépa intégrée en mathématiques, physique et chimie", "532": "Cycle préparatoire en technologie",
    "526": "Prépa intégrée en mathématiques, physique et informatique",
    "545": "Licence en biotechnologie médicale", "546": "Licence en biotechnologie",
    "547": "Licence en santé et sécurité au travail",
    "566": "Licence en technologies de l’informatique", "568": "Licence en génie civil",
    "570": "Licence en génie mécanique", "571": "Licence en génie électrique",
    "572": "Licence en sciences de l’information et de la communication",
    "573": "Licence en technologies de l’information et de la communication",
    "574": "Licence en génie textile", "577": "Licence en génie industriel", "588": "Licence en sciences de l’informatique, données massives",
    "611": "Licence en journalisme", "612": "Licence en communication", "613": "Licence en médias et récits numériques",
    "629": "Licence en électronique, électrotechnique et automatique", "671": "Licence en électromécanique",
    "672": "Licence en génie logistique", "674": "Licence en mécatronique",
    "700": "Médecine", "701": "Pharmacie", "702": "Médecine dentaire",
    "740": "Licence en anesthésie et réanimation", "741": "Licence en imagerie médicale et radiothérapie",
    "743": "Licence en biologie médicale", "744": "Licence en physiothérapie",
    "745": "Licence en orthophonie", "747": "Licence en nutrition humaine",
    "748": "Licence en ergothérapie", "759": "Licence en génie biomédical",
    "797": "Licence en sciences infirmières", "799": "Licence en maïeutique",
    "841": "Licence en sciences et techniques alimentaires", "844": "Licence en sciences agronomiques",
    "846": "Licence en sciences de la mer", "850": "Licence en topographie et aménagement du territoire",
}

ALIASES_ETABLISSEMENTS = {
    "301": ("fst", "faculte des sciences de tunis"),
    "407": ("insat", "institut national des sciences appliquees et de technologie"),
    "308": ("isi", "isi ariana", "isi el manar", "institut superieur d informatique"),
    "512": ("esen", "ecole superieure de l economie numerique"),
    "505": ("isamm", "isa2m"),
    "211": ("isg tunis", "isg"),
    "510": ("ensi",),
    "311": ("enit",),
    "432": ("istic",),
    "303": ("fdspt", "faculte de droit de tunis"),
    "304": ("fmt", "faculte de medecine de tunis"),
    "310": ("ipeiem",),
    "209": ("ipeit",),
    "1009": ("isgis",),
    "1301": ("iset charguia", "isetch"),
    "esprit": ("esprit",),
    "supcom": ("supcom",),
}

NOMS_CATALOGUE = {
    "كلية العلوم بتونس|جامعة تونس المنار": "301",
    "المعهد الوطني للعلوم التطبيقية والتكنولوجيا بتونس|جامعة قرطاج": "407",
    "المعهد العالي للاعلامية|جامعة تونس المنار": "308",
    "المعهد العالي للتصرف بتونس|جامعة تونس": "211",
    "المعهد التحضيري للدراسات الهندسية بالمنار|جامعة تونس المنار": "310",
    "كلية طب الاسنان بالمنستير|جامعة المنستير": "805",
    "المدرسة العليا لعلوم وتقنيات الصحة بتونس|جامعة تونس المنار": "312",
}

UNIVERSITES = {
    "جامعة تونس المنار": "Université de Tunis El Manar",
    "جامعة تونس": "Université de Tunis",
    "جامعة قرطاج": "Université de Carthage",
    "جامعة منوبة": "Université de la Manouba",
    "جامعة جندوبة": "Université de Jendouba",
    "جامعة سوسة": "Université de Sousse",
    "جامعة المنستير": "Université de Monastir",
    "جامعة القيروان": "Université de Kairouan",
    "جامعة صفاقس": "Université de Sfax",
    "جامعة قابس": "Université de Gabès",
    "جامعة قفصة": "Université de Gafsa",
    "جامعة الزيتونة": "Université Ez-Zitouna",
}


def mots(texte: str) -> str:
    return " ".join(re.findall(r"\w+", normaliser(texte)))


def contient(texte: str, cible: str) -> bool:
    return bool(cible and re.search(rf"(?<!\w){re.escape(cible)}(?!\w)", texte))


def _lire_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def _site(url: str) -> str:
    cible = url.strip()
    if not cible:
        return ""
    if "://" not in cible:
        cible = "https://" + cible
    parsed = urlparse(cible)
    return cible if parsed.scheme in ("http", "https") and parsed.hostname and "." in parsed.hostname else ""


@lru_cache(maxsize=1)
def campus_catalogue() -> dict[str, dict]:
    campus = {}
    for row in _lire_csv(DATA / "raw/etablissements.csv"):
        identifiant = row["etablissement_code"]
        if not identifiant or not row["label_fr"]:
            continue
        campus[identifiant] = {
            "nom": row["label_fr"], "nom_ar": row["label_ar"], "region": row["gouvernorat"],
            "site": _site(row["website"]), "lat": row["lat"], "lon": row["lon"],
        }
    with (DATA / "catalog/vie_etudiante.json").open(encoding="utf-8") as fichier:
        for identifiant, supplements in json.load(fichier).items():
            campus.setdefault(identifiant, {}).update(supplements)
    return campus


@lru_cache(maxsize=1)
def programmes() -> dict[str, dict]:
    choix = {}
    rows = _lire_csv(DATA / "curated/orientation_bac_tunisien_2026.csv")
    for row in sorted(rows, key=lambda row: -len(row["nom_ar"])):
        code = row["code"]
        nom_ar = row["nom_ar"]
        universite = row["universite_ar"]
        cle_nom = f"{mots(nom_ar)}|{mots(universite)}"
        identifiant = NOMS_CATALOGUE.get(cle_nom) or row["etablissement_id"] or cle_nom
        domaine = DOMAINES[row["domaine_ar"]][0]
        nom = FILIERES.get(code[-3:], row["filiere_ar"])
        if code not in choix:
            choix[code] = {
                "code": code, "nom": nom, "nom_ar": row["filiere_ar"],
                "domaine": domaine, "etablissement": identifiant,
                "etablissement_ar": nom_ar,
                "universite": UNIVERSITES.get(" ".join(universite.split()), universite),
                "specialite_ar": row["specialite_ar"], "conditions_ar": row["conditions_ar"],
                "sections": {},
            }
        formule = row["formule"]
        choix[code]["sections"][row["bac"]] = {
            "formule": formule, "source": f"{CAPACITE}#page={row['page_pdf']}",
            "reference": float(row["repere_2025"]) if row["repere_2025"] else None,
            "places": int(row["places_2026"]), "condition": row["condition_bac"] == "True",
        }
    return choix


def campus_pour(programme: dict) -> dict:
    return campus_catalogue().get(programme["etablissement"], {
        "nom": programme["etablissement_ar"], "region": "",
    })


def etablissements() -> dict[str, dict]:
    resultat = dict(campus_catalogue())
    for programme in programmes().values():
        resultat.setdefault(programme["etablissement"], campus_pour(programme))
    return resultat


def chercher_etablissement(question: str) -> list[str]:
    q = mots(question)
    if len(q) < 3:
        return []
    directs, partiels = [], []
    for identifiant, campus in etablissements().items():
        noms = (campus["nom"], campus.get("nom_ar", ""), *ALIASES_ETABLISSEMENTS.get(identifiant, ()))
        noms = tuple(mots(nom) for nom in noms if nom)
        if any(contient(q, nom) for nom in noms):
            directs.append(identifiant)
        elif len(q) >= 5 and any(contient(nom, q) for nom in noms):
            partiels.append(identifiant)
    if len(directs) > 1:
        directs.sort(key=lambda key: -len(mots(etablissements()[key]["nom"])))
    return directs or partiels


REGIONS = {
    "mannouba": "La Mannouba", "manouba": "La Mannouba", "le kef": "Le Kef",
    "kef": "Le Kef", "mednine": "Médenine", "medenine": "Médenine",
    "tounes": "Tunis", "صفاقس": "Sfax", "تونس": "Tunis", "سوسة": "Sousse",
    "نابل": "Nabeul", "بنزرت": "Bizerte", "منوبة": "La Mannouba",
}


@lru_cache(maxsize=1)
def _regions() -> dict[str, str]:
    regions = {mots(campus["region"]): campus["region"] for campus in campus_catalogue().values() if campus.get("region")}
    regions.update(REGIONS)
    return dict(sorted(regions.items(), key=lambda entry: -len(entry[0])))


def region_dans(question: str) -> str:
    q = mots(question)
    return next((region for alias, region in _regions().items() if contient(q, alias)), "")


def domaine_dans(question: str) -> str:
    q = mots(question)
    if any(contient(q, mot) for mot in ("informatique", "info", "data", "cybersecurite", "programmation", "اعلامية")):
        return "Informatique et numérique"
    return next((nom for nom, aliases in DOMAINES.values() if any(contient(q, alias) for alias in aliases.split("|"))), "")


@lru_cache(maxsize=64)
def _expression(formule: str) -> tuple[ast.Expression, tuple[str, ...]]:
    formule = re.sub(r"(?<=\d)(?=[A-Za-z])", "*", formule.upper().replace(" ", ""))
    formule = re.sub(r"\b(?:INF|FR)\b", lambda m: {"INF": "INFO", "FR": "F"}[m[0]], formule)
    arbre = ast.parse(formule, mode="eval")
    variables = tuple(dict.fromkeys(
        node.id for node in ast.walk(arbre) if isinstance(node, ast.Name) and node.id not in ("FG", "MAX")
    ))
    if not set(variables) <= CHAMPS.keys():
        raise ValueError("Matière de score inconnue")
    return arbre, variables


def champs_pour(formule: str) -> tuple[str, ...]:
    return _expression(formule)[1]


def score_pour(formule: str, fg: float, notes: dict) -> float:
    arbre, _ = _expression(formule)
    valeurs = {**notes, "FG": fg}

    def lire(node):
        match node:
            case ast.Constant(value=(int() | float()) as value):
                return value
            case ast.Name(id=key):
                return valeurs[key]
            case ast.Call(func=ast.Name(id="MAX"), args=args, keywords=[]):
                return max(lire(arg) for arg in args)
            case ast.BinOp(left=gauche, op=ast.Add(), right=droite):
                return lire(gauche) + lire(droite)
            case ast.BinOp(left=gauche, op=ast.Sub(), right=droite):
                return lire(gauche) - lire(droite)
            case ast.BinOp(left=gauche, op=ast.Mult(), right=droite):
                return lire(gauche) * lire(droite)
            case ast.BinOp(left=gauche, op=ast.Div(), right=droite):
                return lire(gauche) / lire(droite)
        raise ValueError("Formule de score inconnue")

    return lire(arbre.body)


def choix_avec_score(programme: dict, profil: Profil) -> dict:
    section = programme["sections"].get(profil.bac, {})
    total, manquantes = None, []
    formule = section.get("formule")
    if formule:
        try:
            manquantes = [champ for champ in champs_pour(formule) if champ not in profil.notes]
            if profil.fg is not None and not manquantes:
                total = score_pour(formule, profil.fg, profil.notes)
        except (ValueError, SyntaxError):
            formule = ""
    reference = section.get("reference")
    return {
        **programme, **section, "formule": formule, "T": total, "manquantes": manquantes,
        "ecart": total - reference if total is not None and reference is not None else None,
    }


def filtrer_programmes(profil: Profil) -> list[dict]:
    fg = profil.fg
    resultats = []
    for programme in programmes().values():
        if profil.bac and profil.bac not in programme["sections"]:
            continue
        if profil.region and _regions().get(mots(campus_pour(programme).get("region", ""))) != profil.region:
            continue
        nom = mots(programme["nom"] + " " + programme["nom_ar"])
        if profil.filtre and not contient(nom, mots(profil.filtre)):
            continue
        elif profil.domaine == "Informatique et numérique" and not any(
            mot in nom for mot in ("informatique", "اعلامية", "donnees", "numerique", "معلوماتية")
        ):
            continue
        elif profil.domaine and profil.domaine != "Informatique et numérique" and profil.domaine != programme["domaine"]:
            continue
        resultats.append(choix_avec_score(programme, profil) if fg is not None else {
            **programme, "T": None, "ecart": None, "manquantes": [],
        })
    resultats.sort(key=lambda p: (
        p["ecart"] is None,
        p["ecart"] is not None and p["ecart"] < 0,
        abs(p["ecart"]) if p["ecart"] is not None else 0,
        p["T"] is None,
        p["domaine"], p["nom"], p["code"],
    ))
    return resultats


def par_filiere(resultats: list[dict]) -> dict[str, list[dict]]:
    groupes = defaultdict(list)
    for choix in resultats:
        groupes[choix["code"][-3:]].append(choix)
    return dict(groupes)
