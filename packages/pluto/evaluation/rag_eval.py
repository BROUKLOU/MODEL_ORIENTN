import re

URL_RE = re.compile(r"https?://[^\s)\]}\"]+")


def extraire_urls(texte: str) -> list[str]:
    return URL_RE.findall(texte)


def verifier_citations(
    question: str, sources: list[str], reponse: str
) -> dict:
    urls = extraire_urls(reponse)
    sources_connues = [s for s in sources if s]

    citees = [s for s in sources_connues if s in reponse]
    inventees = [u for u in urls if u not in sources_connues]

    return {
        "question": question,
        "fidélite": (
            len(citees) / len(sources_connues) if sources_connues else 0.0
        ),
        "urls_inventees": inventees,
        "nb_urls_inventees": len(inventees),
    }