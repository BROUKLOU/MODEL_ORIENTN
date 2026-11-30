"""Vérification des réponses produites par le RAG."""

from packages.pluto.evaluation.rag_eval import extraire_urls, verifier_citations


def verifier_reponse(question: str, sources: list[str], reponse: str) -> dict:
    """Vérifie les citations et détecte les URL inventées."""
    return verifier_citations(question, sources, reponse)


def chunks_vides(chunks: list[dict]) -> bool:
    """Vrai si aucun morceau utile n'a été récupéré."""
    return not chunks or all(not chunk.get("text") for chunk in chunks)


def nb_urls_inventees(reponse: str, sources: list[str]) -> int:
    """Compte les URL écrites par le modèle mais absentes des sources."""
    return len(
        [u for u in extraire_urls(reponse) if u not in sources]
    )
