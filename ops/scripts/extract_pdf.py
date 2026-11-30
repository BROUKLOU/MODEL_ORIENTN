import argparse
import json
from pathlib import Path
import pymupdf
parser = argparse.ArgumentParser()
parser.add_argument("--pdf", required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()
doc = pymupdf.open(args.pdf)
pages = []
for i, page in enumerate(doc, start=1):
 pages.append({"page": i, "text": page.get_text("text")})
texte = "\n\n".join(f"=== PAGE {p['page']} ===\n{p['text']}" for p in pages)
Path(args.out).write_text(texte, encoding="utf-8")
Path(args.out.replace(".txt", ".json")).write_text(
 json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"{len(pages)} pages extraites vers {args.out}")
