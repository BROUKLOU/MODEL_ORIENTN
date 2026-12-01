"""Accès web contrôlé : scraping uniquement sur une liste blanche vérifiée."""

import csv
import html as html_module
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

FACULTES = Path("data/curated/faculties_2026.csv")
CATALOGUE = Path("data/catalog/resources.csv")
DELAI = 10
LONGUEUR = 4000

_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_TTL = 600.0


def sources_autorisees() -> list[str]:
    """Renvoie les URL vérifiées déjà présentes dans les fichiers du projet."""
    urls: list[str] = []

    if FACULTES.exists():
        with FACULTES.open(encoding="utf-8", newline="") as fichier:
            for ligne in csv.DictReader(fichier):
                url = (ligne.get("source") or "").strip()
                if url.startswith("https://") and url not in urls:
                    urls.append(url)

    if CATALOGUE.exists():
        with CATALOGUE.open(encoding="utf-8", newline="") as fichier:
            for ligne in csv.DictReader(fichier):
                url = (ligne.get("url") or "").strip()
                verifie = (ligne.get("verified_at") or "").strip()
                if verifie and url.startswith("https://") and url not in urls:
                    urls.append(url)

    return urls


def _texte_brut(page: str) -> str:
    texte = re.sub(r"(?is)<(script|style).*?</\1>", " ", page)
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = html_module.unescape(texte)
    texte = re.sub(r"X{5,}", " ", texte)
    return re.sub(r"\s+", " ", texte).strip()


def _titres_liens(page: str) -> list[str]:
    """Titres réellement présents dans les balises <a> de la page."""
    titres: list[str] = []
    for correspondance in re.finditer(r"<a[^>]*>(.*?)</a>", page, re.I | re.S):
        titre = _texte_brut(correspondance.group(1))
        if (
            8 <= len(titre) <= 120
            and not titre.lower().startswith(
                ("accueil", "contact", "connexion", "nos services")
            )
        ):
            titres.append(titre)
    return list(dict.fromkeys(titres))[:12]


def _hote_autorise(url: str, urls_connues: list[str]) -> bool:
    hote = urlparse(url).netloc.lower()
    return any(urlparse(connue).netloc.lower() == hote for connue in urls_connues)


def _choisir_urls(question: str, urls: list[str]) -> list[str]:
    """Ouvre la page la plus pertinente selon le mot de la question."""
    q = question.lower()

    if any(mot in q for mot in ("club", "vie étudiante", "vie etudiante")):
        cibles = [u for u in urls if "club" in u.lower()]
        return cibles or urls

    if any(
        mot in q
        for mot in ("événement", "evenement", "event", "actualité", "actualite")
    ):
        cibles = [
            u
            for u in urls
            if any(k in u.lower() for k in ("event", "actualit"))
        ]
        return cibles or urls

    if any(
        mot in q
        for mot in ("facult", "universit", "établissement", "etablissement", "orientation")
    ):
        cibles = [
            u
            for u in urls
            if "catalog.data.gov.tn" in u or "universite.tn" in u
        ]
        return cibles or urls

    return urls


def _telecharger(url: str, urls_connues: list[str]) -> tuple[str, str]:
    """Télécharge une URL autorisée. Renvoie (texte, erreur)."""
    if not _hote_autorise(url, urls_connues):
        return "", f"{url} : hôte non autorisé"
    try:
        reponse = requests.get(url, timeout=DELAI, verify=False)
        reponse.raise_for_status()

        if url.lower().endswith(".pdf"):
            import pymupdf

            doc = pymupdf.open(stream=reponse.content, filetype="pdf")
            texte = _texte_brut("\n".join(page.get_text() for page in doc))
            titres = []
        else:
            texte = _texte_brut(reponse.text)
            titres = _titres_liens(reponse.text) if any(
                k in url.lower() for k in ("event", "club", "actualit")
            ) else []

        if len(texte) < 200:
            return "", f"{url} : page vide"
        if titres:
            texte = (
                "Titres trouvés sur la page : "
                + " | ".join(titres)
                + "\n\n"
                + texte
            )
        return texte[:LONGUEUR], ""
    except Exception as erreur:
        return "", f"{url} : {type(erreur).__name__}"


def rechercher_web(question: str, limite: int = 3) -> dict:
    """Recherche DuckDuckGo, puis ne garde que les URL de la liste blanche."""
    urls_connues = sources_autorisees()
    decouverts: list[str] = []

    try:
        from ddgs import DDGS

        resultats = DDGS().text(
            question + " orientation universitaire Tunisie", max_results=10
        )
        for resultat in resultats or []:
            url = (resultat.get("href") or "").strip()
            if url.startswith("https://") and _hote_autorise(url, urls_connues):
                if url not in decouverts:
                    decouverts.append(url)
    except Exception as erreur:
        return {"morceaux": [], "erreurs": [f"recherche : {type(erreur).__name__}"]}

    morceaux: list[dict] = []
    erreurs: list[str] = []
    for url in decouverts[:limite]:
        texte, erreur = _telecharger(url, urls_connues)
        if erreur:
            erreurs.append(erreur)
            continue
        morceaux.append({"text": texte, "source": url, "trust": "official"})

    return {"morceaux": morceaux, "erreurs": erreurs}


def recuperer_web(question: str, limite: int = 3) -> dict:
    """Scrape les pages autorisées. Aucune URL n'est générée par le LLM."""
    cle = question.strip().lower()
    if cle in _CACHE:
        horodatage, resultat = _CACHE[cle]
        if time.time() - horodatage < _CACHE_TTL:
            return {
                "morceaux": [dict(m) for m in resultat["morceaux"]],
                "erreurs": list(resultat["erreurs"]),
            }

    urls_connues = sources_autorisees()
    urls = _choisir_urls(question, urls_connues)

    morceaux: list[dict] = []
    erreurs: list[str] = []

    for url in urls[:limite]:
        texte, erreur = _telecharger(url, urls_connues)
        if erreur:
            erreurs.append(erreur)
            continue
        morceaux.append({"text": texte, "source": url, "trust": "official"})

    # Si rien n'a été récupéré, on tente une recherche DuckDuckGo.
    if not morceaux:
        recherche = rechercher_web(question, limite=limite)
        morceaux.extend(recherche["morceaux"])
        erreurs.extend(recherche["erreurs"])

    resultat = {"morceaux": morceaux, "erreurs": erreurs}
    _CACHE[cle] = (time.time(), resultat)
    return {"morceaux": [dict(m) for m in morceaux], "erreurs": list(erreurs)}
