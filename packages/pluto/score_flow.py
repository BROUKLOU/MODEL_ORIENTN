"""Profil et collecte des notes du bac tunisien dans le chat."""

import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, Field, ValidationError
from typing_extensions import Annotated

from packages.pluto.scoring.fg_officiel import GUIDE, SERIES, calculer_fg, formule_fg

Note = Annotated[float, Field(ge=0, le=20, allow_inf_nan=False)]
CHAMPS = {
    "MG": ("moyenne générale", "moyenne generale|moyenne|mg|المعدل"),
    "M": ("mathématiques", "mathematiques|maths|math|m|رياضيات"),
    "SP": ("sciences physiques", "sciences physiques|physique chimie|physique|sp|فيزياء"),
    "SVT": ("sciences de la vie et de la Terre", "sciences de la vie et de la terre|svt"),
    "F": ("français", "francais|fr|f|فرنسية"),
    "ANG": ("anglais", "anglais|ang|انقليزية|انجليزية"),
    "AR": ("arabe", "arabe|ar|عربية"),
    "PH": ("philosophie", "philosophie|philo|ph"),
    "HG": ("histoire-géographie", "histoire geographie|hg|histoire"),
    "ECO": ("économie", "economie|eco|ec"),
    "GEST": ("gestion", "gestion|gest|ge"),
    "TE": ("technologie", "technologie|techno|te"),
    "ALGO": ("algorithmique et programmation", "algorithmique et programmation|algorithmique|algo"),
    "STI": ("systèmes et technologies de l’informatique", "sti"),
    "INFO": ("informatique", "informatique|info|inf"),
    "SB": ("sciences biologiques", "sciences biologiques|sb|biologie"),
    "SPT": ("spécialité sportive", "specialite sportive|sp sport|spt"),
    "EP": ("éducation physique", "education physique|eps|ep"),
    "ALL": ("allemand", "allemand|all"),
    "ESP": ("espagnol", "espagnol|esp"),
    "IT": ("italien", "italien|it"),
}


class Profil(BaseModel):
    type: Literal["orientation"] = "orientation"
    bac: str = ""
    notes: dict[str, Note] = Field(default_factory=dict, max_length=len(CHAMPS))
    session: Literal["principale", "controle"] = "principale"
    fg_saisi: float | None = Field(default=None, ge=0, le=200, allow_inf_nan=False)
    etape: Literal["libre", "bac", "notes", "preferences", "resultats", "etablissements", "fiche", "roadmap"] = "libre"
    champ: str = ""
    code: str = ""
    etablissement: str = ""
    domaine: str = ""
    region: str = ""
    filtre: str = ""
    page: int = Field(default=0, ge=0, le=120)
    choix: list[str] = Field(default_factory=list, max_length=8)
    semaines: int = Field(default=4, ge=1, le=12)
    heures: int = Field(default=4, ge=1, le=20)
    objectif: str = Field(default="", max_length=140)

    @property
    def fg(self) -> float | None:
        if self.fg_saisi is not None:
            return self.fg_saisi
        if self.bac and all(champ in self.notes for champ in SERIES[self.bac][2]):
            return calculer_fg(self.bac, self.notes)
        return None


def normaliser(texte: str) -> str:
    texte = texte.lower().translate(str.maketrans("’أإآٱىـ", "'ااااي "))
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))


def profil_actuel(etat: dict | None) -> Profil:
    if not etat:
        return Profil()
    if etat.get("type") == "score":
        # Les anciennes valeurs FG étaient calculées avec d'autres coefficients.
        bac = etat.get("bac")
        ancien = etat.get("notes")
        if isinstance(bac, str) and bac in SERIES and isinstance(ancien, dict):
            notes = {
                champ: ancien[champ]
                for champ in SERIES[bac][2]
                if champ in ancien
            }
            if "Ang" in ancien:
                notes["ANG"] = ancien["Ang"]
            return profil_actuel({"type": "orientation", "bac": bac, "notes": notes, "etape": "notes"})
        return Profil(etape="bac")

    try:
        profil = Profil.model_validate(etat)
    except ValidationError:
        return Profil()
    if profil.bac and profil.bac not in SERIES:
        return Profil(etape="bac")
    return profil


def detecter_bac(question: str, attente: bool = False) -> str:
    q = re.sub(r"[^\w\s]", " ", normaliser(question)).strip()
    q = re.sub(r"\s+", " ", q)
    alias = [(variante, bac) for bac, (_, variantes, _) in SERIES.items() for variante in variantes.split("|")]
    for variante, bac in sorted(alias, key=lambda item: -len(item[0])):
        variante = re.escape(variante)
        if re.search(rf"\b(?:bac|baccalaureat|باك|بكالوريا) (?:tunisien )?{variante}\b", q):
            return bac
        if attente and re.fullmatch(rf"(?:je suis en |je fais |branche |section )?{variante}", q):
            return bac
    return ""


NOMBRE = r"[+-]?\d+(?:[.,]\d+)?"
VALEUR = rf"{NOMBRE}(?:\s*/\s*{NOMBRE})?"
NOTE_SEULE = re.compile(rf"(?:j'ai (?:eu )?|ma note est |j ai eu )?({VALEUR})\s*[.!]?$")
ALIASES = {
    variante: champ
    for champ, (_, variantes) in CHAMPS.items()
    for variante in variantes.split("|")
}
PREFIXES = "|".join(
    re.escape(alias).replace(r"\ ", r"[\s-]+")
    for alias in sorted(ALIASES, key=len, reverse=True)
)
NOTE_LIBELLEE = re.compile(
    rf"(?<![\w#])(?P<champ>{PREFIXES})(?!\w)"
    rf"\s*(?:est|j'ai|de)?\s*[:=]?\s*(?P<note>{VALEUR})(?![\w.,](?=\d)|\w)"
)
FG = re.compile(rf"\bfg\s*(?:=|:|est de|est|vaut)?\s*({NOMBRE})(?!\w)")


def _convertir(valeur: str, session: str) -> float | None:
    valeurs = [float(part.strip().replace(",", ".")) for part in valeur.split("/")]
    if any(not 0 <= part <= 20 for part in valeurs):
        return None
    if len(valeurs) == 1:
        return valeurs[0]
    principal, controle = valeurs
    if session == "controle":
        return (2 * principal + controle) / 3
    return principal if controle == 20 else None


def lire_notes(question: str, profil: Profil, champ: str = "") -> tuple[dict[str, float], list[str]]:
    q = normaliser(question).strip()
    notes, erreurs = {}, []
    for match in NOTE_LIBELLEE.finditer(q):
        code = ALIASES[re.sub(r"[\s-]+", " ", match["champ"])]
        note = _convertir(match["note"], profil.session)
        if note is None:
            erreurs.append(CHAMPS[code][0])
        else:
            notes[code] = note
    seul = NOTE_SEULE.fullmatch(q)
    if champ and not notes and not erreurs and seul:
        note = _convertir(seul[1], profil.session)
        if note is None:
            erreurs.append(CHAMPS[champ][0])
        else:
            notes[champ] = note
    return notes, erreurs


def choix_bacs() -> list[dict]:
    return [{"label": libelle, "message": f"Bac {libelle}"} for libelle, _, _ in SERIES.values()]


def demander_bac(profil: Profil) -> dict:
    profil.etape = "bac"
    return {
        "cas": "score",
        "reponse": "Quelle est ta section du bac tunisien ? Tu peux aussi joindre tes notes au même message.",
        "actions": choix_bacs(),
    }


def demander_notes(profil: Profil, champ: str = "") -> dict:
    libelle, _, coefficients = SERIES[profil.bac]
    note_specifique = bool(champ)
    if not note_specifique:
        champ = next(code for code in coefficients if code not in profil.notes)
        profil.etape = "notes"
    profil.champ = champ
    exemple = "Indique principale / contrôle (ex. 12 / 15), ou la note retenue si tu la connais."
    if profil.session == "principale":
        exemple = "Tu peux saisir une note sur 20 ou plusieurs à la fois, par exemple « MG 14, maths 16 »."
    return {
        "cas": "score",
        "reponse": f"Bac {libelle} · FG = {formule_fg(profil.bac)}.\n\nQuelle est ta note en {CHAMPS[champ][0]} ({champ}) ? {exemple}",
        "sources": [f"{GUIDE}#page=18"],
        "actions": [{"label": "Session de contrôle", "message": "Session de contrôle"}]
        if profil.session == "principale" and not profil.notes and not note_specifique else [],
    }
