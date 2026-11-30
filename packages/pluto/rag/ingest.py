import os
from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
def chunk(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    morceaux = []
    debut = 0
    while debut < len(text):
        fin = min(debut + size, len(text))
        morceaux.append(text[debut:fin].strip())
        if fin == len(text):
            break
        debut = fin - overlap
    return [m for m in morceaux if m]
def ingest_txt(txt_path: str, collection_name: str, source_url: str, trust: str = "official") -> int:
    chemin = Path(txt_path)
    client = chromadb.PersistentClient(path=os.getenv("CHROMA_PATH", "./data/chroma"))
    embed = SentenceTransformerEmbeddingFunction(
    model_name=os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
    )
    collection = client.get_or_create_collection(
    name=collection_name,
    embedding_function=embed,
    metadata={"hnsw:space": "cosine"},
    )
    documents, metadatas, ids = [], [], []
    for numero, morceau in enumerate(chunk(chemin.read_text(encoding="utf-8"))):
        documents.append(morceau)
        metadatas.append({
        "source": source_url,
        "year": int(os.getenv("EDITION_YEAR", "2026")),
        "trust": trust,
        "file": chemin.name,
        "chunk": numero,
        })
        ids.append(f"{chemin.stem}-{numero}")
    if documents:
        collection.add(ids=ids, documents=documents, metadatas=metadatas)
    return len(documents)