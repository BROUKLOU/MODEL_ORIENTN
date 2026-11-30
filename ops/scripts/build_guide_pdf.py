import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

SOURCE = Path("docs/GUIDE_PAS_A_PAS.md")
OUTPUT = Path(r"C:\Users\ASUS\Desktop\Pluto_Guide_Pas_A_Pas.pdf")

styles = getSampleStyleSheet()
BLEU = colors.HexColor("#123A5A")
BLEU_CLAIR = colors.HexColor("#E8F0F7")
GRIS = colors.HexColor("#64748B")

s_titre = ParagraphStyle(
    "TitreGuide", parent=styles["Title"], fontSize=21, leading=25,
    textColor=BLEU, spaceAfter=10,
)
s_h1 = ParagraphStyle(
    "H1Guide", parent=styles["Heading1"], fontSize=15, leading=19,
    textColor=BLEU, spaceBefore=14, spaceAfter=7,
)
s_h2 = ParagraphStyle(
    "H2Guide", parent=styles["Heading2"], fontSize=12, leading=15,
    textColor=colors.HexColor("#1F5E8C"), spaceBefore=11, spaceAfter=5,
)
s_body = ParagraphStyle(
    "BodyGuide", parent=styles["BodyText"], fontSize=9.3, leading=13,
    alignment=TA_JUSTIFY, spaceAfter=5,
)
s_bullet = ParagraphStyle(
    "BulletGuide", parent=s_body, leftIndent=13, bulletIndent=3, spaceAfter=3,
)
s_code = ParagraphStyle(
    "CodeGuide", fontName="Courier", fontSize=7.2, leading=9,
    backColor=colors.HexColor("#F3F5F8"), borderPadding=5,
    leftIndent=3, spaceBefore=2, spaceAfter=7,
)
s_cell = ParagraphStyle(
    "CellGuide", fontName="Helvetica", fontSize=7.3, leading=9,
    wordWrap="CJK",
)
s_cell_head = ParagraphStyle(
    "CellHeadGuide", parent=s_cell, fontName="Helvetica-Bold",
    textColor=colors.white,
)
s_quote = ParagraphStyle(
    "QuoteGuide", parent=s_body, leftIndent=12, textColor=GRIS,
    fontName="Helvetica-Oblique",
)


def inline(texte: str) -> str:
    texte = html.escape(texte, quote=False)
    texte = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texte)
    texte = re.sub(r"`([^`]+)`", r'<font face="Courier" size="8">\1</font>', texte)
    return texte


def largeurs(nb_colonnes: int, disponible: float) -> list[float]:
    if nb_colonnes == 3:
        parts = [0.18, 0.45, 0.37]
    elif nb_colonnes == 4:
        parts = [0.20, 0.30, 0.25, 0.25]
    elif nb_colonnes == 2:
        parts = [0.30, 0.70]
    else:
        parts = [1 / nb_colonnes] * nb_colonnes
    return [disponible * p for p in parts]


def construire():
    lignes = SOURCE.read_text(encoding="utf-8").splitlines()
    story = []
    i = 0
    disponible = A4[0] - 90

    while i < len(lignes):
        ligne = lignes[i].rstrip()

        if not ligne.strip():
            i += 1
            continue

        if ligne.strip() == "---":
            story.append(
                HRFlowable(
                    width="100%", thickness=0.6, color=colors.HexColor("#CBD5E1"),
                    spaceBefore=5, spaceAfter=5,
                )
            )
            i += 1
            continue

        if ligne.startswith("```"):
            i += 1
            bloc = []
            while i < len(lignes) and not lignes[i].startswith("```"):
                bloc.append(lignes[i])
                i += 1
            i += 1
            story.append(Preformatted("\n".join(bloc), s_code))
            continue

        if ligne.startswith("|"):
            tableau = []
            while i < len(lignes) and lignes[i].startswith("|"):
                tableau.append(lignes[i])
                i += 1
            rangees = []
            for row in tableau:
                cellules = [c.strip() for c in row.strip().strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cellules):
                    continue
                rangees.append(cellules)
            if not rangees:
                continue
            nb = max(len(r) for r in rangees)
            rangees = [r + [""] * (nb - len(r)) for r in rangees]
            premier = True
            donnees = []
            for r in rangees:
                style = s_cell_head if premier else s_cell
                donnees.append([Paragraph(inline(c), style) for c in r])
                premier = False
            t = Table(donnees, colWidths=largeurs(nb, disponible), repeatRows=1)
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), BLEU),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BLEU_CLAIR]),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C6D4")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 4),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                        ("TOPPADDING", (0, 0), (-1, -1), 3),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ]
                )
            )
            story.append(t)
            story.append(Spacer(1, 7))
            continue

        if ligne.startswith("# "):
            story.append(Paragraph(inline(ligne[2:]), s_titre))
            i += 1
            continue
        if ligne.startswith("## "):
            story.append(Paragraph(inline(ligne[3:]), s_h1))
            i += 1
            continue
        if ligne.startswith("### "):
            story.append(Paragraph(inline(ligne[4:]), s_h2))
            i += 1
            continue

        if ligne.startswith("> "):
            story.append(Paragraph(inline(ligne[2:]), s_quote))
            i += 1
            continue

        bullet = re.match(r"^-\s+(.*)$", ligne)
        numero = re.match(r"^(\d+)\.\s+(.*)$", ligne)
        if bullet or numero:
            texte = bullet.group(1) if bullet else numero.group(2)
            marqueur = "•" if bullet else numero.group(1) + "."
            story.append(Paragraph(inline(texte), s_bullet, bulletText=marqueur))
            i += 1
            continue

        paragraphe = [ligne.strip()]
        i += 1
        while i < len(lignes):
            nxt = lignes[i].rstrip()
            if (
                not nxt.strip()
                or nxt.startswith(("#", "|", "```", "- ", "> "))
                or re.match(r"^\d+\.\s", nxt)
                or nxt.strip() == "---"
            ):
                break
            paragraphe.append(nxt.strip())
            i += 1
        story.append(Paragraph(inline(" ".join(paragraphe)), s_body))

    def pied(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(GRIS)
        canvas.drawString(45, 14, "Pluto — Guide pas-à-pas — édition 2026")
        canvas.drawRightString(A4[0] - 45, 14, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=45,
        rightMargin=45,
        topMargin=40,
        bottomMargin=35,
        title="Pluto — Guide pas-à-pas",
        author="Pluto Orientation",
    )
    doc.build(story, onFirstPage=pied, onLaterPages=pied)
    print(f"PDF écrit : {OUTPUT}")


if __name__ == "__main__":
    construire()
