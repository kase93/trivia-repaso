# TriviaRepaso — 2.º DAM

Juego de trivia para repasar los bancos de preguntas de **Desarrollo de Interfaces** y **Programación Multimedia** (UD, proyecto y ampliación). Todo va dentro de un único HTML: sin instalación, sin servidor y sin conexión.

![Portada](docs/screenshots/01-portada.png)

Todo lo necesario para empezar —material, duración y tema— cabe en la primera pantalla, sin desplazarse.

## Jugar

Descarga **`trivia-DI.html`** desde [Releases](../../releases/latest) y ábrelo con doble clic. También puedes clonar el repo y ejecutar `abrir-trivia.bat`.

- **105 preguntas** de Desarrollo de Interfaces.
- **66 preguntas** de Programación Multimedia organizadas por UD.
- **100 preguntas** del proyecto «Centro de acogida» de PMDM.
- **70 preguntas** de ampliación de PMDM (temario completo y Flutter).
- Partidas de 10, 20 o todas las preguntas, con filtro por tema.
- Preguntas de verdadero/falso y de unir pares, con explicación tras cada respuesta.
- Animación al encadenar 3 aciertos (y cada 5 después).
- Teclado: `V`/`F` o `1`/`2` para responder, `Enter`/`Espacio` para continuar.

| Verdadero o falso | Contexto de preguntas citadas |
|---|---|
| ![Pregunta V/F](docs/screenshots/03-pregunta-vf.png) | ![Contexto](docs/screenshots/04-contexto-codigo.png) |

![Unir pares](docs/screenshots/05-unir-pares.png)

## Estructura

```
trivia.template.html      plantilla del juego (HTML + CSS + JS)
questions/*.json          bancos de preguntas por material
build_trivia.py           genera trivia-DI.html desde la plantilla y los JSON
extract_*.py              scripts de extracción de los PDFs originales
```

Para regenerar el juego tras editar las preguntas:

```bash
python build_trivia.py
```

Basado en los bancos de preguntas de 2.º DAM. Guía más detallada: [docs/guia.md](docs/guia.md).
