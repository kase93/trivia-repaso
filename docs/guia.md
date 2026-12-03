# TriviaRepaso — 2.º DAM

Juego de trivia autocontenido para repasar los bancos de preguntas de **Desarrollo de Interfaces** y **Programación Multimedia** (2.º DAM).

## Jugar

- Doble clic en **`abrir-trivia.bat`** (abre el juego en el navegador), o
- doble clic directamente en **`trivia-DI.html`**.

No necesita servidor, instalación ni conexión: todo el HTML, el CSS, el JavaScript y las preguntas van dentro de `trivia-DI.html`.

Al abrir el juego, elige el **material** en la portada:

- **Desarrollo de Interfaces:** 105 preguntas.
- **Programación Multimedia:** 66 preguntas organizadas por UD.
- **PMDM · Proyecto Centro de acogida:** 100 preguntas sobre los tres cuestionarios del proyecto.
- **PMDM · Ampliación:** 70 preguntas extra del temario completo y de Flutter.

### Cómo se juega

- Elige **10**, **20** o **todas** las preguntas del material, y opcionalmente filtra por tema.
- **Verdadero/falso:** responde con `V` / `F` o `1` / `2`.
- **Unir pares:** aparecen cinco elementos a la izquierda y seis respuestas posibles. Elige una letra para cada elemento y pulsa **Comprobar parejas**.
- Pulsa `Enter` o `Espacio` para pasar a la siguiente pregunta una vez comprobada.
- Al encadenar 3 aciertos (y cada 5 después) se celebra la racha con una animación breve.
- Si una pregunta cita otra («pregunta 34», «preguntas 83 y 92»), aparece un bloque **Contexto** con el enunciado y el código de la pregunta citada.
- Cada respuesta muestra la explicación del banco y, en las de unir pares, las cinco parejas completas.
- Puntuación: 10 puntos por pregunta acertada + 2 por cada acierto consecutivo extra (máximo 20 por pregunta). En las de unir pares hay que acertar las cuatro parejas para sumar.
- El récord de precisión (por material), el material elegido y el tema claro/oscuro se guardan en el navegador (`localStorage`).

## Archivos

| Archivo | Para qué sirve |
| --- | --- |
| `trivia-DI.html` | **Juego final listo para abrir** con todos los materiales incrustados. |
| `abrir-trivia.bat` | Lanzador de Windows: abre el juego con el navegador predeterminado. |
| `trivia.template.html` | Plantilla editable (HTML + CSS + JS) con el hueco `__DECKS_JSON__`. |
| `questions/` | Un JSON por material; el build los lee todos. |
| `questions/desarrollo-interfaces.json` | Banco DI: 105 preguntas y sus temas. |
| `questions/programacion-multimedia.json` | Banco PMDM: 66 preguntas y 12 temas. |
| `questions/programacion-multimedia-proyecto.json` | Banco del proyecto de PMDM: 100 preguntas y 11 temas. |
| `questions/programacion-multimedia-ampliacion.json` | Banco de ampliación de PMDM: 70 preguntas y 6 temas. |
| `build_trivia.py` | Inyecta todos los JSON de `questions/` en la plantilla y genera `trivia-DI.html`. |
| `extract_banco.py` | Reextrae DI desde su PDF y escribe `questions/desarrollo-interfaces.json`. |
| `extract_pmdm.py` | Reextrae Programación Multimedia desde su PDF y escribe `questions/programacion-multimedia.json`. |
| `banco-preguntas-solucion.pdf` | Copia del PDF de DI. |
| `banco-preguntas-pmdm.pdf` | Copia del PDF de Programación Multimedia. |

`questions.json` y `apuntes.json` en la raíz son la salida intermedia antigua de `extract_banco.py`; el juego ya no los usa directamente.

## Regenerar

Si cambias la plantilla o algún JSON:

```bash
python build_trivia.py
```

Si quieres volver a extraer los bancos desde los PDF:

```bash
python extract_banco.py
python extract_pmdm.py
python build_trivia.py
```

Los scripts funcionan desde cualquier carpeta: usan su propia ubicación para encontrar `questions/`, la plantilla y los PDF incluidos. Puedes pasar otra ruta como argumento:

```bash
python extract_banco.py "C:/ruta/al/banco-preguntas-solucion.pdf"
python extract_pmdm.py "C:/ruta/al/banco-preguntas-solucion (1).pdf"
```

Los extractores necesitan PyMuPDF (`pip install pymupdf`). El juego final no necesita ninguna dependencia.

## Añadir otro temario

Crea un archivo en `questions/` con esta forma mínima:

```json
{
  "id": "mi-temario",
  "title": "Mi temario",
  "shortTitle": "MT",
  "subtitle": "Banco de preguntas del temario",
  "description": "Descripción que aparece en la portada.",
  "source": "mi-banco.pdf",
  "order": 50,
  "topics": [
    { "id": "1", "label": "Tema 1" },
    { "id": "2", "label": "Tema 2" }
  ],
  "questions": []
}
```

Cada pregunta puede ser de verdadero/falso:

```json
{ "n": 1, "type": "vf", "text": "Enunciado", "code": null, "answer": true, "why": "Explicación", "apunte": null, "topic": "1" }
```

o de unir pares:

```json
{
  "n": 2,
  "type": "match",
  "text": "Une cada elemento con su pareja.",
  "left": ["A", "B", "C", "D", "E"],
  "right": [
    { "letter": "a", "text": "..." },
    { "letter": "b", "text": "..." },
    { "letter": "c", "text": "..." },
    { "letter": "d", "text": "..." },
    { "letter": "e", "text": "..." },
    { "letter": "f", "text": "..." }
  ],
  "answer": { "1": "b", "2": "d", "3": "a", "4": "e", "5": "c" },
  "code": null,
  "why": "Explicación",
  "apunte": null,
  "topic": "1"
}
```

El campo `order` del temario decide su posición en la portada (menor, antes); si falta, se ordena por nombre de archivo. El campo `topic` es opcional: si falta, se usa `apunte` como número de tema. Los campos `title`, `shortTitle`, `subtitle` y `description` de cada temario son libres y se muestran en la interfaz, así que el juego se adapta a cualquier material.
