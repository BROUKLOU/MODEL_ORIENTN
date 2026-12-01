"""Import the Ministry's 2026 main-round capacity PDF into the chat catalog."""

import argparse
import csv
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/curated/orientation_bac_tunisien_2026.csv"
BAC = {
    "اداب": "lettres",
    "رياضيات": "math",
    "علوم تجريبية": "sciences",
    "اقتصاد وتصرف": "eco",
    "العلوم التقنية": "technique",
    "علوم الاعلامية": "info",
    "رياضة": "sport",
}


def clean(value):
    return " ".join(unicodedata.normalize("NFKC", value).split())


def arabic_key(value):
    value = clean(value).translate(str.maketrans("أإآٱىؤئ", "اااايوي", "ـ"))
    return " ".join(re.findall(r"[\u0621-\u064a]+", value))


def institution_catalog():
    with (ROOT / "data/raw/etablissements.csv").open(encoding="utf-8", newline="") as stream:
        return [(arabic_key(row["label_ar"]), row["etablissement_code"]) for row in csv.DictReader(stream) if row["label_ar"]]


def catalog_id(name, institutions):
    key = arabic_key(name)
    if not key:
        return ""
    matches = sorted(
        ((SequenceMatcher(None, key, label).ratio(), code) for label, code in institutions),
        reverse=True,
    )
    if matches[0][0] >= 0.82 and matches[0][0] - matches[1][0] >= 0.05:
        return matches[0][1]
    return ""


def page_rows(page):
    cells = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                x0, y0, x1, _ = span["bbox"]
                value = clean(span["text"])
                if value:
                    cells.append(((x0 + x1) / 2, round(y0, 1), value))
    cells.sort(key=lambda cell: (cell[1], -cell[0]))
    domain = next((value for x, y, value in cells if 6 < y < 30 and x > 120 and arabic_key(value)), "")
    codes = [(y, value) for x, y, value in cells if 220 <= x < 267 and 72 < y < 820 and re.fullmatch(r"\d{5}", value)]
    rectangles = [drawing["rect"] for drawing in page.get_drawings()]
    programmes = [rect for rect in rectangles if abs(rect.x1 - 639) < 1 and 76 < rect.y0 < 820 and rect.height > 20]
    for (top, code), (bottom, _) in zip(codes, codes[1:] + [(830, "")]):
        row = [(x, y, value) for x, y, value in cells if top <= y < bottom]
        institution = " ".join(value for x, _, value in row if 385 <= x < 514)
        institution, _, university = institution.replace("(", " ").replace(")", " ").partition("جامعة ")
        university = f"جامعة {university.strip()}" if university else ""
        program = next((rect for rect in programmes if rect.y0 - .3 <= top < rect.y1 - .3), None)
        texts = [value for x, y, value in cells if program and x >= 514 and program.y0 <= y < program.y1]
        duration_index = next((i for i, value in enumerate(texts) if re.search(r"سنتان|سنوات|أمد", value)), len(texts))
        title = " ".join(texts[:duration_index]).strip("- ")
        conditions = " ".join(texts[duration_index + 1:])
        branches = " / ".join(value.strip("- ") for x, _, value in row if 265 <= x < 385)
        for x, y, value in row:
            if not 165 <= x < 225 or arabic_key(value) not in BAC:
                continue
            at_y = [(column, item) for column, line_y, item in cells if abs(line_y - y) <= 1.1]
            formula = "".join(item for column, item in at_y if 63 <= column < 165 and re.search(r"[A-Za-z0-9]", item))
            if code == "10377" and formula == "-FG+Max((Ang":
                # This right-to-left cell reverses the punctuation of its two printed lines.
                formula = "FG+Max(Ang-15,0)+Max(M-12,0)"
            score = next((item for column, item in at_y if column < 38 and re.fullmatch(r"\d+(?:[.,]\d+)?", item)), "")
            seats = next((item for column, item in at_y if 38 <= column < 63 and item.isdecimal()), "")
            if seats and int(seats) > 0:
                yield {
                    "code": code, "bac": BAC[arabic_key(value)], "formule": formula,
                    "repere_2025": score.replace(",", "."), "places_2026": seats,
                    "page_pdf": page.number + 1, "nom_ar": institution.strip(),
                    "universite_ar": university.replace("(", "").strip(), "filiere_ar": title,
                    "specialite_ar": branches, "domaine_ar": domain,
                    "conditions_ar": conditions, "condition_bac": "+" in value,
                }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    institutions = institution_catalog()
    rows = {}
    with pymupdf.open(args.pdf) as document:
        if len(document) != 127 or "2026" not in document[0].get_text():
            parser.error("Expected the 127-page July 24 2026 main-round capacity guide")
        for page in list(document)[1:]:
            for row in page_rows(page):
                key = (row["code"], row["bac"])
                if key in rows:
                    raise ValueError(f"Duplicate choice {key} on page {row['page_pdf']}")
                rows[key] = row

    if len(rows) < 3000:
        raise ValueError(f"Incomplete extraction: {len(rows)} choices")
    institution_ids = {name: catalog_id(name, institutions) for name in {row["nom_ar"] for row in rows.values()}}
    by_code = {}
    for row in rows.values():
        code = row["code"]
        if code not in by_code or len(row["nom_ar"]) > len(by_code[code]["nom_ar"]):
            by_code[code] = row.copy()
    for row in rows.values():
        program = by_code[row["code"]]
        for key in ("nom_ar", "universite_ar", "filiere_ar", "specialite_ar", "conditions_ar"):
            row[key] = row[key] or program[key]
        row["etablissement_id"] = institution_ids[row["nom_ar"]]
    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(next(iter(rows.values()))), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows.values())
    print(f"{len(rows)} rows, {len({code for code, _ in rows})} codes")
    print(Counter(row["bac"] for row in rows.values()))


if __name__ == "__main__":
    main()
