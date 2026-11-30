import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from dotenv import load_dotenv

from packages.pluto.tools.youtube import search_youtube

load_dotenv()

if __name__ == "__main__":
    videos = search_youtube("maths", "terminale", max_results=5)
    if not videos:
        print("Aucun resultat. Verifie YOUTUBE_API_KEY dans le fichier .env.")
    for video in videos:
        print(
            f"{video['url']} | {video['titre']} | "
            f"{video['source']} | {video['trust']}"
        )
