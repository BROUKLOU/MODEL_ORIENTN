"""Conversation autour des scores, des choix et de la préparation à la rentrée."""

import re
from datetime import datetime, timedelta, timezone

from packages.pluto.guardrails.input import question_suspecte
from packages.pluto.guardrails.scope import REPONSE_HORS_SUJET, hors_sujet
from packages.pluto.score_flow import (
    CHAMPS, FG, Profil, demander_bac, demander_notes, detecter_bac,
    lire_notes, normaliser, profil_actuel,
)
from packages.pluto.scoring.fg_officiel import GUIDE, SERIES, formule_fg
from packages.pluto.tools.orientation_catalog import (
    ANNUAIRE, CAPACITE, campus_pour, chercher_etablissement, choix_avec_score, contient,
    domaine_dans, etablissements, filtrer_programmes, mots, par_filiere,
    programmes, region_dans,
)
from packages.pluto.tools.roadmap import preparer_rentree

PORTAIL = "https://www.orientation.tn/orient/fr.jsp"
INSCRIPTION = "https://www.inscription.tn/"
TAILLE_PAGE = 5


def action(label: str, message: str = "") -> dict:
    return {"label": label, "message": message or label}


def _reponse(cas: str, texte: str, *, actions=(), liens=None) -> dict:
    liens = liens or {}
    return {
        "cas": cas, "reponse": texte, "actions": list(actions),
        "links": [{"label": label, "url": url} for label, url in liens.items()],
        "sources": list(dict.fromkeys(liens.values())),
    }


def _nombre(valeur: float) -> str:
    return f"{valeur:.3f}".rstrip("0").rstrip(".").replace(".", ",")


def _score_rappel(profil: Profil) -> str:
    if profil.fg is None:
        return ""
    origine = "saisi" if profil.fg_saisi is not None else "calculé"
    return f"Ton FG {origine} est de {_nombre(profil.fg)} points."


def _apres_notes(profil: Profil) -> dict:
    profil.page, profil.champ = 0, ""
    resultat = _recommandations(profil)
    resultat["cas"] = "score"
    if profil.choix:
        resultat["reponse"] += "\n\nChoisis une filière ou précise un domaine ou un gouvernorat, par exemple « informatique à Sfax »."
    else:
        resultat["reponse"] = f"{_score_rappel(profil)}\n\n{resultat['reponse']}"
    resultat["links"].append({"label": "Formules du bac tunisien, guide 2026", "url": f"{GUIDE}#page=18"})
    resultat["sources"].append(f"{GUIDE}#page=18")
    resultat["actions"].append(action("Nouveau calcul"))
    return resultat


def _ligne_score(choix: dict) -> str:
    if choix["T"] is not None:
        texte = f"score T {_nombre(choix['T'])}"
        if choix["ecart"] is not None:
            ecart = choix["ecart"]
            texte += f" · repère 2025 {_nombre(choix['reference'])} ({'+' if ecart >= 0 else '−'}{_nombre(abs(ecart))} pt)"
        else:
            texte += " · repère 2025 non publié"
        return texte
    if choix["manquantes"]:
        return "note à compléter : " + ", ".join(CHAMPS[c][0] for c in choix["manquantes"])
    if choix.get("reference") is not None:
        return f"repère 2025 {_nombre(choix['reference'])}"
    return ""


def _recommandations(profil: Profil, filiere: str = "") -> dict:
    lignes = filtrer_programmes(profil)
    groupes = par_filiere(lignes)
    if filiere and filiere not in groupes:
        profil.choix = []
        return _reponse("recommend", "Je n’ai trouvé aucun établissement pour cette filière avec tes filtres.", actions=[action("Toutes les filières")])

    if not lignes:
        profil.etape, profil.choix = "resultats", []
        return _reponse(
            "recommend", "Aucune filière trouvée avec ces critères. Tu peux changer de domaine ou de gouvernorat.",
            actions=[action("Toutes les filières"), action("Calculer mon score")],
        )

    profil.etape = "resultats"
    resultats = list(groupes[filiere]) if filiere else [groupe[0] for groupe in groupes.values()]
    debut = profil.page * TAILLE_PAGE
    if debut >= len(resultats):
        profil.page = debut = 0
    page = resultats[debut:debut + TAILLE_PAGE]
    profil.choix = [p["code"] if filiere else f"filiere:{p['code'][-3:]}" for p in page]
    filtres = " · ".join(filter(None, (profil.filtre or profil.domaine, profil.region)))
    titre = f"Établissements · {page[0]['nom']}" if filiere else "Filières à explorer"
    if filtres:
        titre += f" · {filtres}"
    if not filiere and profil.fg is not None:
        titre = f"{_score_rappel(profil)}\n\n{titre}"
    texte, actions = [titre], []
    for index, choix in enumerate(page, 1):
        campus = campus_pour(choix)
        detail = _ligne_score(choix)
        if filiere:
            titre_choix = f"{campus['nom']} · #{choix['code']}"
            message = f"Choisir #{choix['code']}"
        else:
            titre_choix = f"{choix['nom']} · exemple : {campus['nom']}"
            message = f"Voir la filière #{choix['code'][-3:]}"
        texte.append(f"{index}. {titre_choix}" + (f" · {detail}" if detail else ""))
        actions.append(action(campus["nom"] if filiere else choix["nom"], message))
    if debut + len(page) < len(resultats):
        message = f"Plus d’établissements #{filiere}" if filiere else "Autres filières"
        actions.append(action("Voir la suite", message))
    if profil.fg is None:
        actions.append(action("Calculer mon score"))
    if profil.fg is not None:
        texte.append("Scores T avant bonification géographique. Les repères 2025 varient selon le bac et ne garantissent aucune affectation.")
    return _reponse("recommend", "\n\n".join(texte), actions=actions, liens={"Tableaux du tour principal 2026": CAPACITE})


def _liste_etablissements(profil: Profil, ids: list[str], titre: str) -> dict:
    if not ids:
        return _reponse("faculty", "Je n’ai pas trouvé d’établissement correspondant. Essaie son nom complet, son sigle ou un gouvernorat.")
    campus = etablissements()
    ids = ids[:TAILLE_PAGE]
    profil.choix = [f"campus:{identifiant}" for identifiant in ids]
    profil.etape = "etablissements"
    actions = [action(campus[key]["nom"], f"Fiche établissement {key}" if key.isascii() else campus[key]["nom"]) for key in ids]
    lignes = [f"{i}. {campus[key]['nom']}" for i, key in enumerate(ids, 1)]
    return _reponse("faculty", titre + "\n\n" + "\n".join(lignes), actions=actions, liens={"Annuaire public des établissements": ANNUAIRE})


def _fiche(profil: Profil, identifiant: str, programme: dict | None = None, vue: str = "") -> dict:
    campus = etablissements().get(identifiant)
    if not campus:
        return _reponse("faculty", "Quel établissement veux-tu consulter ? Indique son nom, son sigle ou le code de la filière.")
    if profil.etablissement != identifiant:
        profil.code, profil.champ = "", ""
    profil.etablissement = identifiant
    profil.etape = "fiche"
    if programme and programme["code"] != profil.code:
        profil.code, profil.champ = programme["code"], ""
    programme = programmes().get(profil.code)
    offres = [p for p in programmes().values() if p["etablissement"] == identifiant]
    liens = {}
    if campus.get("site"):
        liens["Site de l’établissement"] = campus["site"]
    liens.update(campus.get("liens", {}))
    if campus.get("lat") and campus.get("lon"):
        lat, lon = float(campus["lat"]), float(campus["lon"])
        liens["Campus sur la carte"] = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}"
    cadre = f"{campus['nom']}" + (f" · {campus['region']}" if campus.get("region") else "")
    universite = next((p["universite"] for p in offres if p["universite"]), "")
    if universite and not vue:
        cadre += f"\n{universite}"
    lignes, actions = [cadre], []

    if programme and not vue:
        choix = choix_avec_score(programme, profil)
        detail = [f"Ton choix · {programme['nom']} (#{programme['code']})"]
        if programme["specialite_ar"] != programme["nom_ar"]:
            detail.append(f"Parcours indiqués dans le guide · {programme['specialite_ar']}")
        if profil.bac and profil.bac not in programme["sections"]:
            detail.append(f"Ce code n’est pas ouvert au bac {SERIES[profil.bac][0]} dans le tableau du tour principal 2026.")
        score = _ligne_score(choix)
        if score:
            detail.append(score[0].upper() + score[1:])
        if choix["formule"]:
            detail.append(f"Formule · {choix['formule']} · {choix['places']} place(s) dans cette section au tour principal 2026.")
        if choix.get("condition"):
            detail.append("Cette section du bac est soumise à une condition supplémentaire. Vérifie la ligne du guide.")
        if programme["conditions_ar"]:
            detail.append(f"Conditions du guide · {programme['conditions_ar']}")
        source = choix.get("source") or next(iter(programme["sections"].values()))["source"]
        liens["Ligne du guide du tour principal 2026"] = source
        if choix["T"] is not None:
            detail.append("Score T avant bonification géographique.")
        if profil.fg is not None and choix["manquantes"]:
            actions.append(action("Compléter le score T"))
        lignes.append("\n".join(detail))

    if vue in ("", "formations"):
        pertinentes = [p for p in offres if not profil.bac or profil.bac in p["sections"]]
        affichage = pertinentes or offres
        if affichage:
            plafond = min(len(affichage), 18 if vue == "formations" else TAILLE_PAGE)
            titre = "Filières ouvertes à ton bac" if profil.bac and pertinentes else "Filières du catalogue"
            lignes.append(titre + f" · {plafond} sur {len(affichage)}\n" + "\n".join(
                f"• {p['nom']} · #{p['code']}" for p in affichage[:plafond]
            ))
            if not programme or vue == "formations":
                actions.extend(action(p["nom"], f"Choisir #{p['code']}") for p in affichage[:TAILLE_PAGE])
            if vue != "formations" and len(affichage) > TAILLE_PAGE:
                actions.append(action("Voir les formations", "Formations de cette faculté"))
        elif vue == "formations" or not programme:
            lignes.append("Je n’ai pas de filière du tour principal 2026 liée à cet établissement. Consulte le site de l’établissement pour ses conditions et ses formations.")

    if vue in ("", "clubs"):
        clubs = campus.get("clubs", [])
        pages_clubs = any("club" in mots(label) or "etudiante" in mots(label) for label in liens)
        if clubs:
            lignes.append("Clubs recensés · " + ", ".join(clubs) + ". Vérifie les modalités d’adhésion auprès du campus.")
        elif pages_clubs:
            lignes.append("Consulte la page de vie étudiante pour la liste des clubs et les modalités d’adhésion.")
        else:
            lignes.append("Je n’ai pas de liste de clubs vérifiée pour cet établissement. Le site du campus ou la scolarité peut te renseigner.")

    if vue in ("", "events"):
        aujourdhui = datetime.now(timezone(timedelta(hours=1))).date().isoformat()
        evenements = [event for event in campus.get("evenements", []) if event["jusqu_au"] >= aujourdhui]
        pages_events = any("evenements" in mots(label) or "actualites" in mots(label) for label in liens)
        if evenements:
            lignes.append("Événements annoncés\n" + "\n".join(f"• {event['nom']} · {event['detail']}" for event in evenements))
        elif pages_events:
            lignes.append("Événements et activités · les liens du campus donnent le programme et les dates à jour.")
        else:
            lignes.append("Je n’ai pas de calendrier d’événements vérifié pour cet établissement. Consulte les annonces du campus pour les prochaines dates.")
    if vue == "contact":
        lignes.append("Pour contacter la scolarité ou consulter les annonces d’inscription, ouvre le site de l’établissement.")
    if vue == "carte":
        lignes.append("Ouvre la carte pour localiser le campus." if "Campus sur la carte" in liens else "Les coordonnées de ce campus ne figurent pas dans l’annuaire.")
    if not liens:
        liens["Annuaire public des établissements"] = ANNUAIRE
    actions = [action("Créer ma feuille de route", "Roadmap pour ce choix"), *actions]
    if profil.bac and profil.fg is None:
        actions.append(action("Reprendre le calcul", "Continuer mes notes"))
    return _reponse("faculty", "\n\n".join(lignes), actions=actions[:8], liens=liens)


FAQ = (
    (("licence", "lmd", "mastere", "mastère", "master"), "Une licence se déroule généralement en trois ans après le bac. Elle peut mener à un mastère, à des concours selon le parcours ou à une insertion professionnelle. Compare surtout les parcours proposés et les conditions d’accès."),
    (("bourse", "foyer", "logement", "restaurant universitaire"), "Les demandes de bourse et de logement se font auprès de l’office des œuvres universitaires de ton établissement. Vérifie l’office de rattachement, ses conditions et le calendrier de l’année concernée. Prépare les pièces demandées avant la période de dépôt."),
    (("bonification", "bonus geographique"), "Le guide prévoit une majoration de 7 % pour certaines filières en fonction du gouvernorat du lycée ou du centre d’examen, avec des exceptions. Le chat affiche le score T avant majoration. Vérifie l’éligibilité de ton code dans les listes du guide."),
    (("inscription", "inscrire", "rentree", "documents"), "Une fois affecté, vérifie les annonces de l’établissement, effectue l’inscription en ligne si elle est demandée et conserve le reçu. La scolarité communique le dossier et les dates propres au campus."),
    (("reorientation", "reaffectation", "changer d orientation"), "Les procédures de réaffectation et de réorientation dépendent de la session et du motif. Consulte le portail et l’université visée pour les filières ouvertes, les délais, les épreuves éventuelles et les justificatifs."),
    (("fiche de choix", "calendrier", "orientation", "affectation"), "Vérifie les codes et conditions de chaque filière, prépare plusieurs choix classés par préférence et consulte le calendrier de ta session sur le portail. Conserve le reçu après l’enregistrement de tes choix."),
)

DEBOUCHES = {
    "Informatique et numérique": "développement logiciel, analyse de données et administration de systèmes",
    "Économie et gestion": "comptabilité, finance, marketing et gestion de projet",
    "Droit et sciences politiques": "administration, conformité et fonctions juridiques, selon le diplôme ou le concours exigé",
    "Sciences humaines et éducation": "enseignement, intervention sociale, recherche et médiation, selon les études et concours poursuivis",
    "Langues et lettres": "traduction, communication, édition et enseignement selon ta spécialité",
    "Arts et design": "design graphique, production audiovisuelle et métiers de la création",
    "Tourisme et sport": "gestion d’activités touristiques, événementiel et animation sportive, selon la filière",
    "Sciences et technologies": "laboratoire, qualité, maintenance et études techniques selon la spécialité",
    "Architecture et prépas scientifiques": "poursuite d’études en ingénierie ou architecture selon le parcours et les concours",
    "Santé et médecine": "professions médicales, paramédicales ou de laboratoire selon le diplôme et les conditions d’exercice",
    "Agronomie et environnement": "production agricole, qualité agroalimentaire et gestion de l’environnement",
}


def _roadmap(question: str, profil: Profil) -> dict:
    q = mots(question)
    semaines = re.search(r"\b(\d+)\s*semaines?\b", normaliser(question))
    heures = re.search(r"\b(\d+)\s*h(?:eures?)?\b", normaliser(question))
    if (semaines and not 1 <= int(semaines[1]) <= 12) or (heures and not 1 <= int(heures[1]) <= 20):
        return _reponse("roadmap", "Choisis entre 1 et 12 semaines, avec 1 à 20 heures de travail par semaine.")
    if semaines:
        profil.semaines = int(semaines[1])
    if heures:
        profil.heures = int(heures[1])
    objectif = re.search(r"(?:objectif(?: de)?\s*[:=]?\s*|pour devenir\s+)([^.!?\n]{1,140})", question, re.I)
    if objectif:
        profil.objectif = objectif[1].strip()
    programme = programmes().get(profil.code)
    campus = etablissements().get(profil.etablissement, {})
    sujet = domaine_dans(q)
    if campus and not programme and not sujet:
        offres = [p for p in programmes().values() if p["etablissement"] == profil.etablissement]
        if profil.bac:
            offres = [p for p in offres if profil.bac in p["sections"]]
        if len(offres) == 1:
            programme = offres[0]
            profil.code = programme["code"]
        elif offres:
            return _fiche(profil, profil.etablissement, vue="formations")
    if programme:
        domaine = domaine_dans(programme["nom"]) or programme["domaine"]
    else:
        domaine = sujet or profil.domaine
    if not domaine:
        return _reponse(
            "roadmap", "Quelle filière veux-tu préparer ? Sélectionne une formation ou écris par exemple « roadmap pour le droit, 6 semaines, 3 h par semaine ».",
            actions=[action("Voir les formations", "Formations de cette faculté")] if campus else [action("Voir les filières")],
        )
    profil.domaine, profil.etape = domaine, "roadmap"
    texte = preparer_rentree(profil, programme["nom"] if programme else domaine, domaine, campus.get("nom", ""), profil.objectif)
    return _reponse(
        "roadmap", texte,
        actions=[action("Adapter à 2 semaines", "Roadmap sur 2 semaines"), action("Adapter à 6 semaines", "Roadmap sur 6 semaines")],
        liens={"Site du campus": campus["site"]} if campus.get("site") else {},
    )


def _orientation(question: str, profil: Profil) -> dict:
    q = mots(question)
    if q in ("annule", "annuler", "recommencer", "reset", "nouvelle discussion"):
        return {**_reponse("accueil", "La discussion a été réinitialisée.", actions=[action("Calculer mon score"), action("Voir les filières")]), "etat": None}

    if match := re.search(r"(?:#|^)(\d{5})(?!\d)", question):
        code = match[1]
        if programme := programmes().get(code):
            return _fiche(profil, programme["etablissement"], programme)
        return _reponse("faculty", f"Le code {code} ne figure pas dans le catalogue du tour principal 2026.")

    if match := re.fullmatch(r"(voir la filiere|plus d etablissements) (\d{3})", q):
        profil.page = profil.page + 1 if match[1].startswith("plus") else 0
        return _recommandations(profil, match[2])

    if match := re.fullmatch(r"fiche etablissement ([A-Za-z0-9]+)", q):
        return _fiche(profil, match[1])

    if re.fullmatch(r"[1-5]", q) and question.strip().isdigit() and profil.etape in ("resultats", "etablissements") and int(q) <= len(profil.choix):
        choix = profil.choix[int(q) - 1]
        if choix.startswith("campus:"):
            return _fiche(profil, choix.split(":", 1)[1])
        if choix.startswith("filiere:"):
            profil.page = 0
            return _recommandations(profil, choix.split(":", 1)[1])
        if programme := programmes().get(choix):
            return _fiche(profil, programme["etablissement"], programme)

    calcule = bool(re.search(r"\b(?:calcul\w*|mes notes|mon fg|score bac)\b", q))
    formule = contient(q, "formule")
    bac = detecter_bac(question, attente=profil.etape == "bac")
    if bac and bac != profil.bac and ("bac" not in q or not any(k in q for k in ("ouvert", "compatible", "accepte", "admis"))):
        if profil.bac:
            profil.notes, profil.fg_saisi = {}, None
        profil.bac = bac
        profil.code, profil.champ = "", ""
        profil.etape = "notes"
    if formule and (bac or profil.bac or "bac" in q or "fg" in q):
        if profil.bac:
            texte = f"Bac {SERIES[profil.bac][0]} · FG = {formule_fg(profil.bac)}. Le score T ajoute la formule spécifique de la filière."
        else:
            texte = "\n".join(f"• {serie[0]} · FG = {formule_fg(cle)}" for cle, serie in SERIES.items())
        return _reponse("score", texte, actions=[action("Calculer mon score")], liens={"Tableau des formules": f"{GUIDE}#page=18"})

    controle = "session de controle" in q or "session controle" in q or q == "controle"
    if controle and (calcule or q == "session de controle" or q == "controle" or profil.etape in ("bac", "notes")):
        if profil.session != "controle":
            profil.notes, profil.fg_saisi = {}, None
            profil.session, profil.etape = "controle", "notes"
        if not profil.bac:
            return demander_bac(profil)
        if profil.fg is None:
            profil.champ = ""

    if match := FG.search(normaliser(question)):
        valeur = float(match[1].replace(",", "."))
        if not 0 <= valeur <= 200:
            return _reponse("score", "Le FG du bac tunisien est exprimé en points sur 200. Saisis une valeur entre 0 et 200.")
        profil.fg_saisi, profil.champ = valeur, ""
        if not profil.bac:
            return demander_bac(profil)
        return _apres_notes(profil)

    if q == "completer le score t" and profil.code in programmes():
        choix = choix_avec_score(programmes()[profil.code], profil)
        if choix["manquantes"]:
            return demander_notes(profil, choix["manquantes"][0])

    attendu = profil.champ if profil.champ in CHAMPS and profil.etape in ("notes", "fiche") else ""
    notes, erreurs = lire_notes(question, profil, attendu)
    if erreurs:
        return _reponse("score", f"Vérifie {' et '.join(erreurs)}. Les notes doivent être comprises entre 0 et 20.")
    if notes:
        profil.notes.update(notes)
        if profil.bac and all(champ in profil.notes for champ in SERIES[profil.bac][2]):
            profil.fg_saisi = None
        if not profil.bac:
            return demander_bac(profil)
        if profil.fg is None:
            return demander_notes(profil)
        if profil.code in programmes() and profil.etape in ("fiche", "roadmap"):
            choix = choix_avec_score(programmes()[profil.code], profil)
            if attendu and choix["manquantes"]:
                return demander_notes(profil, choix["manquantes"][0])
            profil.champ = ""
            return _fiche(profil, profil.etablissement)
        return _apres_notes(profil)
    if bac or calcule or controle:
        if not profil.bac:
            return demander_bac(profil)
        if profil.fg is None:
            return demander_notes(profil)
        return _apres_notes(profil)

    if any(contient(q, terme) for terme in ("bonjour", "salut", "bonsoir", "slt", "hello", "aide moi")) and len(q.split()) <= 3:
        return _reponse(
            "accueil", "Je peux calculer ton score du bac tunisien, comparer les filières, ouvrir la fiche d’un campus et préparer ta rentrée.",
            actions=[action("Calculer mon score"), action("Voir les filières"), action("Facultés à Tunis")],
        )

    vue = next((cle for cle, motif in (
        ("clubs", r"clubs?|vie etudiante|associations?"),
        ("events", r"events?|evenements?|actualites|activites?|portes ouvertes"),
        ("contact", r"contacts?|adresse|telephone|site officiel"),
        ("carte", r"carte|itineraire|localisation"),
        ("formations", r"formations|programmes"),
    ) if re.search(rf"\b(?:{motif})\b", q)), "")
    route = bool(re.search(r"\b(?:road ?map|feuille de route|summer prep|plan d ete|plan de preparation|preparer ma rentree)\b", q))
    ids = chercher_etablissement(question)
    if len(ids) > 1:
        return _liste_etablissements(profil, ids, "Quel établissement veux-tu ouvrir ?")
    if ids:
        if route:
            if profil.etablissement != ids[0]:
                profil.code, profil.champ = "", ""
            profil.etablissement = ids[0]
        else:
            return _fiche(profil, ids[0], vue=vue)
    if route or (profil.etape == "roadmap" and re.search(r"\b\d+\s*(?:semaines?|h|heures?)\b", q)):
        return _roadmap(question, profil)
    if vue and profil.etablissement:
        return _fiche(profil, profil.etablissement, vue=vue)

    region = region_dans(question)
    domaine = domaine_dans(question)
    if re.search(r"\b(?:metiers?|debouches?|carrieres?|emplois?|stages?)\b", q):
        programme = programmes().get(profil.code)
        if programme:
            domaine = domaine or domaine_dans(programme["nom"]) or programme["domaine"]
        if domaine:
            return _reponse(
                "rag", f"Pistes à explorer en {domaine.lower()} · {DEBOUCHES[domaine]}. "
                "Pour comparer les parcours, regarde le contenu des stages et les études exigées pour le métier qui t’intéresse.",
                actions=[action("Créer ma feuille de route", f"Roadmap en {domaine}")],
            )
    if q in ("autres filieres", "plus de filieres", "suivant"):
        profil.page += 1
        return _recommandations(profil)
    if q in ("toutes les filieres", "sans filtre"):
        profil.region = profil.domaine = profil.filtre = ""
        profil.page = 0
        return _recommandations(profil)

    trouver_fac = bool(re.search(r"\b(?:universites?|facultes?|fac|ecoles?|instituts?|etablissements?)\b", q))
    recommander = bool(re.search(r"\b(?:propose|recommande|suggere|choix|conseille)\b", q) and (trouver_fac or "score" in q or "filiere" in q))
    if recommander and "score" in q and profil.fg is None:
        profil.region = region or profil.region
        profil.domaine = domaine or profil.domaine
        return demander_notes(profil) if profil.bac else demander_bac(profil)
    if trouver_fac and region and not (domaine or recommander or profil.etape == "resultats"):
        ids = [key for key, campus in etablissements().items() if region_dans(campus.get("region", "")) == region]
        return _liste_etablissements(profil, ids, f"Établissements à explorer · {region}")
    if vue in ("clubs", "events", "contact", "carte"):
        return _reponse("faculty", "De quel établissement parles-tu ? Indique par exemple « clubs de l’INSAT » ou « événements ISI ».")

    if any(k in q for k in ("c est quoi", "qu est ce", "que signifie", "quelle difference", "comment", "quand", "date", "documents", "bourse", "foyer", "bonus")):
        for termes, texte in FAQ:
            if any(contient(q, mots(terme)) for terme in termes):
                liens = {"Portail de l’orientation": PORTAIL}
                if "inscription" in termes:
                    liens["Inscription universitaire"] = INSCRIPTION
                return _reponse("rag", texte, liens=liens)

    cherche_formation = recommander or bool(re.search(r"\b(?:filieres?|licences?|recommandations?|formations?)\b", q))
    if domaine or region or cherche_formation:
        profil.page = 0
        if region:
            profil.region = region
        if domaine:
            profil.domaine = domaine
            profil.filtre = ""
        # Une mention précise, comme « licence en psychologie », filtre les formations.
        titre = re.search(r"\blicence (?:en |d )?(.+?)(?: dans | a |$)", q)
        precisions = ("psychologie", "medecine", "informatique de gestion", "genie civil", "genie mecanique", "journalisme", "pharmacie", "architecture")
        if titre and not normaliser(titre[1]).startswith("selon "):
            profil.filtre = titre[1]
        elif not profil.filtre:
            profil.filtre = next((terme for terme in precisions if contient(q, terme)), "")
        return _recommandations(profil)

    if q in ("oui", "ok", "d accord") and profil.etape == "preferences":
        return _recommandations(profil)
    if trouver_fac:
        return _reponse("faculty", "Quel établissement ou quel gouvernorat veux-tu explorer ?", actions=[action("Facultés à Tunis"), action("Facultés à Sfax")])
    if profil.etape == "bac" and (len(q.split()) <= 4 or "bac" in q):
        return demander_bac(profil)
    if profil.etape == "notes" and re.search(r"\d", q) and profil.bac and profil.fg is None:
        return demander_notes(profil)
    if any(contient(q, terme) for terme in ("score", "fg")):
        if profil.fg is not None:
            return _apres_notes(profil)
        return demander_notes(profil) if profil.bac else demander_bac(profil)
    for termes, texte in FAQ:
        if any(contient(q, mots(terme)) for terme in termes):
            return _reponse("rag", texte, liens={"Portail de l’orientation": PORTAIL})
    if hors_sujet(question):
        return _reponse("refuse", REPONSE_HORS_SUJET)
    return _reponse(
        "rag", "Tu peux me préciser ce que tu veux savoir sur l’orientation ? Indique une filière, un établissement ou une démarche.",
        actions=[action("Voir les filières"), action("Calculer mon score"), action("Facultés à Tunis")],
    )


def orchestrer(question: str, historique: list[dict] | None = None, etat: dict | None = None) -> dict:
    profil = profil_actuel(etat)
    if question_suspecte(question):
        return _reponse("refuse", "Je ne peux pas répondre à cette question.") | {"etat": profil.model_dump()}
    q = mots(question)
    nouveau = re.search(r"\b(?:nouveau calcul|recommenc(?:e|er) (?:mon|le) calcul)\b", q)
    demande_calcul = re.search(r"\bcalcul(?:e|er|ez) (?:moi )?(?:mon|le|un) (?:score|fg)\b", q)
    if nouveau or (profil.fg is not None and demande_calcul and not contient(q, "formule")):
        profil = Profil()
    resultat = _orientation(question, profil)
    resultat.setdefault("etat", profil.model_dump())
    return resultat
