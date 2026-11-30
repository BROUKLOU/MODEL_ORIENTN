import datetime as dt
import json
import os
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()

API = "https://www.googleapis.com/youtube/v3/search"
CACHE = Path("data/catalog/youtube_cache.json")
HOTES_AUTORISES = ("www.youtube.com", "youtube.com", "youtu.be")


def _cle_cache(subject: str, level: str, max_results: int) -> str:
    return f"{subject.strip().lower()}|{level.strip().lower()}|{max_results}"


def _lire_cache() -> dict:
    if not CACHE.exists():
        return {}
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _ecrire_cache(cache: dict) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(
        json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def search_youtube(
    subject: str,
    level: str = "",
    max_results: int = 5,
    use_cache: bool = True,
) -> list[dict]:
    key = os.getenv("YOUTUBE_API_KEY")
    if not key:
        return []

    cle = _cle_cache(subject, level, max_results)
    cache = _lire_cache()
    if use_cache and cle in cache:
        return cache[cle]

    query = " ".join(
        morceau for morceau in (subject, level, "bac tunisie") if morceau
    )
    params = {
        "part": "snippet",
        "type": "video",
        "maxResults": max(1, min(max_results, 50)),
        "q": query,
        "key": key,
        "safeSearch": "strict",
        "regionCode": "TN",
    }

    reponse = requests.get(API, params=params, timeout=15)
    reponse.raise_for_status()
    donnees = reponse.json()

    resultats = []
    for item in donnees.get("items", []):
        video_id = item.get("id", {}).get("videoId")
        if not video_id:
            continue
        extrait = item.get("snippet", {})
        resultats.append(
            {
                "id": video_id,
                "titre": extrait.get("title", ""),
                "type": "video",
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "source": extrait.get("channelTitle", ""),
                "verified_at": dt.date.today().isoformat(),
                "trust": "youtube_api",
                "level": level,
                "tags": subject,
            }
        )

    if use_cache:
        cache[cle] = resultats
        _ecrire_cache(cache)
    return resultats


def url_autorisee(url: str) -> bool:
    try:
        hote = urlparse(url).netloc.lower()
    except Exception:
        return False
    return any(
        hote == hote_autorise or hote.endswith("." + hote_autorise)
        for hote_autorise in HOTES_AUTORISES
    )
