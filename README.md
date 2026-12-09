# TriviaRepaso — 2.º DAM

Juego de trivia para repasar los bancos de preguntas de **Desarrollo de Interfaces**, **Programación Multimedia** (UD, proyecto y ampliación), **Acceso a Datos · Tema 3** (ORM, JPA e Hibernate) y el simulacro de **TecnoVigo · UD3**. Todo va dentro de un único HTML: sin instalación, sin servidor y sin conexión.

![Portada](docs/screenshots/01-portada.png)

Todo lo necesario para empezar —material, duración y tema— cabe en la primera pantalla, sin desplazarse.

## Jugar

Descarga **`trivia-DI.html`** desde [Releases](../../releases/latest) y ábrelo con doble clic. También puedes clonar el repo y ejecutar `abrir-trivia.bat`.

- **105 preguntas** de Desarrollo de Interfaces.
- **203 preguntas** de Programación Multimedia en un único material (PMDM AMPLIO): repaso simple, proyecto «Centro de acogida» y ampliación del temario.
- **174 preguntas** de Acceso a Datos · Tema 3, con estilo de simulacro: ORM, entidades, relaciones, herencia, ciclo de vida, consultas y código con huecos.
- **40 preguntas** de TecnoVigo · UD3, una versión centrada solo en las partes A y B del simulacro: 5 V/F, 28 test de 3 opciones y 7 de código con huecos.
- Las preguntas que dependen de una clase o método muestran el **código de referencia** antes de responder.
- Partidas de 10, 20 o todas las preguntas, con filtro por tema.
- Preguntas de verdadero/falso, test de 3 opciones y completar código con desplegables, con explicación tras cada respuesta. **AD Tema 3 y TecnoVigo UD3 no usan unir pares**; los demás materiales conservan ese modo.
- Animación al encadenar 3 aciertos (y cada 5 después).
- Teclado: `V`/`F` o `1`/`2` en verdadero/falso, `1`/`2`/`3` en test, `Enter`/`Espacio` para continuar.

| Verdadero o falso | Contexto de preguntas citadas |
|---|---|
| ![Pregunta V/F](docs/screenshots/03-pregunta-vf.png) | ![Contexto](docs/screenshots/04-contexto-codigo.png) |

![Unir pares](docs/screenshots/05-unir-pares.png)

## Estructura

```
trivia.template.html      plantilla del juego (HTML + CSS + JS)
questions/*.json          bancos de preguntas por material
                          (incluye acceso-datos-tema3.json y tecnovigo-ud3.json)
build_trivia.py           genera trivia-DI.html desde la plantilla y los JSON
extract_*.py              scripts de extracción de los PDFs originales
```

Para regenerar el juego tras editar las preguntas:

```bash
python build_trivia.py
```

Basado en los bancos de preguntas de 2.º DAM. Guía más detallada: [docs/guia.md](docs/guia.md).
