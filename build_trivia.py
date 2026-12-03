"""Inyecta los temarios de questions/ en la plantilla y genera el juego."""

import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
QUESTIONS_DIR = BASE / "questions"
OUT = BASE / "trivia-DI.html"


def slug(value):
    value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return value or "temario"


decks = []
for path in sorted(QUESTIONS_DIR.glob("*.json")):
    with path.open(encoding="utf-8") as f:
        deck = json.load(f)

    # También acepta un JSON que sea solo la lista de preguntas.
    if isinstance(deck, list):
        deck = {
            "id": slug(path.stem),
            "title": path.stem.replace("-", " ").title(),
            "shortTitle": path.stem[:8].upper(),
            "subtitle": "Temario",
            "description": f"Banco de preguntas de {path.stem}.",
            "source": path.name,
            "topics": [],
            "questions": deck,
        }

    deck.setdefault("id", slug(path.stem))
    deck.setdefault("title", deck["id"].replace("-", " ").title())
    deck.setdefault("shortTitle", deck["title"][:8].upper())
    deck.setdefault("subtitle", "Temario")
    deck.setdefault("description", "")
    deck.setdefault("source", path.name)
    deck.setdefault("topics", [])
    deck.setdefault("apuntes", None)
    deck.setdefault("order", 100)
    deck.setdefault("questions", [])

    questions = deck["questions"]
    for q in questions:
        if "topic" not in q:
            q["topic"] = str(q.get("apunte", 0) if q.get("apunte") is not None else 0)
        q["topic"] = str(q["topic"])
        q.setdefault("apunte", None)

    if not deck["topics"]:
        seen = []
        for q in questions:
            if q["topic"] not in seen:
                seen.append(q["topic"])
        deck["topics"] = [{"id": topic, "label": f"Tema {topic}"} for topic in seen]

    decks.append(deck)

if not decks:
    raise SystemExit(f"No hay temarios en {QUESTIONS_DIR}")

# El campo "order" decide el orden en la portada; si no está, se usa el nombre.
decks.sort(key=lambda d: (d["order"], d["id"]))

data = json.dumps(decks, ensure_ascii=False, separators=(",", ":")).replace("<", "\u003c")

with (BASE / "trivia.template.html").open(encoding="utf-8") as f:
    template = f.read()

html = template.replace("__DECKS_JSON__", data)
OUT.write_text(html, encoding="utf-8")

for deck in decks:
    print(f"  {deck['id']}: {len(deck['questions'])} preguntas, {len(deck['topics'])} temas")
print(f"{OUT.name} generado con {len(decks)} temarios ({len(html):,} caracteres)")
