"""Pont optionnel vers un modèle cloud compatible OpenAI.

Aucune clé n'est écrite ici : elle doit être fournie par l'environnement
(CLOUD_API_KEY). Sans clé, Pluto reste sur Qwen en local.
"""

import os

import requests

from packages.pluto.evaluation.rag_eval import extraire_urls
from packages.pluto.prompts.system import SYSTEM_PROMPT

BASE_PAR_DEFAUT = "https://generativelanguage.googleapis.com/v1beta/openai"
MODELE_PAR_DEFAUT = "gemini-2.5-flash"


def configuration() -> tuple[str, str, str]:
    return (
        os.getenv("CLOUD_BASE", BASE_PAR_DEFAUT),
        os.getenv("CLOUD_MODEL", MODELE_PAR_DEFAUT),
        os.getenv("CLOUD_API_KEY", ""),
    )


def cloud_disponible() -> bool:
    """Vrai seulement si une clé a été fournie par l'utilisateur."""
    return bool(configuration()[2].strip())


def appeler_cloud(prompt: str) -> str:
    """Appelle le modèle cloud, puis supprime toute URL inventée."""
    base, modele, cle = configuration()
    reponse = requests.post(
        f"{base.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {cle}"},
        json={
            "model": modele,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=60,
    )
    reponse.raise_for_status()
    texte = reponse.json()["choices"][0]["message"]["content"]

    for url in extraire_urls(texte):
        texte = texte.replace(url, "[lien supprimé]")

    return texte
