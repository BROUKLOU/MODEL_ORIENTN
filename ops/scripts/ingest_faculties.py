import os
from pathlib import Path

import chromadb
import pandas as pd
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

CSV = Path("data/curated/faculties_2026.csv")


def main() -> None:
    df = pd.read_csv(CSV, dtype=str).fillna("")

    client = chromadb.PersistentClient(
        path=os.getenv("CHROMA_PATH", "./data/chroma")
    )
    embed = SentenceTransformerEmbeddingFunction(
        model_name=os.getenv(
            "EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2"
        )
    )
    collection = client.get_or_create_collection(
        name="faculties_2026",
        embedding_function=embed,
        metadata={"hnsw:space": "cosine"},
    )

    documents, metadatas, ids = [], [], []
    for i, ligne in df.iterrows():
        documents.append(
            f"{ligne['nom']} — Universite : {ligne['universite']} "
            f"— Gouvernorat : {ligne['gouvernorat']}"
        )
        metadatas.append(
            {
                "nom": ligne["nom"],
                "universite": ligne["universite"],
                "gouvernorat": ligne["gouvernorat"],
                "lat": ligne["lat"],
                "lon": ligne["lon"],
                "source": ligne["source"],
                "trust": ligne["trust"],
                "year": int(os.getenv("EDITION_YEAR", "2026")),
                "chunk": i,
            }
        )
        ids.append(f"fac-{i}")

    if documents:
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"{len(documents)} facultes mises a jour dans faculties_2026")


if __name__ == "__main__":
    main()
