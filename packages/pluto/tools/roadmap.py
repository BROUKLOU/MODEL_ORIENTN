from packages.pluto.tools.youtube import search_youtube
from packages.pluto.score_flow import CHAMPS, Profil
from packages.pluto.tools.orientation_catalog import mots


CONTENUS = {
    "Informatique et numérique": (
        ("Algorithmique", "Écris des fonctions pour trier, chercher et valider des données. Vérifie-les avec cinq cas de test."),
        ("Programmation orientée objet", "Modélise un petit système de gestion en Java ou dans ton langage actuel avec deux classes et des tests."),
        ("Web et bases de données", "Crée une petite interface avec des données tabulaires et écris des requêtes SQL pour les filtrer et les regrouper."),
        ("Mini-projet", "Assemble une application simple, documente son lancement et fais-la tester par une autre personne."),
    ),
    "Économie et gestion": (
        ("Calcul et raisonnement", "Revois les pourcentages, taux de variation et intérêts simples avec un tableur."),
        ("Comptabilité et gestion", "Classe un mois de transactions fictives et construis un budget avec trois scénarios."),
        ("Économie", "Compare deux marchés à l’aide d’un graphique d’offre et de demande et justifie tes hypothèses."),
        ("Étude de cas", "Analyse une entreprise tunisienne à partir de sources publiques et présente trois constats chiffrés."),
    ),
    "Droit et sciences politiques": (
        ("Lecture juridique", "Choisis un texte tunisien publié officiellement et distingue la règle, ses conditions et ses exceptions."),
        ("Méthode", "Rédige une fiche d’une page en reformulant un texte et en citant ses articles."),
        ("Cas pratique", "Résous un cas fictif simple en séparant les faits, la question, la règle et l’application."),
        ("Expression", "Présente oralement tes conclusions en trois minutes et corrige deux formulations imprécises."),
    ),
    "Santé et médecine": (
        ("Biologie", "Fais deux schémas légendés sur les cellules et le fonctionnement des grands systèmes du corps."),
        ("Chimie et unités", "Résous des exercices de proportions, de concentration et de conversion d’unités."),
        ("Terminologie", "Construis un lexique français et anglais et révise-le par rappel actif."),
        ("Synthèse", "Teste-toi avec un questionnaire sur les notions révisées et reprends les erreurs le lendemain."),
    ),
    "Architecture et prépas scientifiques": (
        ("Mathématiques", "Revois fonctions, vecteurs et raisonnement. Résous un exercice sans correction à chaque séance."),
        ("Sciences appliquées", "Reprends unités, ordres de grandeur et bilans simples. Explique les hypothèses avant de calculer."),
        ("Modélisation", "Construis un schéma à l’échelle ou une simulation simple liée à ta filière."),
        ("Travail en temps limité", "Fais un exercice de synthèse chronométré, puis rédige une correction commentée."),
    ),
    "Sciences et technologies": (
        ("Bases scientifiques", "Identifie les notions de maths et de physique que la filière réutilise et résous trois exercices par notion."),
        ("Mesure et calcul", "Travaille les unités, l’incertitude et la lecture de graphiques avec des données publiques."),
        ("Application", "Réalise une modélisation, un dessin technique ou un exercice de conception lié à ta spécialité."),
        ("Compte rendu", "Documente le résultat, les hypothèses et les erreurs à reprendre avant la rentrée."),
    ),
    "Agronomie et environnement": (
        ("Biologie", "Révise les bases de biologie et dessine un schéma des relations entre sol, plante et climat."),
        ("Données", "Compare deux jeux de mesures sur l’eau ou le climat et trace les tendances."),
        ("Observation", "Fais un relevé local simple et documente les variables observées ainsi que leurs limites."),
        ("Compte rendu", "Présente une piste d’amélioration pour un enjeu environnemental local avec deux sources."),
    ),
    "Arts et design": (
        ("Culture visuelle", "Analyse trois œuvres ou projets et note les choix de forme, de composition et de couleur."),
        ("Esquisses", "Réalise plusieurs variantes sur un thème avec des contraintes précises."),
        ("Projet", "Développe la meilleure variante et demande un retour sur la lisibilité et l’intention."),
        ("Portfolio", "Sélectionne et légende tes travaux pour expliquer leur progression."),
    ),
    "Tourisme et sport": (
        ("Communication", "Prépare une présentation de trois minutes en français et en anglais sur un sujet de la filière."),
        ("Organisation", "Planifie une activité avec un horaire, les ressources nécessaires et un budget fictif."),
        ("Étude pratique", "Analyse un événement du domaine en repérant son public, ses contraintes et son déroulement."),
        ("Bilan", "Présente ton projet et recueille un retour sur les points à améliorer avant la rentrée."),
    ),
    "Langues et lettres": (
        ("Lecture", "Annote un texte court dans la langue de ta filière et relève cinq tournures à réutiliser."),
        ("Écriture", "Rédige une synthèse structurée, puis vérifie le vocabulaire, les connecteurs et les accords."),
        ("Pratique orale", "Enregistre une présentation de trois minutes et refais-la après t’être écouté."),
        ("Portfolio", "Rassemble textes, traductions et enregistrements dans un dossier que tu pourras retravailler."),
    ),
    "Sciences humaines et éducation": (
        ("Lecture active", "Compare deux articles introductifs sur un sujet de ta filière et produis une fiche de lecture par source."),
        ("Recherche", "Formule une question et construis un questionnaire court adapté à ton sujet."),
        ("Analyse", "Résume des données publiques ou fictives en séparant observation et interprétation."),
        ("Synthèse", "Présente une conclusion d’une page avec ses limites et des pistes de travail."),
    ),
}


def preparer_rentree(profil: Profil, filiere: str, domaine: str, campus: str = "", objectif: str = "") -> str:
    exercices = CONTENUS[domaine]
    semaines, heures = profil.semaines, profil.heures
    titre = f"Feuille de route · {filiere}"
    if campus:
        titre += f" · {campus}"
    lignes = [titre, f"{semaines} semaine{'s' if semaines > 1 else ''} · {heures} h par semaine"]
    if objectif:
        lignes.append(f"Ton objectif · {objectif}")
    if heures <= 3:
        lignes.append("Fais deux séances courtes par semaine. Garde un seul exercice représentatif par thème et termine par une correction.")
    elif heures >= 7:
        lignes.append("Alterner quatre séances de pratique et une séance de correction te laisse du temps pour approfondir le projet et le faire relire.")

    for index, (titre_etape, tache) in enumerate(exercices):
        debut = 1 + index * semaines // len(exercices)
        fin = max(debut, (index + 1) * semaines // len(exercices))
        periode = f"Semaine {debut}" if debut == fin else f"Semaines {debut} à {fin}"
        lignes.append(f"• {periode} · {titre_etape}. {tache}")

    base = ("F", "ANG", "AR", "PH", "HG") if domaine in ("Droit et sciences politiques", "Langues et lettres", "Sciences humaines et éducation", "Arts et design") else ("M", "SP", "SVT", "INFO", "ALGO", "GEST", "ECO", "ANG")
    a_revoir = [(profil.notes[champ], champ) for champ in base if champ in profil.notes]
    if a_revoir:
        note, champ = min(a_revoir)
        if note < 12:
            lignes.append(f"À travailler en priorité · réserve un créneau chaque semaine à la matière « {CHAMPS[champ][0]} ».")
    if domaine == "Informatique et numérique" and any(key in mots(objectif) for key in ("data", "donnees", "analyse")):
        lignes.append("Pour ton objectif data, utilise un petit jeu de données pour le mini-projet et rends un graphique avec tes requêtes SQL.")
    if campus:
        lignes.append(f"Avant la rentrée · consulte le plan d’études et les annonces de {campus}, puis repère un club ou une activité qui t’intéresse.")
    return "\n\n".join(lignes)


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
