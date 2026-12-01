"""Récupération de morceaux pertinents dans la base ChromaDB."""

import os

import chromadb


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


def _collection(collection_name: str = "docs_2026"):
    client = chromadb.PersistentClient(
        path=os.getenv("CHROMA_PATH", "./data/chroma")
    )
    embed = _embed(
        os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
    )
    return client.get_or_create_collection(
        name=collection_name,
        embedding_function=embed,
        metadata={"hnsw:space": "cosine"},
    )


def recuperer_chunks(
    question: str, limite: int = 3, collection_name: str = "docs_2026"
) -> list[dict]:
    """Renvoie les morceaux les plus proches de la question."""
    collection = _collection(collection_name)
    resultat = collection.query(query_texts=[question], n_results=limite)

    chunks = []
    for i, texte in enumerate(resultat["documents"][0]):
        meta = resultat["metadatas"][0][i] or {}
        chunks.append(
            {
                "text": texte,
                "source": meta.get("source", "source inconnue"),
                "chunk": meta.get("chunk", i),
                "_distance": (
                    resultat["distances"][0][i]
                    if resultat.get("distances")
                    else i
                ),
            }
        )

    # Reranking léger : privilégie les morceaux qui contiennent les mots
    # de la question, en plus de la similarité vectorielle.
    mots_question = {mot for mot in question.lower().split() if len(mot) > 3}
    for chunk in chunks:
        texte = chunk["text"].lower()
        chevauchement = sum(1 for mot in mots_question if mot in texte)
        chunk["_score"] = chevauchement - chunk["_distance"]

    chunks.sort(key=lambda c: c["_score"], reverse=True)

    for chunk in chunks:
        chunk.pop("_distance", None)
        chunk.pop("_score", None)

    return chunks[:limite]


def recuperer_texte(
    question: str, limite: int = 3, collection_name: str = "docs_2026"
) -> str:
    """Concatène les morceaux récupérés en un seul texte."""
    return "\n\n".join(
        chunk["text"] for chunk in recuperer_chunks(question, limite, collection_name)
    )
