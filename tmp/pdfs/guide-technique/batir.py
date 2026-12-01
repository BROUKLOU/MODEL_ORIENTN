from pathlib import Path
from xml.sax.saxutils import escape

import pymupdf
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Frame, Paragraph, Spacer, Table, TableStyle

DOSSIER = Path(__file__).resolve().parent
SOURCE = Path("C:/Users/ASUS/Downloads/ORIENTn_Guide_de_soutenance (1).pdf")
ANNEXES = DOSSIER / "pages_techniques.pdf"
RESULTAT = DOSSIER / "ORIENTn_Guide_de_soutenance.pdf"
FONTS = Path("C:/Windows/Fonts")
for name, file in (("UI", "segoeui.ttf"), ("UIB", "segoeuib.ttf"), ("MONO", "consola.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily("UI", normal="UI", bold="UIB", italic="UI", boldItalic="UIB")
DARK, INK, MID = (HexColor(c) for c in ("#10372D", "#172D26", "#46625A"))
GREEN, PALE, EDGE, LIGHT, SAND = (HexColor(c) for c in ("#11654F", "#F6F9F7", "#D3E2D9", "#E7F3ED", "#F9F2E5"))
LEFT = RIGHT = 49

def p(text, size=10.5, lead=15.2, font="UI", color=INK, after=7, before=0):
    style = ParagraphStyle("tech", fontName=font, fontSize=size, leading=lead,
                           textColor=color, spaceAfter=after, spaceBefore=before)
    return Paragraph(text, style)

def h(text):
    return p(text, 13.8, 18, "UIB", DARK, after=5, before=10)

def m(text):
    return f'<font name="MONO">{escape(text)}</font>'

def bodycell(text):
    return p(text, 9.85, 13.7, after=0)

def table(width, headers, rows, first=153):
    data = [[p(item, 9.5, 12.5, "UIB", white, after=0) for item in headers]]
    data.extend([[bodycell(item) for item in row] for row in rows])
    t = Table(data, colWidths=[first, width - first], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, PALE]),
        ("LINEBELOW", (0, 1), (-1, -1), .45, EDGE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    t.spaceAfter = 8
    return t

def cadre(width, title, body, *, warm=False):
    t = Table([[[p(title, 10.7, 14.5, "UIB", DARK, after=4),
                 p(body, 10.1, 14.7, after=0)]]], colWidths=[width], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), SAND if warm else LIGHT),
        ("LINEBEFORE", (0, 0), (0, 0), 2.2, GREEN),
        ("TOPPADDING", (0, 0), (0, 0), 9), ("BOTTOMPADDING", (0, 0), (0, 0), 9),
        ("LEFTPADDING", (0, 0), (0, 0), 13), ("RIGHTPADDING", (0, 0), (0, 0), 13),
    ]))
    t.spaceAfter = 8
    return t

def json_block(width, lines):
    def line(item):
        spaces = len(item) - len(item.lstrip())
        return "&#160;" * spaces + escape(item[spaces:])
    text = p("<br/>".join(map(line, lines)), 8.9, 12.1, "MONO", DARK, after=0)
    t = Table([[text]], colWidths=[width], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), PALE), ("BOX", (0, 0), (0, 0), .5, EDGE),
        ("TOPPADDING", (0, 0), (0, 0), 7), ("BOTTOMPADDING", (0, 0), (0, 0), 7),
        ("LEFTPADDING", (0, 0), (0, 0), 10), ("RIGHTPADDING", (0, 0), (0, 0), 10),
    ]))
    t.spaceAfter = 6
    return t

def flow(width, blocs):
    size = len(blocs)
    widths = [((width - 22 * (size - 1)) / size) if i % 2 == 0 else 22 for i in range(size * 2 - 1)]
    row = []
    for i, (titre, legende) in enumerate(blocs):
        if i:
            row.append(p("→", 13, 15, "UIB", GREEN, after=0))
        row.append([p(titre, 10.3, 13.6, "UIB", DARK, after=3), p(legende, 8.85, 12, after=0)])
    t = Table([row], colWidths=widths, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for i in range(0, len(row), 2):
        cmds.extend([("BACKGROUND", (i, 0), (i, 0), LIGHT), ("BOX", (i, 0), (i, 0), .45, EDGE)])
    t.setStyle(TableStyle(cmds))
    t.spaceAfter = 8
    return t

def page(c, number, label, title, intro, body, w, height):
    c.setFillColor(DARK)
    c.setFont("UIB", 10)
    c.drawString(LEFT, height - 34, "ORIENTn")
    c.setFillColor(MID)
    c.setFont("UI", 8.7)
    c.drawRightString(w - RIGHT, height - 34, "GUIDE DE SOUTENANCE")
    c.setStrokeColor(EDGE)
    c.line(LEFT, height - 47, w - RIGHT, height - 47)
    c.line(LEFT, 52, w - RIGHT, 52)
    c.setFont("UI", 8.4)
    c.drawString(LEFT, 35, "ORIENTn   /   Préparation à la soutenance")
    c.drawRightString(w - RIGHT, 35, f"{number:02d} / 18")
    elements = [
        p(label, 9, 13, "UIB", GREEN, after=7),
        p(title, 29, 34, "UIB", DARK, after=9),
        p(intro, 11.8, 16.7, "UI", MID, after=13),
        *body,
    ]
    fr = Frame(LEFT, 58, w - LEFT - RIGHT, height - 72 - 58, leftPadding=0,
               topPadding=0, rightPadding=0, bottomPadding=0)
    fr.addFromList(elements, c)
    if elements:
        raise ValueError(f"Page {number} trop chargée ({len(elements)} blocs hors cadre).")
    c.showPage()

def modele(width):
    return [
        cadre(width, "Le fonctionnement du chat présenté",
              f"Le parcours {m('/chat')} répond avec des règles Python. Le calcul, le classement, les fiches et le plan de rentrée ne déclenchent aucun appel à un LLM."),
        h("Les modèles prévus dans le dépôt"),
        table(width, ["Configuration", "Ce qu’elle fait"], [
            ("Qwen2.5 7B Instruct",
             f"Modèle local par défaut dans {m('packages/pluto/llm.py')}. Le code utilise l’identifiant {m('qwen2.5:7b-instruct')} et appelle Ollama sur {m('http://localhost:11434/v1')}. {m('OLLAMA_MODEL')} et {m('OLLAMA_BASE')} permettent de changer les réglages."),
            ("Gemini 2.5 Flash",
             f"Modèle cloud optionnel dans {m('llm_cloud.py')}. {m('CLOUD_API_KEY')} rend cette voie disponible. {m('CLOUD_MODEL')} choisit le modèle. La valeur par défaut est {m('gemini-2.5-flash')}. Un échec cloud entraîne un repli sur le modèle local."),
            ("Mistral dans .env",
             f"{m('LLM_MODEL=mistral')} figure dans le fichier de configuration. Le module {m('llm.py')} lit {m('OLLAMA_MODEL')} ou délègue au module cloud. Cette valeur Mistral ne détermine donc pas le modèle de ce code."),
        ], first=151),
        h("À quoi servirait le LLM ?"),
        p(f"Un <b>LLM</b> est un grand modèle de langage. Dans ce dépôt, {m('formuler')} lui donne une question et des faits à reformuler. {m('generer')} lui donne aussi des passages récupérés dans ChromaDB. Ces fonctions existent en dehors du parcours principal."),
        p("Le modèle d’embeddings décrit à la page 16 transforme du texte en vecteurs pour la recherche. Le LLM, lui, produit le texte de la réponse."),
        cadre(width, "Réponse à donner au jury",
              "« Le chat que je démontre utilise des règles métier. Le projet contient aussi une intégration LLM séparée, prévue avec Qwen en local ou Gemini en option. Les scores sont calculés en Python. »"),
    ]

def interaction(width):
    return [
        flow(width, [("1. Navigateur", "React reçoit le message ou le clic."),
                     ("2. API FastAPI", "POST /pluto/ask valide le JSON."),
                     ("3. Orchestrateur", "Python sélectionne la règle puis répond.")]),
        h("Ce que le navigateur envoie"),
        p(f"{m('askPluto')} transmet la {m('question')}, jusqu’aux 12 derniers messages dans {m('historique')} et le profil courant dans {m('etat')}. "
          "L’exemple suivant montre les champs utiles au clic sur l’ISCAE."),
        json_block(width, ['{', '  "question": "Choisir #15318",', '  "historique": [],',
                          '  "etat": {"bac": "eco", "etape": "resultats", "region": "La Mannouba"}', '}']),
        h("Ce que l’API décide"),
        p(f"{m('QuestionIn')} vérifie la saisie, puis {m('orchestrer')} reconstitue le profil avec {m('profil_actuel')}. Le contexte du parcours vient de {m('etat')}. Dans la version étudiée, l’historique reçu ne sert pas à choisir la réponse."),
        p("Le code 15318 mène à une fiche de la licence en sciences de gestion à l’ISCAE. Le profil retient le code et l’établissement 506. Une prochaine demande comme « Roadmap sur 4 semaines » reprend ce choix."),
        h("Ce que le navigateur reçoit"),
        json_block(width, ['{', '  "cas": "faculty", "reponse": "Institut Supérieur de ...",',
                          '  "actions": [{"label": "Créer ma feuille de route",',
                          '               "message": "Roadmap pour ce choix"}],',
                          '  "etat": {"bac": "eco", "etape": "fiche", "code": "15318",',
                          '           "etablissement": "506"}', '}']),
        p(f"Les exemples JSON sont abrégés. React affiche {m('reponse')}, les boutons et les sources disponibles, puis mémorise le nouvel état dans {m('localStorage')}. La page 13 détaille la création des boutons."),
    ]

def rag(width):
    return [
        h("1. Avant les questions · préparer l’index"),
        flow(width, [("Lire", "Le script prend un guide converti en TXT."),
                     ("Découper", "800 caractères par passage et 100 de recouvrement par défaut."),
                     ("Indexer", "Vecteurs et métadonnées sont stockés dans ChromaDB.")]),
        p(f"Le script {m('ops/scripts/ingest_guide.py')} appelle {m('rag/ingest.py')}. "
          f"Chaque passage conserve notamment son fichier, sa source, son année et son numéro. "
          f"Le modèle vectoriel prévu est {m('paraphrase-multilingual-MiniLM-L12-v2')}."),
        h("2. Pour une question · retrouver puis rédiger"),
        flow(width, [("Rechercher", "La question devient un vecteur avec le même modèle."),
                     ("Récupérer", "ChromaDB fournit les passages proches selon la distance cosinus."),
                     ("Générer", "Le prompt joint la question et les passages au LLM.")]),
        p(f"Dans {m('llm.py')}, {m('generer')} interroge {m('docs_2026')} et demande trois passages par défaut. "
          f"{m('prompts/rag.py')} construit le contexte. {m('rag/retriever.py')} propose aussi un classement avec recouvrement lexical, séparé de cette fonction."),
        cadre(width, "Le contenu de l’index compte autant que le modèle",
              f"L’index local {m('docs_2026')} contient des passages du guide pour bacheliers français et du guide des capacités tunisien. "
              "Pour connecter le RAG au chat, il faudrait isoler le corpus tunisien et contrôler les références, notamment les pages PDF.", warm=True),
        p(f"Dans le chat actuel, {m('cas=\"rag\"')} peut signaler une réponse issue de la FAQ. La FAQ répond avec des textes préparés. Elle n’interroge pas la base vectorielle."),
        p("Le RAG enrichit une réponse avec des extraits. La pertinence de ces passages et la fidélité de la réponse restent à vérifier."),
    ]

def dossiers(width):
    return [
        table(width, ["Dossier ou sous-dossier", "Ce qu’il contient"], [
            (m("apps/web/"),
             f"Interface Next.js et React. {m('app/chat/')} contient {m('page.tsx')} et les styles. "
             f"{m('lib/api.ts')} gère les requêtes. {m('components/')} contient notamment la carte, et {m('public/')} les ressources statiques."),
            (m("apps/api/"),
             f"Entrée FastAPI, CORS et routes. {m('routes/pluto.py')} sert le chat. "
             f"{m('faculties.py')} fournit la carte, tandis que {m('score.py')} et {m('recommend.py')} exposent les routes séparées."),
            (m("packages/pluto/"),
             f"{m('orchestrator.py')} comprend le choix à effectuer. {m('score_flow.py')} gère le profil, les notes et les étapes. "
             f"{m('schemas.py')} décrit les réponses. {m('scoring/fg_officiel.py')} porte les coefficients FG."),
            (m("packages/pluto/tools/"),
             f"{m('orientation_catalog.py')} relie les données de filière et de campus, calcule T et classe les choix. "
             f"{m('roadmap.py')} construit le plan de rentrée."),
            (m("packages/pluto/rag/"),
             f"L’ingestion, la recherche vectorielle et la vérification. Les modèles de génération sont dans {m('llm.py')} et {m('llm_cloud.py')}. "
             f"Les instructions de génération sont dans {m('prompts/')} et les contrôles dans {m('guardrails/')}."),
            (m("packages/scoring/") + "<br/>" + m("packages/recommendation/"),
             "Moteurs utilisés par les routes historiques de score et de recommandation, distinctes du parcours conversationnel."),
            (m("data/"),
             f"{m('raw/')} contient les sources brutes. {m('curated/')} regroupe le CSV tunisien et les extractions de guides. "
             f"{m('catalog/')} apporte les sources et la vie étudiante. {m('chroma/')} contient l’index local."),
            (m("ops/scripts/") + "<br/>" + m("tests/") + " et " + m("docs/"),
             f"Imports et préparation des données dans {m('ops/scripts/')}. Les tests du chat sont dans {m('tests/test_orientation_chat.py')}. "
             f"{m('tests/security/')} contient des cas de sécurité. {m('docs/')} regroupe les notes et les sources."),
        ], first=155),
        cadre(width, "Le chemin à montrer dans l’éditeur",
              f"Pars de {m('app/chat/page.tsx')}, ouvre la route {m('apps/api/routes/pluto.py')}, "
              f"puis suis {m('orchestrer')} dans {m('packages/pluto/orchestrator.py')} jusqu’au fichier qui applique la règle."),
    ]

def jury(width):
    return [
        table(width, ["Question", "Réponse courte"], [
            ("Quel est le cœur du projet ?",
             "L’orchestrateur maintient le parcours de l’élève. Il reconnaît le type de demande puis appelle les fonctions Python de calcul, de catalogue ou de plan de rentrée."),
            ("Comment sont calculés FG et T ?",
             "Le FG est la somme pondérée des notes pour la section du bac. Le score T utilise l’expression du choix de formation, avec les notes spécifiques quand elles sont disponibles. Le code 10520 est détaillé page 4."),
            ("Comment lire le classement ?",
             "On filtre d’abord selon les choix compatibles. On compare ensuite le score T au repère 2025 du même code et de la même section. L’écart sert à se situer avant la bonification géographique."),
            ("D’où vient la mémoire du chat ?",
             f"Du profil JSON {m('etat')} renvoyé d’un tour à l’autre, puis stocké dans le navigateur. Ce profil conserve les notes, l’étape et le dernier campus choisi."),
            ("Quelles sont les limites ?",
             "Les formulations reconnues et la couverture des informations de campus varient. Les repères sont historiques. Le RAG optionnel demande un corpus propre et une évaluation documentaire."),
            ("Qu’est-ce qui a été vérifié ?",
             "Les huit tests métier ont repassé. Un tour de bout en bout a confirmé le calcul, la sélection d’une filière, l’ouverture de la fiche et le plan. Ces tests couvrent le parcours à règles."),
        ], first=155),
        cadre(width, "Le parcours à montrer au jury en moins d’une minute",
              "Prends les notes fictives de la page 9. Fais apparaître le FG, filtre les filières, ouvre une fiche et génère la feuille de route. "
              "Explique ensuite le rôle de chaque fichier avec le trajet d’un message page 15."),
        cadre(width, "Deux phrases à retenir",
              "« Les scores sont calculés par le code avec les données d’orientation. Les composants LLM et RAG sont prévus pour enrichir des réponses documentaires. »", warm=True),
    ]

CHAPITRES = [
    (14, "13   MODÈLES DE LANGAGE", "Quel LLM ORIENTn utilise-t-il ?",
     "Distingue le parcours de démonstration des fonctions de génération disponibles dans le dépôt.", modele),
    (15, "14   INTERACTION", "Le trajet complet d’un message",
     "Le clic et la saisie utilisent le même endpoint. Le profil envoyé avec la question permet de poursuivre le parcours.", interaction),
    (16, "15   RECHERCHE DOCUMENTAIRE", "Comment fonctionne le RAG ?",
     "RAG signifie Retrieval-Augmented Generation. Le système récupère des passages utiles et les transmet au modèle pour rédiger la réponse.", rag),
    (17, "16   ARBORESCENCE", "Où se trouve chaque partie ?",
     "Voici la carte du dépôt à utiliser si le jury demande de montrer les fichiers responsables d’une fonctionnalité.", dossiers),
    (18, "17   RÉVISION", "L’indispensable pour le jury",
     "Pour chaque point, retiens le principe et un exemple à montrer dans le chat ou dans le code.", jury),
]

def update_footer(doc, page, number):
    old = f"({number:02d} / 13)".encode("ascii")
    new = f"({number:02d} / 18)".encode("ascii")
    targets = []
    refs = dict.fromkeys([*page.get_contents(), *(entry[0] for entry in page.get_xobjects())])
    for ref in refs:
        stream = doc.xref_stream(ref)
        if stream and old in stream:
            targets.append((ref, stream))
    if len(targets) != 1 or targets[0][1].count(old) != 1:
        raise ValueError(f"Pied de page introuvable à la page {number}.")
    ref, stream = targets[0]
    doc.update_stream(ref, stream.replace(old, new))

def ecrire(page, x, y, texte, size, color):
    page.insert_font(fontname="ComplementB", fontfile=str(FONTS / "segoeuib.ttf"))
    page.insert_text((x, y), texte, fontname="ComplementB", fontsize=size,
                     color=color.rgb(), overlay=True)

def pointer(page, rect, number):
    page.insert_link({"kind": pymupdf.LINK_GOTO, "from": rect,
                      "page": number - 1, "to": pymupdf.Point(0, 0)})

with pymupdf.open(SOURCE) as doc:
    if len(doc) != 13:
        raise ValueError("Le document de départ doit avoir 13 pages.")
    w, height = doc[0].rect.width, doc[0].rect.height
    width = w - LEFT - RIGHT
    c = Canvas(str(ANNEXES), pagesize=(w, height), pageCompression=1)
    for number, label, title, intro, body in CHAPITRES:
        page(c, number, label, title, intro, body(width), w, height)
    c.save()
    toc = doc.get_toc()
    with pymupdf.open(ANNEXES) as supplement:
        doc.insert_pdf(supplement)
    for i in range(13):
        update_footer(doc, doc[i], i + 1)

    cover = doc[0]
    cover.draw_rect(pymupdf.Rect(LEFT, 724, w - RIGHT, 759), color=EDGE.rgb(),
                    fill=LIGHT.rgb(), width=.45)
    ecrire(cover, LEFT + 10, 745, "Approfondissement technique · LLM, interaction, RAG, dossiers et jury",
           10.05, DARK)
    ecrire(cover, w - RIGHT - 41, 745, "14-18", 9.8, GREEN)
    pointer(cover, pymupdf.Rect(LEFT, 724, w - RIGHT, 759), 14)

    recap = doc[11]
    ecrire(recap, LEFT, 716, "Révision technique détaillée et réponses de jury (p. 18).", 9.8, GREEN)
    pointer(recap, pymupdf.Rect(LEFT, 702, 345, 723), 18)
    doc.set_toc(toc + [[1, title, number] for number, _, title, _, _ in CHAPITRES])
    doc.save(RESULTAT, garbage=4, deflate=True)
