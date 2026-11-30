"""Récupération de morceaux pertinents dans la base ChromaDB."""

import os

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction


def _collection(collection_name: str = "docs_2026"):
    client = chromadb.PersistentClient(
        path=os.getenv("CHROMA_PATH", "./data/chroma")
    )
    embed = SentenceTransformerEmbeddingFunction(
        model_name=os.getenv(
            "EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2"
        )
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
            }
        )
    return chunks


def recuperer_texte(
    question: str, limite: int = 3, collection_name: str = "docs_2026"
) -> str:
    """Concatène les morceaux récupérés en un seul texte."""
    return "\n\n".join(
        chunk["text"] for chunk in recuperer_chunks(question, limite, collection_name)
    )
