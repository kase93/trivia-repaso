"""Extrae el banco de Programación Multimedia a questions/programacion-multimedia.json."""

import json
import re
import sys
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parent
PDF_NAME = "banco-preguntas-solucion (1).pdf"
FOOTER = re.compile(r"^PMDM · Preguntas de práctica · \d+ / 29$")
VF_RE = re.compile(r"([VF])\s*([☐☒])")
ANS_RE = re.compile(r"^\d+\s*→\s*[a-e]")

candidates = [Path(sys.argv[1]).expanduser()] if len(sys.argv) > 1 else []
candidates += [
    BASE / "banco-preguntas-pmdm.pdf",
    BASE / PDF_NAME,
    BASE.parent / PDF_NAME,
    BASE.parent.parent / PDF_NAME,
    Path("C:/Users/akeys/Documents/Sync/DAM/Programacion Multimedia") / PDF_NAME,
]
pdf_path = next((path for path in candidates if path.is_file()), None)
if pdf_path is None:
    raise SystemExit(
        f"No encuentro {PDF_NAME}. Pásame la ruta: python extract_pmdm.py <ruta-al-pdf>"
    )

print(f"Leyendo {pdf_path}")
doc = pymupdf.open(pdf_path)

sections = []
current_section = None
current_unit = None
lines = []
started = False

for page_index, page in enumerate(doc):
    page_lines = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            spans = [s for s in line["spans"] if s["text"].strip()]
            text = "".join(s["text"] for s in line["spans"]).strip()
            if not text:
                continue
            size = max(s["size"] for s in line["spans"])
            is_code = (
                bool(spans)
                and all(s["font"].startswith("Type3") for s in spans)
                and size < 9.5
            )
            page_lines.append(
                {
                    "page": page_index,
                    "y": round(line["bbox"][1], 1),
                    "x0": round(line["bbox"][0], 1),
                    "text": text,
                    "size": size,
                    "code": is_code,
                    "kind": None,
                    "section": None,
                }
            )

    # Detecta UD y secciones antes de separar preguntas.
    for item in page_lines:
        text = item["text"]
        size = item["size"]
        if re.match(r"^UD\d · ", text) and size >= 16:
            current_unit = text.split(" · ")[0]
            item["kind"] = "unit"
        elif 11.5 <= size < 16 and not item["code"] and current_unit:
            title = text.strip()
            if title and not title.startswith("UD"):
                current_section = {
                    "id": str(len(sections) + 1),
                    "label": f"{current_unit} · {title}" if current_unit else title,
                }
                sections.append(current_section)
                item["kind"] = "section"
        item["section"] = current_section["id"] if current_section else None

        if not started and re.match(r"^1\.(?:\s|$)", text) and item["x0"] < 65:
            started = True
        if started and not FOOTER.match(text):
            lines.append(item)

# Separa por número de pregunta.
questions = []
current = None
for item in lines:
    if item["kind"] in ("unit", "section"):
        continue
    match = re.match(r"^(\d{1,3})\.\s*(.*)$", item["text"])
    if match and item["x0"] < 65 and (not current or int(match.group(1)) == current["n"] + 1):
        if current:
            questions.append(current)
        current = {"n": int(match.group(1)), "section": item["section"], "lines": []}
        rest = match.group(2).strip()
        if rest:
            current["lines"].append({**item, "text": rest, "x0": 71.0})
        continue
    if current is not None:
        current["lines"].append(item)
if current:
    questions.append(current)

print("questions:", len(questions), "first", questions[0]["n"], "last", questions[-1]["n"])


def clean(value):
    value = re.sub(r"\s+([.,;:!?])", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def code_lines(raw, base=None):
    if not raw:
        return None
    base = base if base is not None else min(x["x0"] for x in raw)
    result = []
    for item in raw:
        indent = " " * (4 * round((item["x0"] - base) / 19.7))
        result.append(indent + item["text"].strip())
    return result or None


out = []
for q in questions:
    qlines = q["lines"]
    vf = None
    answer_line = None
    why = None

    for index, item in enumerate(qlines):
        markers = VF_RE.findall(item["text"])
        if markers:
            if answer_line is None:
                answer_line = index
            for letter, mark in markers:
                if mark == "☒":
                    vf = letter == "V"
            continue
        if item["text"].startswith("Por qué:"):
            answer_line = index
            break
        if ANS_RE.match(item["text"]):
            answer_line = index
            break

    for index, item in enumerate(qlines):
        if item["text"].startswith("Por qué:"):
            why = " ".join(x["text"] for x in qlines[index:])
            why = re.sub(r"^Por qué:\s*", "", why)
            break
    if why:
        why = clean(why)

    match_answer = None
    for item in qlines:
        if ANS_RE.match(item["text"]):
            pairs = re.findall(r"(\d+)\s*→\s*([a-e])", item["text"])
            match_answer = {int(a): b for a, b in pairs}
            break

    if vf is not None:
        stmt = " ".join(
            x["text"]
            for x in qlines[:answer_line]
            if not x["code"] and not VF_RE.search(x["text"])
        )
        raw_code = [x for x in qlines[:answer_line] if x["code"]]
        out.append(
            {
                "n": q["n"],
                "type": "vf",
                "text": clean(stmt),
                "code": code_lines(raw_code),
                "answer": vf,
                "why": why,
                "apunte": None,
                "topic": q["section"],
            }
        )
        continue

    if match_answer:
        rows_by_y = {}
        for item in qlines:
            if not item["code"] and item["text"].strip():
                rows_by_y.setdefault(item["y"], []).append(item)
        header_y = None
        for y in sorted(rows_by_y):
            row = rows_by_y[y]
            if any(x["x0"] < 150 for x in row) and any(x["x0"] > 150 for x in row):
                header_y = y
                break

        block = [
            x
            for x in qlines[:answer_line]
            if x["code"] and header_y is not None and x["y"] < header_y
        ]
        table_lines = [
            x
            for x in qlines[:answer_line]
            if not (x["code"] and header_y is not None and x["y"] < header_y)
        ]
        candidates_x = [
            x["x0"]
            for x in table_lines
            if x["x0"] > 100 and re.match(r"^[a-e]$", x["text"])
        ]
        right_x = min(candidates_x) if candidates_x else 210

        left = []
        right = []
        for item in table_lines:
            text = item["text"]
            if item["x0"] < right_x - 12:
                match = re.match(r"^(\d+)\s*(.*)$", text)
                if match and item["x0"] < 120:
                    left.append(match.group(2).strip())
                elif left:
                    left[-1] = (left[-1] + " " + text).strip()
            else:
                match = re.match(r"^([a-e])\s*$", text)
                if match:
                    right.append({"letter": match.group(1), "text": ""})
                else:
                    match = re.match(r"^([a-e])\s+(.*)$", text)
                    if match:
                        right.append(
                            {"letter": match.group(1), "text": match.group(2).strip()}
                        )
                    elif right:
                        right[-1]["text"] = (right[-1]["text"] + " " + text).strip()

        intro = next(
            (x["text"] for x in qlines if x["text"].startswith("Une cada")), ""
        )
        stmt = " ".join(
            x["text"]
            for x in qlines[:answer_line]
            if not x["code"]
            and x["x0"] < right_x - 12
            and (header_y is None or x["y"] < header_y)
        )
        out.append(
            {
                "n": q["n"],
                "type": "match",
                "text": clean(intro or stmt),
                "left": [clean(x) for x in left],
                "right": [
                    {"letter": r["letter"], "text": clean(r["text"])} for r in right
                ],
                "answer": match_answer,
                "code": code_lines(block),
                "why": why,
                "apunte": None,
                "topic": q["section"],
            }
        )
        continue

    print("UNPARSED", q["n"], [x["text"] for x in qlines[:5]])

vf_count = sum(1 for q in out if q["type"] == "vf")
match_count = sum(1 for q in out if q["type"] == "match")
print("parsed", len(out), "vf", vf_count, "match", match_count, "topics", len(sections))
for q in out:
    if q["type"] == "match":
        print(
            q["n"],
            "L",
            len(q["left"]),
            "R",
            len(q["right"]),
            q["left"][:1],
            q["right"][:1],
            q["answer"],
        )

deck = {
    "id": "programacion-multimedia",
    "title": "Programación Multimedia",
    "shortTitle": "PMDM",
    "subtitle": "2.º DAM · 1.ª evaluación",
    "description": (
        "Banco oficial de Programación Multimedia: 66 preguntas de verdadero o falso "
        "y de unir pares sobre Android, Kotlin, datos y multimedia."
    ),
    "source": PDF_NAME,
    "topics": [{"id": section["id"], "label": section["label"]} for section in sections],
    "questions": out,
}
out_path = BASE / "questions" / "programacion-multimedia.json"
out_path.parent.mkdir(exist_ok=True)
out_path.write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")
print("escrito", out_path)
