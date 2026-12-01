"""Garde-fou de spécialisation : ORIENTn ne parle qu'orientation tunisienne."""

SUJETS = (
    "orientation",
    "universit",
    "facult",
    "filière",
    "filiere",
    "bac",
    "terminale",
    "première",
    "1ere",
    "licence",
    "master",
    "score",
    "seuil",
    "admission",
    "inscription",
    "étudiant",
    "etudiant",
    "école",
    "ecole",
    "institut",
    "établissement",
    "etablissement",
    "esen",
    "esprit",
    "supcom",
    "isamm",
    "iset",
    "insat",
    "enit",
    "fst",
    "fsb",
    "manouba",
    "concours",
    "roadmap",
    "métier",
    "metier",
    "carrière",
    "carriere",
    "stage",
    "emploi",
    "club",
    "événement",
    "evenement",
    "vie étudiante",
    "vie etudiante",
    "campus",
    "bourse",
    "rentrée",
    "guide officiel",
    "guide 2026",
    "document officiel",
    "recommand",
    "recommande",
    "choisir",
    "études",
    "etudes",
    "bonjour",
    "bonsoir",
    "salut",
    "coucou",
    "hello",
    "hey",
    "orientn",
    "pluto",
    "maths",
    "physique",
    "français",
    "francais",
    "arabe",
    "philosophie",
    "svt",
    "informatique",
    "économie",
    "economie",
    "droit",
    "médecine",
    "medecine",
    "ingénieur",
    "ingenieur",
    "avocat",
    "médecin",
    "medecin",
    "professeur",
    "enseignant",
    "architecte",
    "astuce",
    "réviser",
    "reviser",
    "conseil",
    "carte",
    "gouvernorat",
)

REPONSE_HORS_SUJET = (
    "Je suis ORIENTn, assistant spécialisé uniquement dans l’orientation "
    "universitaire en Tunisie. Je peux t’aider pour le score, les filières, "
    "les facultés, la roadmap professionnelle et la vie universitaire "
    "tunisienne. Je ne réponds pas aux questions en dehors de ce sujet."
)


def hors_sujet(question: str, historique: list[dict] | None = None) -> bool:
    """Vrai si la question est hors sujet, même en tenant compte de l'historique."""
    texte = question.lower()

    # Une suite de chiffres donnée après une question d'orientation reste dans le sujet.
    if any(mot in texte for mot in ("fg", "nscinf", "n.sc.inf", "inf", "maths")):
        return False

    for message in historique or []:
        if message.get("role") == "user":
            contenu = str(message.get("content", "")).lower()
            if any(mot in contenu for mot in SUJETS):
                return False

    return not any(mot in texte for mot in SUJETS)
