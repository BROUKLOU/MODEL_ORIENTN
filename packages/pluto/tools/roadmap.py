from packages.pluto.tools.youtube import search_youtube


def summer_prep(subject: str, level: str = "terminale", limit: int = 3) -> dict:
    videos = search_youtube(subject, level, max_results=limit)

    etapes = [
        {"jour": 1, "tache": f"Relire le chapitre : {subject}"},
        {"jour": 2, "tache": f"Regarder une vidéo sur : {subject}"},
        {"jour": 3, "tache": "Faire 5 exercices sans regarder la correction"},
        {"jour": 4, "tache": "Refaire uniquement les exercices ratés"},
    ]

    return {
        "matiere": subject,
        "niveau": level,
        "etapes": etapes,
        "videos": videos,
        "regle": (
            "Les vidéos proviennent de l'API YouTube. "
            "Aucune URL n'est générée par Pluto."
        ),
    }
