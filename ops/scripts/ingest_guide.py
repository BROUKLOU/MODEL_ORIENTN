from packages.pluto.rag.ingest import ingest_txt

SOURCE = "data/curated/guide_2026.txt"
COLLECTION = "docs_2026"
URL = "https://www.orientation.tn/orient/pdf/guide_bm_tp_2026.pdf"

if __name__ == "__main__":
    nombre = ingest_txt(SOURCE, COLLECTION, URL)
    print(f"{nombre} fiches insérées dans {COLLECTION}")
