# TriviaRepaso — 2.º DAM

Juego de trivia autocontenido para repasar los bancos de preguntas de **Desarrollo de Interfaces**, **Programación Multimedia**, **Acceso a Datos · Tema 3** y el simulacro de **TecnoVigo · UD3** (2.º DAM).

## Jugar

- Doble clic en **`abrir-trivia.bat`** (abre el juego en el navegador), o
- doble clic directamente en **`trivia-DI.html`**.

No necesita servidor, instalación ni conexión: todo el HTML, el CSS, el JavaScript y las preguntas van dentro de `trivia-DI.html`.

Al abrir el juego, elige el **material** en la portada:

- **Desarrollo de Interfaces:** 105 preguntas.
- **PMDM AMPLIO:** 203 preguntas en un solo material; unifican el repaso simple, el proyecto «Centro de acogida» y la ampliación del temario y de Flutter.
- **Acceso a Datos · Tema 3:** 174 preguntas de estilo simulacro sobre ORM, JPA e Hibernate (entidades, relaciones, herencia, ciclo de vida, consultas y código con huecos).
- **TecnoVigo · UD3:** 40 preguntas centradas solo en las partes A y B del simulacro: 5 V/F, 28 test de 3 opciones y 7 de código con huecos.

### Cómo se juega

- Elige **10**, **20** o **todas** las preguntas del material, y opcionalmente filtra por tema.
- **Verdadero/falso:** responde con `V` / `F` o `1` / `2`.
- **Test de 3 opciones:** elige una de las tres respuestas; solo una es correcta. Es el formato principal de AD Tema 3 y de TecnoVigo UD3, junto a V/F y código.
- **Unir pares (otros materiales):** aparecen varios elementos a la izquierda y una lista de respuestas (con alguna de más). Elige una letra para cada elemento y pulsa **Comprobar parejas**.
- **Completar código:** cada hueco `[[n]]` se convierte en un desplegable con 3 opciones. Elige una opción por hueco y pulsa **Comprobar código**.
- **Código de referencia:** las preguntas de TecnoVigo que dependen de una clase o método muestran el fragmento correspondiente antes de las opciones.
- Pulsa `Enter` o `Espacio` para pasar a la siguiente pregunta una vez comprobada.
- Al encadenar 3 aciertos (y cada 5 después) se celebra la racha con una animación breve.
- Si una pregunta cita otra («pregunta 34», «preguntas 83 y 92»), aparece un bloque **Contexto** con el enunciado y el código de la pregunta citada.
- Cada respuesta muestra la explicación del banco; en las de test, la opción correcta; en las de unir pares, todas las parejas completas; y en las de código, el fragmento correcto de cada hueco.
- Puntuación: 10 puntos por pregunta acertada + 2 por cada acierto consecutivo extra (máximo 20 por pregunta). En las de unir pares hay que acertar todas las parejas para sumar; en las de código, todos los huecos; en V/F y test, basta con elegir la respuesta correcta.
- El récord de precisión (por material), el material elegido y el tema claro/oscuro se guardan en el navegador (`localStorage`).

## Archivos

| Archivo | Para qué sirve |
| --- | --- |
| `trivia-DI.html` | **Juego final listo para abrir** con todos los materiales incrustados. |
| `abrir-trivia.bat` | Lanzador de Windows: abre el juego con el navegador predeterminado. |
| `trivia.template.html` | Plantilla editable (HTML + CSS + JS) con el hueco `__DECKS_JSON__`. |
| `questions/` | Un JSON por material; el build los lee todos. |
| `questions/desarrollo-interfaces.json` | Banco DI: 105 preguntas y sus temas. |
| `questions/pmdm-amplio.json` | Banco PMDM AMPLIO: 203 preguntas y 18 temas (repaso simple, proyecto y ampliación). |
| `questions/acceso-datos-tema3.json` | Simulacro AD Tema 3: 174 preguntas y 15 temas (V/F, test de 3 opciones y código con huecos; sin unir pares). |
| `questions/tecnovigo-ud3.json` | Versión TecnoVigo UD3: 40 preguntas basadas solo en las partes A y B (5 V/F, 28 test y 7 de código). |
| `build_trivia.py` | Inyecta todos los JSON de `questions/` en la plantilla y genera `trivia-DI.html`. |
| `extract_banco.py` | Reextrae DI desde su PDF y escribe `questions/desarrollo-interfaces.json`. |
| `extract_pmdm.py` | Reextrae Programación Multimedia desde su PDF (material antiguo, ya no se usa). |
| `banco-preguntas-solucion.pdf` | Copia del PDF de DI. |
| `banco-preguntas-pmdm.pdf` | Copia del PDF de Programación Multimedia. |
| `AD_Tema3_Simulacro_Examen_ALUMNADO_Nortempo.pdf` | Simulacro original de Acceso a Datos, Tema 3. |
| `AD_Tema3_Cuaderno_de_estudio_Nortempo.pdf` | Cuaderno de estudio del Tema 3. |
| `01_AD_UD3_Simulacro_Parte_A_ALUMNADO.pdf` | Simulacro TecnoVigo, parte A: desarrollo profesional. |
| `02_AD_UD3_Simulacro_Parte_B_ALUMNADO.pdf` | Simulacro TecnoVigo, parte B: comprensión técnica y huecos. |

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

de test con 3 opciones (solo una correcta; `answer` es el índice 0–2):

```json
{
  "n": 2,
  "type": "choice",
  "text": "¿Qué componente implementa JPA?",
  "options": ["Hibernate", "Maven", "El conector JDBC"],
  "answer": 0,
  "code": null,
  "why": "Hibernate es una implementación de JPA.",
  "topic": "1"
}
```

o de unir pares (los materiales que aún usan ese modo):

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

o de completar código:

```json
{
  "n": 3,
  "type": "code",
  "text": "Completa el mapeo de la entidad.",
  "code": [
    "@Entity",
    "public class Equipo {",
    "    [[1]]",
    "    private Long id;",
    "    [[2]]",
    "    private String nombre;",
    "}"
  ],
  "blanks": [
    {
      "id": "1",
      "options": [
        { "value": "0", "text": "@Id" },
        { "value": "1", "text": "@Column" },
        { "value": "2", "text": "@Transient" }
      ]
    },
    {
      "id": "2",
      "options": [
        { "value": "0", "text": "@Transient" },
        { "value": "1", "text": "@Column(nullable = false)" },
        { "value": "2", "text": "@JoinColumn(name = \"id\")" }
      ]
    }
  ],
  "answer": { "1": "0", "2": "1" },
  "why": "Explicación",
  "topic": "13"
}
```

Cada `[[n]]` del código se sustituye por un desplegable con las 3 opciones de `blanks[n]`; `answer[n]` es el índice (como texto) de la opción correcta. En el juego, los huecos llevan una opción vacía inicial y luego las tres respuestas.

El campo `order` del temario decide su posición en la portada (menor, antes); si falta, se ordena por nombre de archivo. El campo `topic` es opcional: si falta, se usa `apunte` como número de tema. Los campos `title`, `shortTitle`, `subtitle` y `description` de cada temario son libres y se muestran en la interfaz, así que el juego se adapta a cualquier material.
