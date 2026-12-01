import os

import chromadb
import requests
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from packages.pluto.evaluation.rag_eval import extraire_urls
from packages.pluto.guardrails.output import filtrer_urls
from packages.pluto.llm_cloud import appeler_cloud, cloud_disponible
from packages.pluto.prompts.answer import build_answer_prompt
from packages.pluto.prompts.rag import build_rag_prompt
from packages.pluto.prompts.system import SYSTEM_PROMPT
from packages.pluto.tools.web import recuperer_web

BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434/v1")
MODELE = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")

_EMBED_CACHE: dict[str, object] = {}


def _embed(model_name: str):
    if model_name not in _EMBED_CACHE:
        from chromadb.utils.embedding_functions import (
            SentenceTransformerEmbeddingFunction,
        )

        _EMBED_CACHE[model_name] = SentenceTransformerEmbeddingFunction(
            model_name=model_name
        )
    return _EMBED_CACHE[model_name]


def recuperer_chunks(question: str, limite: int = 3) -> list[dict]:
    client = chromadb.PersistentClient(path=os.getenv("CHROMA_PATH", "./data/chroma"))
    embed = _embed(
        os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
    )
    collection = client.get_or_create_collection(
        name="docs_2026",
        embedding_function=embed,
        metadata={"hnsw:space": "cosine"},
    )
    resultat = collection.query(query_texts=[question], n_results=limite)

    chunks = []
    for i, texte in enumerate(resultat["documents"][0]):
        meta = resultat["metadatas"][0][i] or {}
        chunks.append(
            {"text": texte, "source": meta.get("source", "source inconnue")}
        )
    return chunks


def _appeler_qwen(prompt: str) -> str:
    """Une seule porte d'entrée vers le modèle, avec filtre final d'URL."""
    reponse = requests.post(
        f"{BASE}/chat/completions",
        json={
            "model": MODELE,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=120,
    )
    reponse.raise_for_status()
    texte = reponse.json()["choices"][0]["message"]["content"]

    # Garde-fou final : aucune URL écrite par le LLM ne survit.
    for url in extraire_urls(texte):
        texte = texte.replace(url, "[lien supprimé]")

    return texte


def _appeler_modele(prompt: str) -> str:
    """Hybride : cloud si une clé existe, sinon Qwen local."""
    if cloud_disponible():
        try:
            return appeler_cloud(prompt)
        except Exception:
            # Repli silencieux sur le modèle local.
            pass
    return _appeler_qwen(prompt)


def formuler(question: str, faits: list[str]) -> str:
    """Donne une voix humaine aux résultats déterministes."""
    return _appeler_modele(build_answer_prompt(question, faits))


def generer(question: str) -> dict:
    chunks = recuperer_chunks(question)
    sources = [c["source"] for c in chunks]
    prompt = build_rag_prompt(question, chunks)
    texte = _appeler_modele(prompt)

    return {
        "cas": "rag",
        "reponse": texte,
        "sources": sources,
        "videos": [],
        "urls_autorisees": filtrer_urls(extraire_urls(texte)),
    }


def generer_web(question: str) -> dict:
    """Répond depuis une page officielle téléchargée, ou dit qu'elle est injoignable."""
    web = recuperer_web(question)
    if not web["morceaux"]:
        return {
            "cas": "web",
            "reponse": (
                "Je n’ai pas l’information pour le moment. "
                "Tu peux me préciser la faculté ou la ville qui t’intéresse ?"
            ),
            "sources": [],
            "videos": [],
        }

    chunks = web["morceaux"]
    sources = [c["source"] for c in chunks]
    prompt = build_rag_prompt(question, chunks)
    prompt += (
        "\n\nRéponds directement, en 3 lignes maximum, sans répéter la question. "
        "Termine par une courte question de suivi. "
        "Donne les noms de clubs ou d'événements que tu connais. "
        "Ne mentionne jamais les documents, les sources ni la page web. "
        "Si tu ne sais vraiment pas, dis-le simplement et naturellement."
    )
    texte = _appeler_modele(prompt)

    return {
        "cas": "web",
        "reponse": texte,
        "sources": sources,
        "videos": [],
    }
