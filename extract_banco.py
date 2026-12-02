import json
import re
import sys
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parent
PDF_NAME = "banco-preguntas-solucion.pdf"

# Busca el PDF junto al script, en la carpeta del proyecto o en las carpetas padre.
candidates = [Path(sys.argv[1]).expanduser()] if len(sys.argv) > 1 else []
candidates += [
    BASE / PDF_NAME,
    BASE.parent / PDF_NAME,
    BASE.parent.parent / PDF_NAME,
    BASE.parent.parent.parent / PDF_NAME,
]
pdf_path = next((path for path in candidates if path.is_file()), None)
if pdf_path is None:
    raise SystemExit(
        f"No encuentro {PDF_NAME}. Pásame la ruta: python extract_banco.py <ruta-al-pdf>"
    )

print(f"Leyendo {pdf_path}")
doc = pymupdf.open(pdf_path)

# ---- collect rendered lines (question pages only) -------------------------
lines = []  # dicts: page, y, x0, text, code
started = False
for page_index, page in enumerate(doc):
    page_lines = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            spans = line["spans"]
            text = "".join(s["text"] for s in spans).strip()
            if not text:
                continue
            is_code = any(s["font"].startswith("Type3") for s in spans) and all(
                (s["font"].startswith("Type3") or not s["text"].strip()) for s in spans
            )
            page_lines.append(
                {
                    "page": page_index,
                    "y": round(line["bbox"][1], 1),
                    "x0": round(line["bbox"][0], 1),
                    "text": text,
                    "code": is_code,
                }
            )
    joined = "\n".join(l["text"] for l in page_lines)
    if not started and re.search(r"^1\.", joined, re.M) and "Cinco personas" in joined:
        started = True
    if started:
        if "Apuntes para entender las respuestas" in joined and any(
            l["text"].strip() == "Apuntes para entender las respuestas" for l in page_lines
        ):
            break
        lines.extend(page_lines)

# drop page footers
lines = [l for l in lines if not re.match(r"^DI · Preguntas de práctica · \d+ / 55$", l["text"])]

# ---- split into questions -------------------------------------------------
questions = []
current = None
for l in lines:
    m = re.match(r"^(\d{1,3})\.\s*(.*)$", l["text"])
    if m and (not current or int(m.group(1)) == current["n"] + 1):
        if current:
            questions.append(current)
        current = {"n": int(m.group(1)), "lines": []}
        rest = m.group(2).strip()
        if rest:
            current["lines"].append({**l, "text": rest, "x0": 68.7})
        continue
    if current is not None:
        current["lines"].append(l)
if current:
    questions.append(current)

print("questions:", len(questions), [q["n"] for q in questions][:5], questions[-1]["n"])

# ---- parse each question --------------------------------------------------
VF_RE = re.compile(r"^([VF])\s*([☐☒])$")
MATCH_ANS_RE = re.compile(r"^(\d+)\s*→\s*([a-e])(?:\s+(\d+)\s*→\s*([a-e]))*")


def clean(s):
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()

out = []
for q in questions:
    qlines = q["lines"]
    # statement / table / answer / explanation boundaries
    vf = None
    answer_line = None
    why = None
    for i, l in enumerate(qlines):
        t = l["text"]
        mv = VF_RE.match(t)
        if mv:
            answer_line = i
            if mv.group(2) == "☒":
                vf = mv.group(1) == "V"
            if i + 1 < len(qlines) and VF_RE.match(qlines[i + 1]["text"]):
                other = VF_RE.match(qlines[i + 1]["text"])
                answer_line = i + 1
                if other.group(2) == "☒":
                    vf = other.group(1) == "V"
            break
        if t.startswith("Por qué:"):
            answer_line = i
            break
        if re.match(r"^\d+\s*→\s*[a-e]", t):
            answer_line = i
            break

    # explanation
    for i, l in enumerate(qlines):
        if l["text"].startswith("Por qué:"):
            why = " ".join(
                x["text"] for x in qlines[i:] if not x["code"]
            ).strip()
            why = re.sub(r"^Por qué:\s*", "", why)
            break

    if why:
        why = clean(why)
    apunte = None
    ma = re.search(r"\(Apunte (\d+)\.\)", " ".join(x["text"] for x in qlines))
    if ma:
        apunte = int(ma.group(1))

    # matching answer map
    match_answer = None
    for l in qlines:
        t = l["text"]
        if re.match(r"^\d+\s*→\s*[a-e]", t):
            pairs = re.findall(r"(\d+)\s*→\s*([a-e])", t)
            match_answer = {int(a): b for a, b in pairs}
            break

    if vf is not None:
        stmt = " ".join(
            x["text"] for x in qlines[:answer_line]
            if not VF_RE.match(x["text"]) and not x["code"]
        )
        raw_code = [x for x in qlines[:answer_line] if x["code"]]
        code_lines = []
        if raw_code:
            base = min(x["x0"] for x in raw_code)
            for x in raw_code:
                indent = " " * (4 * round((x["x0"] - base) / 19.7))
                code_lines.append(indent + x["text"].strip())
        out.append(
            {
                "n": q["n"],
                "type": "vf",
                "text": clean(re.sub(r"\s+", " ", stmt)),
                "code": code_lines or None,
                "answer": vf,
                "why": why,
                "apunte": apunte,
            }
        )
        continue

    # matching question
    if match_answer:
        # A code block, if present, goes before the two-column table header.
        # Code-looking text inside table cells (mapToSource, CONFIRMAR, ...) must not be treated as a block.
        rows_by_y = {}
        for x in qlines:
            if not x["code"] and x["text"].strip():
                rows_by_y.setdefault(round(x["y"], 1), []).append(x)
        header_y = None
        for y in sorted(rows_by_y):
            row = rows_by_y[y]
            if any(x["x0"] < 150 for x in row) and any(x["x0"] > 150 for x in row):
                header_y = y
                break
        raw_code = [
            x for x in qlines[:answer_line]
            if x["code"] and header_y is not None and x["y"] < header_y
        ]
        code_lines = []
        if raw_code:
            base = min(x["x0"] for x in raw_code)
            for x in raw_code:
                indent = " " * (4 * round((x["x0"] - base) / 19.7))
                code_lines.append(indent + x["text"].strip())
        table_lines = [
            x for x in qlines[:answer_line]
            if not (x["code"] and header_y is not None and x["y"] < header_y)
        ]
        # locate right column x0: letter that starts the right options
        candidates = [
            l["x0"]
            for l in table_lines
            if l["x0"] > 150 and re.match(r"^[a-e]$", l["text"])
        ]
        if not candidates:
            candidates = [
                l["x0"]
                for l in table_lines
                if l["x0"] > 150 and re.match(r"^[a-e]\s", l["text"])
            ]
        right_x = min(candidates) if candidates else 330
        left = []
        right = []
        for l in table_lines:
            t = l["text"]
            if l["x0"] < right_x - 12:
                ml = re.match(r"^(\d+)\s*(.*)$", t)
                if ml and l["x0"] < 120:
                    left.append(ml.group(2).strip())
                elif left:
                    left[-1] = (left[-1] + " " + t).strip()
            else:
                mr = re.match(r"^([a-e])\s*$", t)
                if mr:
                    right.append({"letter": mr.group(1), "text": ""})
                elif re.match(r"^([a-e])\s+", t):
                    mr = re.match(r"^([a-e])\s+(.*)$", t)
                    right.append({"letter": mr.group(1), "text": mr.group(2).strip()})
                elif right:
                    right[-1]["text"] = (right[-1]["text"] + " " + t).strip()
        stmt = " ".join(
            x["text"] for x in qlines[: answer_line]
            if x["x0"] < right_x - 12 and not x["code"] and not x["text"].startswith("Une cada")
        )
        stmt = re.sub(r"\s+", " ", stmt).strip()
        intro = next((x["text"] for x in qlines if x["text"].startswith("Une cada")), "")
        # a few tables have a preamble whose cells got mixed into the intro line
        CLEAN = {
            34: "Una aplicación hace todas sus consultas con esta función. Une cada síntoma con su causa.",
            39: "La tabla registros tiene estas filas. Une cada consulta con su resultado.",
            79: "El detector acepta un gesto con una confianza mayor que 0,6. Une cada situación con el concepto que la describe.",
        }
        out.append(
            {
                "n": q["n"],
                "type": "match",
                "text": clean(CLEAN.get(q["n"], intro or stmt)),
                "left": [clean(x) for x in left],
                "right": [{"letter": r["letter"], "text": clean(r["text"])} for r in right],
                "answer": match_answer,
                "code": code_lines or None,
                "why": why,
                "apunte": apunte,
            }
        )
        continue

    print("UNPARSED", q["n"], qlines[:3])

# ---- apuntes del final del PDF -------------------------------------------
def extract_apuntes(document):
    """Devuelve {n: {title, paragraphs:[{text, code}]}} del apéndice de apuntes."""
    start_page = next(
        (
            i
            for i, page in enumerate(document)
            if "Apuntes para entender las respuestas" in page.get_text()
        ),
        32,
    )
    apuntes = {}
    current = None
    previous_bottom = None
    previous_page = None

    for page_index in range(start_page, document.page_count):
        page = document[page_index]
        raw = []
        for block in page.get_text("dict")["blocks"]:
            if block["type"] != 0:
                continue
            for line in block["lines"]:
                spans = line["spans"]
                text = "".join(span["text"] for span in spans).strip()
                if not text:
                    continue
                is_code = all(
                    span["font"].startswith("Type3") or not span["text"].strip()
                    for span in spans
                )
                raw.append(
                    (
                        line["bbox"][1],
                        line["bbox"][3],
                        line["bbox"][0],
                        text,
                        max(span["size"] for span in spans),
                        is_code,
                    )
                )

        # Las celdas de una misma fila de tabla comparten altura: se unen.
        raw.sort(key=lambda item: (round(item[0], 1), item[2]))
        rows = []
        for y0, y1, _x0, text, size, is_code in raw:
            if re.match(r"^DI · Preguntas de práctica · \d+ / 55$", text):
                continue
            if (
                rows
                and abs(y0 - rows[-1][0]) <= 1.5
                and is_code == rows[-1][4]
            ):
                row_y0, row_y1, parts, row_size, row_code = rows[-1]
                parts.append(text)
                rows[-1] = (
                    row_y0,
                    max(row_y1, y1),
                    parts,
                    max(row_size, size),
                    row_code,
                )
            else:
                rows.append((y0, y1, [text], size, is_code))

        for y0, y1, parts, size, is_code in rows:
            heading = re.match(r"^(\d{1,2})\.\s+(.+)$", parts[0])
            if size >= 11 and heading and 1 <= int(heading.group(1)) <= 21:
                number = int(heading.group(1))
                current = {
                    "title": re.sub(r"\s+", " ", heading.group(2)).strip(),
                    "paragraphs": [],
                }
                apuntes[number] = current
                previous_bottom = None
                previous_page = page_index
                continue
            if current is None:
                continue

            gap = (
                y0 - previous_bottom
                if previous_bottom is not None and previous_page == page_index
                else 99
            )
            text = "\n".join(parts) if is_code else " · ".join(parts)
            starts_new = (
                not current["paragraphs"]
                or gap > 4.5
                or current["paragraphs"][-1]["code"] != is_code
            )
            if starts_new:
                current["paragraphs"].append({"text": text, "code": is_code})
            else:
                previous = current["paragraphs"][-1]
                previous["text"] += ("\n" if is_code else " ") + text
            previous_bottom = y1
            previous_page = page_index

    for apunte in apuntes.values():
        clean_paragraphs = []
        for paragraph in apunte["paragraphs"]:
            if paragraph["code"]:
                text = "\n".join(
                    line.rstrip() for line in paragraph["text"].splitlines()
                ).strip()
            else:
                text = re.sub(r"\s+", " ", paragraph["text"]).strip()
            if text:
                clean_paragraphs.append({"text": text, "code": paragraph["code"]})
        apunte["paragraphs"] = clean_paragraphs
    return apuntes


apuntes = extract_apuntes(doc)
with (BASE / "apuntes.json").open("w", encoding="utf-8") as f:
    json.dump(apuntes, f, ensure_ascii=False, indent=1)
print("apuntes", len(apuntes))

with (BASE / "questions.json").open("w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

deck = {
    "id": "desarrollo-interfaces",
    "title": "Desarrollo de Interfaces",
    "shortTitle": "DI",
    "subtitle": "2.º DAM · 1.ª evaluación",
    "description": (
        "Banco oficial de Desarrollo de Interfaces: 105 preguntas de verdadero o falso "
        "y de unir pares, con los 21 apuntes del temario."
    ),
    "source": "banco-preguntas-solucion.pdf",
    "topics": [{"id": "0", "label": "General"}] + [
        {"id": str(number), "label": f"Apunte {number} · {data['title']}"}
        for number, data in sorted(apuntes.items())
    ],
    "apuntes": apuntes,
    "questions": out,
}
deck_path = BASE / "questions" / "desarrollo-interfaces.json"
deck_path.parent.mkdir(exist_ok=True)
with deck_path.open("w", encoding="utf-8") as f:
    json.dump(deck, f, ensure_ascii=False, indent=1)

vf_count = sum(1 for q in out if q["type"] == "vf")
mt = sum(1 for q in out if q["type"] == "match")
print("parsed", len(out), "vf", vf_count, "match", mt, "temas", len(deck["topics"]))
for q in out:
    if q["type"] == "match":
        print(q["n"], "L", len(q["left"]), "R", len(q["right"]), q["left"][:1], q["right"][:1], q["answer"])
