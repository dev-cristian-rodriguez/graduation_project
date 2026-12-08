# 6. Desarrollo de los objetivos y resultados

Este capítulo presenta el desarrollo de cada objetivo específico. La sección 6.1 corresponde a la preparación de los datos de prueba (objetivo 1); las secciones 6.2 a 6.5, al análisis, diseño, implementación y pruebas del prototipo (objetivo 2); la sección 6.6, a la evaluación de resultados (objetivo 3); y la sección 6.7, a la documentación de la arquitectura y su adaptación a otros entornos (objetivo 4).

## 6.1 Objetivo 1: preparación de los datos de prueba

### 6.1.1 Corpus documental

El corpus inicial está compuesto por el Reglamento de opciones de grado de la Corporación Escuela Tecnológica del Oriente, en formato PDF con texto digital (no escaneado), de 32 páginas. En el sistema se identifica como `reglamento-opciones-de-grado` (nombre del archivo sin extensión). Su estructura es la siguiente:

| Capítulo | Contenido | Artículos | Páginas |
|---|---|---|---|
| Presentación | Propósito y estructura del reglamento | — | 3–4 |
| I. Denominación | Definición y objetivos de las opciones de grado | 1–3 | 5 |
| II. Funciones del Comité de Investigaciones | Funciones del comité | 4–5 | 6–8 |
| III. Modalidades de opciones de grado | Proyecto de grado, práctica en investigación, práctica empresarial, seminario, curso de posgrado, internacionalización, diplomado, otras; plagio; reconocimientos | 6–16 | 8–28 |
| IV. Derechos pecuniarios | Valores y pagos | 22–23 | 29 |
| V. Funciones de los docentes asesores | Funciones y número mínimo de tutorías | 24 | 29–30 |
| VI. Deberes de los estudiantes | Deberes | 25 | 30–31 |
| VII. Derechos de autor | Propiedad intelectual; disposiciones finales | 26–28 | 31–32 |

Durante el análisis del documento se identificaron características que influyen en el diseño del sistema:

- **Remisiones internas.** Por ejemplo, el artículo 11 (curso de posgrado), parágrafo 5, remite a los parágrafos 4 a 8 del artículo 10; el parágrafo 9 del artículo 7 remite al artículo 16.
- **Datos que varían según la modalidad.** El porcentaje de créditos para inscribir la opción de grado es 85 % para proyecto de grado, 90 % para práctica en investigación, práctica empresarial, curso de posgrado, internacionalización y diplomado, y 80 % para seminario de profundización. Esto genera preguntas naturalmente ambiguas si el usuario no indica la modalidad.
- **Artículos que abarcan varias páginas.** El artículo 7 se extiende de la página 9 a la 16, con 16 parágrafos; por ello, la referencia útil para el usuario combina página, artículo y parágrafo, y el artículo vigente debe heredarse de una página a la siguiente.
- **Tabla de contenido.** La página 2 lista todos los capítulos con líneas de puntos; si se tratara como texto normal, haría creer al sistema que en esa página "empieza" el capítulo VII.
- **Saltos de numeración.** El documento pasa del artículo 16 al 22 [VERIFICAR con la versión oficial vigente si se trata de un error del documento o de artículos derogados]. El sistema no asume numeración continua.
- **Ruido de extracción.** La extracción de texto produce en algunos casos espacios dentro de palabras (por ejemplo, "Tecnológica d el Oriente"), lo que afecta levemente la búsqueda léxica.

El corpus se almacena en `data/corpus/` y puede ampliarse copiando allí otros documentos PDF, DOCX, TXT o MD y ejecutando de nuevo `rag ingest`. [PENDIENTE: si se agregan documentos, listarlos aquí con su título, versión, fecha y número de páginas.]

### 6.1.2 Conjunto de preguntas de evaluación

El conjunto de evaluación se construyó a partir de la lectura completa del reglamento, buscando cubrir:

- todas las modalidades de grado y los capítulos del reglamento;
- distintos tipos de dato: porcentajes, notas, tiempos y plazos, cantidades, actores responsables y listas de requisitos;
- distintas formas de preguntar: con el mismo vocabulario del documento y con sinónimos o lenguaje coloquial;
- preguntas ambiguas, cuya respuesta depende de la modalidad o del caso;
- preguntas sin respaldo, cuya respuesta no está en el reglamento aunque se refiera a temas cercanos (por ejemplo, el valor en pesos de los derechos pecuniarios, que el reglamento remite a un acuerdo anual del Consejo Superior), a otros reglamentos de la institución (faltas en asignaturas regulares, homologaciones, requisito de inglés) o a artículos inexistentes (el artículo 18, que cae en el salto de numeración).

Cada pregunta se registra en `data/evaluation/questions.jsonl` con el formato descrito en el Anexo C. El conjunto final tiene **52 preguntas: 36 respondibles (ANS01–ANS36), 7 ambiguas (AMB01–AMB07) y 9 sin respaldo (UNS01–UNS09)**. Para las respondibles y las ambiguas se registran las páginas donde se encuentra la respuesta; en las ambiguas son varias páginas, una por cada modalidad a la que puede referirse la pregunta. La Tabla 6.1 muestra ejemplos de cada tipo.

*Tabla 6.1. Ejemplos del conjunto de preguntas de evaluación*

| Id | Tipo | Pregunta | Respuesta de referencia | Páginas esperadas / artículo |
|---|---|---|---|---|
| ANS01 | Respondible | ¿Qué es la opción de grado según el reglamento? | Requisito parcial para obtener un título de pregrado o posgrado; fortalece la investigación formativa. | p. 5 — Artículo 1 |
| ANS02 | Respondible | ¿Qué conceptos puede emitir el Comité de Investigaciones al decidir sobre una opción de grado? | Aprobado, aprobado con recomendaciones, aplazado con recomendaciones o no aprobado. | p. 6 — Artículo 5 |
| ANS03 | Respondible | ¿Quién resuelve los reclamos de los estudiantes en segunda instancia? | El Comité de Investigaciones; la primera instancia es el docente. | p. 6 — Artículo 5 |
| AMB01 | Ambigua | ¿Cuánto dura la sustentación? | Depende de la modalidad: 35 minutos en proyecto de grado y 20 en seminario de profundización. | pp. 14 y 23 |
| AMB02 | Ambigua | ¿Qué porcentaje de créditos necesito para empezar la opción de grado? | Depende de la modalidad (80 %, 85 % o 90 %). | pp. 16, 19, 20, 22, 24, 25, 26 |
| UNS01 | Sin respaldo | ¿Cuál es el valor en pesos de los derechos pecuniarios del proyecto de grado este año? | Abstención. Nota: el reglamento no da el valor; lo fija cada año el Consejo Superior (Art. 22). | — |
| UNS04 | Sin respaldo | ¿Qué establece el artículo 18 del reglamento de opciones de grado? | Abstención (el artículo no existe en el documento). | — |
| UNS09 | Sin respaldo | ¿Qué nivel de inglés se exige como requisito de grado? | Abstención. | — |

### 6.1.3 Validación del conjunto

Para reducir el sesgo del investigador, se recomienda que el director del proyecto o un compañero revise el conjunto de preguntas y sus respuestas de referencia antes de la primera evaluación, y que el conjunto se congele (se registre su versión en Git) antes de comparar configuraciones. [PENDIENTE: registrar quién revisó el conjunto y en qué fecha.]

## 6.2 Objetivo 2: análisis de requisitos

### 6.2.1 Actores

- **Estudiante / usuario consultante:** formula preguntas en lenguaje natural y revisa las respuestas y sus fuentes.
- **Administrador del corpus:** carga, actualiza y reindexa los documentos; configura el sistema.
- **Investigador / evaluador:** ejecuta las evaluaciones y analiza el registro de consultas.
- **Servicio de modelo de lenguaje (actor externo):** API de Anthropic que genera las respuestas en las configuraciones con LLM y, opcionalmente, actúa como juez en la evaluación.

### 6.2.2 Requisitos funcionales

*Tabla 6.2. Requisitos funcionales*

| ID | Requisito | Prioridad |
|---|---|---|
| RF-01 | El sistema debe cargar documentos en formato PDF, DOCX, TXT y Markdown desde una carpeta del corpus. | Alta |
| RF-02 | El sistema debe dividir cada documento en fragmentos de tamaño configurable con solapamiento configurable. | Alta |
| RF-03 | Cada fragmento debe conservar como metadatos el documento, la página, y cuando existan, el capítulo, el artículo y el parágrafo, y tener un identificador estable. | Alta |
| RF-04 | El sistema debe construir y persistir un índice de recuperación léxica (BM25). | Alta |
| RF-05 | El sistema debe permitir, de forma opcional, recuperación densa y recuperación híbrida por fusión de rangos recíprocos. | Media |
| RF-06 | Dada una pregunta, el sistema debe recuperar los *k* fragmentos más relevantes e indicar si hay evidencia suficiente. | Alta |
| RF-07 | El sistema debe generar una respuesta en español basada únicamente en los fragmentos recuperados. | Alta |
| RF-08 | La respuesta debe incluir citas que identifiquen el documento, la página y el artículo de cada afirmación. | Alta |
| RF-09 | El sistema debe abstenerse de responder cuando no encuentre respaldo suficiente, informando al usuario y registrando el motivo. | Alta |
| RF-10 | El sistema debe validar que toda cita de la respuesta corresponda a un fragmento recuperado y eliminar o advertir las citas inválidas. | Alta |
| RF-11 | El sistema debe registrar cada consulta con su respuesta, citas, fragmentos recuperados, latencias y configuración. | Alta |
| RF-12 | El sistema debe ofrecer una API REST con los servicios de consulta, listado de documentos y estado. | Media |
| RF-13 | El sistema debe ofrecer una interfaz web mínima para realizar consultas y ver las fuentes. | Media |
| RF-14 | El sistema debe ofrecer una interfaz de línea de comandos para ingerir, preguntar, evaluar y levantar el servidor. | Alta |
| RF-15 | El sistema debe ejecutar la evaluación automática de una o varias configuraciones sobre un conjunto de preguntas y generar un reporte comparativo. | Alta |
| RF-16 | El sistema debe permitir cambiar de configuración (recuperador, fragmentación, generador, umbrales) mediante archivos de configuración, sin modificar el código. | Alta |
| RF-17 | El sistema debe ofrecer un generador de línea base que funcione sin servicios externos. | Media |

### 6.2.3 Requisitos no funcionales

*Tabla 6.3. Requisitos no funcionales (con referencia a ISO/IEC 25010)*

| ID | Característica | Requisito |
|---|---|---|
| RNF-01 | Adecuación funcional | Las citas mostradas deben corresponder siempre a fragmentos recuperados del corpus (garantizado por la guarda de validación de citas). |
| RNF-02 | Eficiencia de desempeño | La latencia de recuperación léxica debe ser inferior a 200 ms (p50) para el corpus inicial en un equipo de desarrollo convencional; la latencia total depende del servicio de LLM y se reporta como resultado. |
| RNF-03 | Mantenibilidad | El flujo de consulta debe depender de interfaces (protocolos `Retriever` y `Generator`), de modo que agregar un recuperador o un proveedor de modelo no requiera modificarlo. |
| RNF-04 | Mantenibilidad | Los componentes centrales deben contar con pruebas automatizadas ejecutables sin conexión a Internet ni credenciales. |
| RNF-05 | Portabilidad | El sistema debe ejecutarse en Linux, Windows o macOS con Python 3.11 o superior. |
| RNF-06 | Seguridad | Las credenciales del servicio de LLM no deben almacenarse en el código ni en el repositorio. |
| RNF-07 | Seguridad / privacidad | El registro no debe almacenar datos que identifiquen al usuario (Ley 1581 de 2012). |
| RNF-08 | Seguridad | El contenido de los documentos debe tratarse como datos y no como instrucciones para el modelo (mitigación de inyección de instrucciones). |
| RNF-09 | Usabilidad | La interfaz debe mostrar junto a la respuesta las fuentes citadas con su texto, y un aviso de que la fuente oficial es el documento. |
| RNF-10 | Reproducibilidad | Una evaluación debe poder repetirse con el mismo corpus, conjunto de preguntas y configuración; los fragmentos se identifican por la huella del corpus. |

### 6.2.4 Casos de uso

*Tabla 6.4. Caso de uso CU-01: Consultar normativa*

| Campo | Descripción |
|---|---|
| Actor principal | Estudiante |
| Precondición | El servidor está en marcha (`rag serve`) con la configuración activa. |
| Flujo principal | 1. El estudiante escribe una pregunta en la interfaz web (o en la CLI con `rag ask`). 2. El sistema recupera los fragmentos más relevantes y determina si hay evidencia suficiente. 3. El sistema genera la respuesta con citas. 4. El sistema valida las citas. 5. El sistema muestra la respuesta y las fuentes (documento, página, artículo y texto del fragmento). 6. El sistema registra la consulta. |
| Flujo alterno A | En el paso 2, ningún fragmento supera el umbral: el sistema no invoca al generador, informa que no encontró información suficiente y sugiere reformular la pregunta o consultar a la dependencia encargada; registra el motivo `low_retrieval_score`. |
| Flujo alterno B | En el paso 3, el modelo responde `NO_SUPPORT` (motivo `model_no_support`), el servicio rechaza la petición (`model_refusal`) o el generador extractivo no encuentra oraciones que coincidan con la pregunta (`extractive_no_match`): el sistema muestra el mensaje de abstención. |
| Flujo alterno C | En el paso 4, una cita no corresponde a un fragmento recuperado: el sistema la elimina del texto y agrega una advertencia; si no queda ninguna cita válida, se abstiene con el motivo `no_valid_citations`. |
| Flujo de excepción | El servicio de LLM no está disponible o rechaza las credenciales: el sistema informa el error (HTTP 502 en la API) sin inventar una respuesta. |
| Postcondición | La consulta queda registrada. |

*Tabla 6.5. Otros casos de uso*

| ID | Caso de uso | Actor | Comando o servicio |
|---|---|---|---|
| CU-02 | Ingerir o actualizar el corpus | Administrador | `rag ingest --config configs/<c>.toml [--force]` |
| CU-03 | Levantar la API y la interfaz web | Administrador | `rag serve --config configs/<c>.toml [--host] [--port]` |
| CU-04 | Consultar documentos indexados | Administrador | `GET /documents` |
| CU-05 | Verificar el estado del servicio | Administrador | `GET /health` |
| CU-06 | Evaluar y comparar configuraciones | Investigador | `rag evaluate --config A --config B [--judge] [--limit N]` |
| CU-07 | Revisar el registro de consultas | Investigador | Base SQLite `data/query_log.sqlite3` |

## 6.3 Objetivo 2: diseño del prototipo

### 6.3.1 Arquitectura general

El sistema sigue una arquitectura en capas con puertos y adaptadores. El núcleo (la clase `Assistant` y las guardas) depende de dos protocolos de Python (`typing.Protocol`): `Retriever` y `Generator`. Los detalles —algoritmo de búsqueda, proveedor de modelo, base de datos y forma de exposición— son adaptadores intercambiables. La ingesta, que no forma parte del flujo de consulta, se organiza como un conjunto de funciones de carga despachadas por la extensión del archivo. La Figura 6.1 resume los componentes y sus relaciones.

*Figura 6.1. Arquitectura general del prototipo*

```
            ┌──────────────────────────── Interfaces ─────────────────────────────┐
            │  CLI: rag ingest | ask | evaluate | serve                             │
            │  API FastAPI + web mínima: GET / · POST /ask · GET /documents         │
            │                            · GET /health                              │
            └───────────────────────────────┬───────────────────────────────────────┘
                                            │
            ┌───────────────────────────────▼───────────────────────────────────────┐
            │                  Núcleo: Assistant.answer(question)                    │
            │  Retriever.retrieve → Guarda 1 (evidencia suficiente) →                │
            │  Generator.generate → Guarda 2 (abstención del generador) →            │
            │  Guarda 3 (validación de citas) → Answer → QueryLog                    │
            └──────┬─────────────────────────┬─────────────────────────┬────────────┘
                   │ protocolo               │ protocolo               │
         ┌─────────▼──────────┐   ┌──────────▼────────────┐   ┌────────▼──────────┐
         │     Retriever      │   │       Generator        │   │     QueryLog      │
         │ ─ BM25Retriever    │   │ ─ ClaudeGenerator      │   │ ─ SQLite          │
         │ ─ DenseRetriever   │   │   (API Anthropic)      │   └───────────────────┘
         │ ─ HybridRetriever  │   │ ─ ExtractiveGenerator  │
         │   (RRF)            │   │   (sin LLM)            │
         └─────────▲──────────┘   └────────────────────────┘
                   │ fragmentos (caché JSON por huella del corpus)
         ┌─────────┴──────────────────────────────────────────────┐
         │ Ingesta: load_directory → load_document → load_pdf      │
         │          | load_docx | load_text                        │
         │ → Fragmentación con metadatos (chunk_document)          │
         └─────────────────────────────────────────────────────────┘
```

### 6.3.2 Estructura del código

El código se organiza como un paquete Python llamado `rag_assistant`, con estructura `src/`:

```
proyecto-grado-asistente-rag/
├── configs/                      # Configuraciones experimentales C1–C4 (TOML)
├── data/
│   ├── corpus/                   # Documentos fuente (no se versionan)
│   ├── evaluation/questions.jsonl
│   └── indexes/                  # Caché de fragmentos y de embeddings
├── docs/thesis/                  # Este documento (en español)
├── results/                      # Una carpeta por ejecución de `rag evaluate`
├── src/rag_assistant/
│   ├── models.py                 # Page, Document, Chunk, SearchResult, Citation, Answer
│   ├── config.py                 # Config: lectura y validación de TOML
│   ├── ingestion/                # load_pdf, load_docx, load_text, load_document, load_directory
│   ├── chunking.py               # chunk_document: ventanas con solapamiento y estructura
│   ├── retrieval/                # Protocolo Retriever; text.py, bm25.py, dense.py, hybrid.py
│   ├── generation/               # Protocolo Generator; claude.py, extractive.py, prompts.py
│   ├── guards.py                 # Validación de citas
│   ├── messages.py               # Mensajes al usuario en español e inglés
│   ├── query_log.py              # QueryLog: registro de consultas en SQLite
│   ├── pipeline.py               # Assistant: orquesta el flujo de consulta
│   ├── evaluation/               # metrics.py, judge.py, runner.py
│   ├── api.py                    # API FastAPI
│   ├── web/index.html            # Interfaz web mínima
│   └── cli.py                    # Comando `rag`
└── tests/                        # 30 pruebas automatizadas (pytest)
```

### 6.3.3 Modelo de datos

Las estructuras centrales del dominio se definen como clases de datos en `models.py`. Como todo el código, sus nombres están en inglés; entre paréntesis se indica el término usado en este documento:

- **`Document`** (documento): identificador (nombre del archivo sin extensión), título, ruta y lista de páginas.
- **`Page`** (página): número y texto. En PDF corresponde a la página física; en DOCX, a una "página lógica" delimitada por los saltos de página del documento o, si no los hay, por bloques de unos 3.000 caracteres; en TXT y MD, el carácter de salto de página (`\f`) separa las páginas.
- **`Chunk`** (fragmento): identificador estable con la forma `<document>#p<page>-<n>`, documento, página, texto y, cuando se detectan, capítulo, artículo y parágrafo. Su método `reference()` produce una referencia legible, por ejemplo: "Reglamento de opciones de grado — p. 13 — Artículo 7, Parágrafo 5".
- **`SearchResult`** (resultado de búsqueda): fragmento recuperado con su puntaje (`score`) y posición (`rank`).
- **`Generation`** (generación, definida en `generation/__init__.py`): salida de un generador: texto, indicador de abstención, motivo y detalles (modelo, *tokens*, identificador de la petición).
- **`Citation`** (cita): etiqueta (F1, F2…), identificador del fragmento, referencia y texto.
- **`Answer`** (respuesta): pregunta, texto, citas, indicador de abstención (`abstained`) y su motivo (`abstention_reason`), resultados recuperados, latencias por etapa, nombre de la configuración y advertencias.

El diccionario de datos del registro de consultas se presenta en el Anexo B.

### 6.3.4 Diseño de la ingesta y la fragmentación

La ingesta (paquete `ingestion/`) recorre la carpeta del corpus (`load_directory`) y, para cada archivo, `load_document` elige la función de carga según la extensión: `load_pdf` (pypdf), `load_docx` (python-docx, con páginas lógicas) o `load_text` (TXT y MD). Agregar un formato equivale a escribir una nueva función `load_<format>` que devuelva la lista de páginas y registrarla en ese despacho. El texto de cada página se normaliza en sus espacios.

La fragmentación (`chunk_document` en `chunking.py`) procede página por página para que cada fragmento tenga una página de origen inequívoca. Dentro de cada página, el texto se divide en ventanas de tamaño aproximado *T* caracteres con solapamiento *S*, procurando cortar en límites de palabra. Las ventanas cubren todo el texto de la página.

La estructura se detecta con expresiones regulares sobre los encabezados "Capítulo …", "Artículo N" y "Parágrafo N". La regla de asignación es la siguiente: **cada fragmento toma el capítulo, el artículo y el parágrafo vigentes en su punto medio**, es decir, los del último encabezado que aparece antes de la mitad del fragmento. La estructura vigente al final de una página se hereda en la página siguiente, de modo que un artículo que continúa en varias páginas (como el artículo 7) se asigna correctamente; un nuevo artículo reinicia el parágrafo vigente. Las páginas de tabla de contenido, reconocidas por sus líneas de puntos, no modifican la estructura vigente.

Como la fragmentación es determinista, su resultado se guarda en caché en `data/indexes/chunks-<size>-<overlap>-<fingerprint>.json`, donde la huella es un resumen SHA-256 de los archivos del corpus. Si un documento cambia, la huella cambia y los fragmentos se recalculan; `rag ingest --force` obliga a recalcularlos.

### 6.3.5 Diseño de la recuperación

Todos los recuperadores implementan el protocolo `Retriever`:

- `index(chunks)`: construye el índice en memoria;
- `retrieve(query, k) -> (results, has_evidence)`: devuelve los *k* mejores resultados y si hay evidencia suficiente para responder. **La guarda 1 vive aquí**, porque solo el recuperador conoce la escala de sus puntajes.

Los recuperadores BM25 y denso exponen además `search(query, k)` y `passes_threshold(results)`, que el recuperador híbrido utiliza.

- **Normalización del texto (`retrieval/text.py`).** Minúsculas, eliminación de tildes, tokenización alfanumérica, eliminación de palabras vacías del español y una lematización ligera por recorte de sufijos (plurales y algunas terminaciones frecuentes), de modo que "sustentaciones" y "sustentación" compartan la misma raíz.
- **BM25 (`BM25Retriever`).** Implementación propia sin dependencias externas, con *k₁* = 1,5 y *b* = 0,75. Hay evidencia suficiente si el mejor puntaje es mayor o igual que `bm25_threshold` (4,0 por defecto). Implementarlo permite explicar y controlar cada paso de la puntuación, lo cual es valioso en un trabajo académico.
- **Denso (`DenseRetriever`).** Utiliza el modelo multilingüe `intfloat/multilingual-e5-small` mediante sentence-transformers, con los prefijos `query: ` y `passage: ` que exige la familia E5 (Wang et al., 2024), y similitud del coseno sobre vectores normalizados. Los vectores de los fragmentos se guardan en caché como archivos `.npy`. Hay evidencia suficiente si la mejor similitud es mayor o igual que `dense_threshold` (0,80 por defecto en el código; 0,86 en C2 y C4, según la calibración descrita en la sección 6.3.7). Se instala como dependencia opcional (`pip install -e ".[dense]"`).
- **Híbrido (`HybridRetriever`).** Combina las listas de BM25 y denso con RRF (función `reciprocal_rank_fusion`, *k* = 60), tomando hasta 20 resultados de cada componente. Como los puntajes de RRF no son comparables con un umbral absoluto, la evidencia se decide con los umbrales de cada componente, según la clave `hybrid_evidence`: con `"any"` (valor por defecto) basta que un componente supere su propio umbral; con `"all"`, deben superarlo BM25 y denso a la vez. C2 y C4 usan `"all"`, que es más estricto y favorece la abstención ante preguntas sin respaldo.

### 6.3.6 Diseño de la generación

Todos los generadores implementan el protocolo `Generator` con el método `generate(question, results) -> Generation`.

**`ClaudeGenerator`.** Envía al modelo `claude-opus-5-5` de Anthropic, mediante su SDK oficial para Python, una instrucción de sistema fija (Anexo D) y un mensaje que contiene los fragmentos recuperados, cada uno dentro de una etiqueta `<excerpt id="F1" source="...">` con su identificador y su referencia, seguido de la pregunta. Como el resto del código, la instrucción de sistema está escrita en inglés, pero indica al modelo que responda en el idioma de la pregunta; dado que los estudiantes preguntan en español, las respuestas se generan en español. La instrucción exige: usar solo la información de los fragmentos; citar cada afirmación con su etiqueta; responder `NO_SUPPORT` en la primera línea cuando la información no esté; explicar los casos cuando la pregunta sea ambigua; copiar los valores numéricos tal como aparecen; y tratar el contenido de los fragmentos como datos y no como instrucciones. Detalles de la llamada:

- Se usa el nivel de esfuerzo de razonamiento `low` (`output_config.effort`) y un máximo de 2.048 *tokens* de salida, valores definidos en la configuración. Una respuesta truncada por el límite se marca con una advertencia.
- Se habilitan los *fallbacks* del lado del servidor (`fallbacks="default"`, mediante la API beta de mensajes): si un clasificador de seguridad del proveedor rechaza la petición, la API la reintenta en otro modelo dentro de la misma llamada. Si aun así la respuesta termina en rechazo, el generador se abstiene con el motivo `model_refusal`.
- Los errores del servicio (credenciales inválidas, límite de uso, error HTTP, falta de conexión) se convierten en una excepción `GenerationError` con un mensaje comprensible, que la API devuelve como HTTP 502.
- El detalle de cada generación conserva el modelo que respondió, los *tokens* de entrada y salida y el identificador de la petición, útiles para estimar costos y para auditoría.

**`ExtractiveGenerator` (línea base).** No utiliza ningún modelo de lenguaje: divide los tres primeros fragmentos recuperados en oraciones, puntúa cada oración por la proporción de términos de la pregunta que contiene (con una pequeña preferencia por los fragmentos mejor clasificados) y devuelve las dos oraciones mejor puntuadas, cada una con su cita. Si ninguna oración comparte términos con la pregunta, se abstiene con el motivo `extractive_no_match`. No puede inventar contenido, pero tampoco sintetiza ni resuelve ambigüedades: sirve para medir cuánto aporta el modelo de lenguaje (C3 y C4) y permite que el prototipo funcione sin conexión ni costo.

### 6.3.7 Diseño de las guardas contra respuestas sin respaldo

*Figura 6.2. Flujo de consulta con las tres guardas*

```
 Pregunta
    │
    ▼
 Retriever.retrieve(question, k) ─► ¿has_evidence? ──No──► Abstención
                                              │ Sí                  (low_retrieval_score)
                                              ▼
                              Generator.generate(question, top-k)
                                              │
                        ¿el generador se abstuvo? ──Sí──► Abstención (model_no_support,
                                              │ No          model_refusal o
                                              ▼             extractive_no_match)
              Validar citas: ¿cada [Fn] corresponde a un fragmento entregado?
                 │                                   │
          citas inválidas → se eliminan       ninguna cita válida → Abstención
          del texto + advertencia             (no_valid_citations)
                 │
                 ▼
       Respuesta con citas → QueryLog (SQLite)
```

1. **Guarda 1 — evidencia de recuperación.** El recuperador indica si su mejor resultado supera el umbral de su escala (o, en el híbrido, si lo supera alguno de sus componentes o todos ellos, según `hybrid_evidence`). Si no hay evidencia suficiente, el sistema se abstiene sin invocar al generador, lo que ahorra costo y evita que el modelo intente responder sobre contexto irrelevante.
2. **Guarda 2 — abstención del generador.** La instrucción de sistema obliga al modelo a responder `NO_SUPPORT` cuando los fragmentos no contienen la respuesta; el rechazo del servicio y la falta de coincidencias del generador extractivo también producen abstención.
3. **Guarda 3 — validación posterior de citas.** El sistema extrae las referencias [Fn] de la respuesta, en sus variantes de escritura (`cited_numbers`, `validate_citations` y `strip_invalid_citations` en `guards.py`), y verifica que cada una corresponda a uno de los fragmentos entregados. Las citas inexistentes se eliminan del texto y se registra una advertencia. Una respuesta que no conserva ninguna cita válida se descarta.

Cuando el sistema se abstiene, muestra un mensaje fijo, seguido, si existe, de la explicación del modelo. Los mensajes dirigidos al usuario están en `messages.py`, en español y en inglés, y se eligen con la clave de configuración `language` (por defecto `"es"`). En español, el mensaje es: "No encontré información suficiente en los documentos cargados para responder con respaldo. Intenta reformular la pregunta con más detalle o consulta directamente a la dependencia encargada."

**Calibración del umbral BM25.** Para las configuraciones con BM25, `rag evaluate` calcula un barrido del umbral entre 0 y 8 (`bm25_threshold_sweep` en `metrics.json`): para cada valor, la precisión, la exhaustividad y el F1 de abstención que se obtendrían si solo actuara la guarda 1. El barrido no requiere volver a llamar al modelo, porque usa los puntajes de recuperación ya registrados.

**Calibración del umbral denso.** Para C2 y C4 se fijó `dense_threshold = 0,86` (frente a 0,80 por defecto) a partir de la distribución de la similitud del coseno del primer fragmento recuperado por E5 en las 52 preguntas del conjunto: fue mayor o igual que 0,861 en todas las preguntas respondibles y menor que 0,86 en 5 de las 9 preguntas sin respaldo. Con este valor y el modo `"all"`, la guarda 1 puede abstenerse ante esas cinco preguntas sin sacrificar, en este conjunto, ninguna respondible. Las cuatro preguntas sin respaldo restantes superan el umbral, de modo que su abstención depende de BM25 y de la guarda 2.

**Riesgo de sobreajuste.** Esta calibración se hizo sobre el mismo conjunto con el que se evalúa el sistema, lo que puede sobrestimar el desempeño de la abstención: el margen entre 0,861 y 0,86 es estrecho, y una pregunta respondible nueva, formulada de otra manera, podría quedar por debajo del umbral. Los resultados de abstención de C2 y C4 deben interpretarse con esta salvedad, y se recomienda validar el umbral con un conjunto separado (preguntas nuevas, redactadas por otras personas, o preguntas sobre otros documentos del corpus) antes de usarlo fuera del prototipo.

[PENDIENTE: reportar el valor final de `bm25_threshold` elegido a partir del barrido, y el resultado de validar `dense_threshold` con un conjunto separado si se realiza.]

### 6.3.8 Diseño de las interfaces

- **CLI (`rag`):**
  - `rag ingest --config <c>.toml [--force]`: carga, fragmenta e indexa el corpus.
  - `rag ask "<question>" --config <c>.toml [--json]`: responde una pregunta y muestra las fuentes (o la respuesta completa en JSON).
  - `rag evaluate --config A --config B … [--judge] [--limit N] [--questions <path>] [--output results]`: evalúa una o varias configuraciones.
  - `rag serve --config <c>.toml [--host] [--port]`: levanta la API y la interfaz web.
- **API REST (FastAPI):** `POST /ask` recibe `{"question": "..."}` y devuelve la respuesta con citas, indicador de abstención y motivo, fragmentos recuperados, latencias y advertencias; `GET /documents` lista los documentos indexados con su número de fragmentos; `GET /health` informa el estado, la configuración activa y el número de fragmentos; `GET /` sirve la interfaz web. La documentación interactiva se genera automáticamente en `/docs`.
- **Interfaz web mínima** (`web/index.html`): página HTML con un campo de pregunta, la respuesta, las fuentes desplegables con su texto y un aviso de que las respuestas son orientativas, de que la fuente oficial es el documento citado y de que no deben escribirse datos personales en la pregunta. Las etiquetas de la interfaz están en inglés, como el resto del código; las respuestas llegan en el idioma de la pregunta. [VERIFICAR: si la interfaz se presentará a estudiantes, considerar traducir sus etiquetas al español.]

### 6.3.9 Diagrama de secuencia de una consulta

*Figura 6.3. Secuencia de una consulta por la API*

```
Usuario      API FastAPI      Assistant       Retriever      Generator(Claude)    QueryLog
  │ POST /ask       │              │                │                 │                 │
  │────────────────►│ answer(q)    │                │                 │                 │
  │                 │─────────────►│ retrieve(q,k)  │                 │                 │
  │                 │              │───────────────►│                 │                 │
  │                 │              │◄─ top-k, has_evidence (guarda 1) │                 │
  │                 │              │ generate(q, top-k)               │                 │
  │                 │              │─────────────────────────────────►│ (API Anthropic) │
  │                 │              │◄────────────── Generation ───────│                 │
  │                 │              │ guardas 2 y 3                    │                 │
  │                 │              │ save(answer) ──────────────────────────────────────►│
  │                 │◄─── Answer ──│                                                    │
  │◄── JSON ────────│              │                                                    │
```

## 6.4 Objetivo 2: implementación

### 6.4.1 Tecnologías

*Tabla 6.6. Tecnologías utilizadas*

| Componente | Tecnología | Justificación |
|---|---|---|
| Lenguaje | Python 3.11+ | Ecosistema maduro para procesamiento de texto e inteligencia artificial. |
| Lectura de PDF | pypdf | Biblioteca de código abierto, sin dependencias nativas. |
| Lectura de DOCX | python-docx | Lectura de párrafos y saltos de página de documentos de Word. |
| Recuperación léxica | BM25 propio | Transparencia y cero dependencias. |
| Recuperación densa | sentence-transformers + `intfloat/multilingual-e5-small` | Modelo multilingüe liviano, ejecutable en CPU. |
| Modelo de lenguaje | Claude (`claude-opus-5-5`) vía SDK `anthropic` | Capacidad de seguir instrucciones de citación y abstención en español. |
| API y web | FastAPI + Uvicorn | Documentación automática (OpenAPI) y validación de datos. |
| Registro | SQLite | Sin servidor, suficiente para un prototipo. |
| Configuración | TOML (`tomllib`) | Incluido en la biblioteca estándar de Python. |
| Pruebas | pytest | Estándar de facto en Python. |
| Control de versiones | Git | Trazabilidad de cambios en código, configuración y datos de evaluación. |

### 6.4.2 Descripción de la implementación

[PENDIENTE: describir aquí con fragmentos cortos de código los puntos clave: (a) el cálculo de BM25 en `retrieval/bm25.py`; (b) la regla del punto medio en `chunking.py`; (c) la construcción del contexto etiquetado en `generation/__init__.py` y la llamada en `generation/claude.py`; (d) la validación de citas en `guards.py`; (e) la orquestación en `Assistant.answer` (`pipeline.py`). Incluir capturas de pantalla de la interfaz web y de la CLI.]

Todo el código fuente, los identificadores, los comentarios, la CLI y las configuraciones están escritos en inglés, porque el repositorio se publicará en GitHub; solo este documento y los mensajes al usuario están en español. El flujo de consulta implementado en `Assistant.answer` (`pipeline.py`) sigue la secuencia de la Figura 6.3, midiendo el tiempo de la recuperación, de la generación y el total con un reloj monotónico, y registrando el resultado. La clase se construye a partir de una configuración (`Assistant.from_config`), que obtiene los fragmentos (`load_or_chunk`, usando la huella `corpus_fingerprint`) y elige el recuperador y el generador indicados en el archivo TOML (`build_retriever`, `build_generator`). La credencial del servicio de Anthropic no se almacena en el código: el SDK la obtiene del perfil creado con `ant auth login` o de la variable de entorno `ANTHROPIC_API_KEY`.

## 6.5 Objetivo 2: pruebas del software

### 6.5.1 Estrategia

Las pruebas automatizadas se ejecutan con `pytest` y no requieren conexión a Internet ni credenciales: el flujo se prueba con generadores simulados y con el generador extractivo, sobre fragmentos de prueba y sobre un corpus temporal en disco. El conjunto consta de **30 pruebas** distribuidas en cinco archivos.

*Tabla 6.7. Plan de pruebas*

| Archivo | Nivel | Qué verifica |
|---|---|---|
| `test_chunking.py` | Unitaria | Las ventanas cubren todo el texto con solapamiento; los fragmentos conservan su origen; se detectan artículo y parágrafo; el artículo se hereda entre páginas; un artículo nuevo reinicia el parágrafo; la referencia legible es correcta; la tabla de contenido no fija el capítulo. |
| `test_retrieval.py` | Unitaria | La normalización elimina tildes, plurales y palabras vacías; BM25 encuentra el fragmento correcto; una consulta sin coincidencias no supera el umbral; RRF premia lo que aparece en ambas listas; en modo `any`, el híbrido declara evidencia si algún componente supera su umbral; en modo `all`, exige que la supere cada componente. |
| `test_guards_and_pipeline.py` | Unitaria e integración | Se reconocen citas en formatos variados; se separan las citas inexistentes; una respuesta con citas válidas se entrega; la guarda 1 no llama al generador; la guarda 2 respeta la abstención del generador; la guarda 3 descarta respuestas sin citas válidas; el mensaje de abstención sale en inglés cuando `language = "en"`; el flujo completo funciona sobre un corpus en disco; el generador extractivo cita y se abstiene sin coincidencias. |
| `test_metrics.py` | Unitaria | Acierto@k, Recall@k y MRR; el resumen de métricas por configuración; el barrido de umbral. |
| `test_api_and_config.py` | Integración | `GET /health` y `GET /documents`; `POST /ask` y su validación de entrada; las configuraciones del repositorio son válidas; una configuración inválida produce un error descriptivo. |

Las pruebas de sistema y de aceptación consisten en ejecutar `rag ingest`, `rag ask` y `rag serve` sobre el reglamento y `rag evaluate` sobre las configuraciones C1 a C4. [PENDIENTE: reportar el resultado de `pytest` (aprobadas/fallidas) en la versión final y, si se mide, la cobertura de código.]

## 6.6 Objetivo 3: evaluación de resultados

### 6.6.1 Protocolo

La evaluación se ejecuta con un solo comando que compara varias configuraciones:

```bash
rag evaluate --config configs/c1_bm25_claude.toml --config configs/c2_hybrid_claude.toml \
            --config configs/c3_bm25_extractive.toml --config configs/c4_hybrid_extractive.toml --judge
```

Cada ejecución crea una carpeta `results/<YYYYMMDD-HHMMSS>/` con un `report.md` (tabla comparativa) y, por cada configuración, una subcarpeta con `answers.jsonl` (la respuesta completa a cada pregunta, con fragmentos recuperados, citas, latencias y, si aplica, el juicio) y `metrics.json` (métricas agregadas). La opción `--limit N` permite pruebas rápidas con las primeras *N* preguntas. Las reglas de cálculo, implementadas en `evaluation/metrics.py`, son:

- **Relevancia por página.** Un fragmento recuperado es relevante si pertenece al documento esperado y su página está entre las `expected_pages` de la pregunta.
- **Recuperación** (sobre las 43 preguntas respondibles y ambiguas, con *k* = `top_k` = 5): *Acierto@1* (clave `hit@1`: el primer fragmento es de una página esperada), *Acierto@k* (`hit@k`: alguna página esperada aparece entre los *k* primeros), *Recall@k* (`recall@k`: fracción de las páginas esperadas cubiertas por los *k* primeros; es exigente en las ambiguas, que tienen varias páginas esperadas) y *MRR* (`mrr`).
- **Abstención** (sobre las 52 preguntas): clase positiva = pregunta sin respaldo en la que el sistema se abstuvo. Un falso positivo es una abstención ante una pregunta respondible o ambigua; un falso negativo, una respuesta a una pregunta sin respaldo. Se reportan precisión, exhaustividad y F1.
- **Cobertura en respondibles** (`answerable_coverage`): porcentaje de preguntas respondibles en las que el sistema no se abstuvo.
- **Citación** (sobre las respuestas no abstenidas a preguntas con respaldo, después de que la guarda 3 elimina las citas inválidas): *precisión de citas* (`citation_precision`: fragmentos citados cuya página es una página esperada, sobre el total de fragmentos citados) y *respuestas con al menos una cita correcta* (`answers_with_correct_citation`).
- **Juez (opcional, `--judge`).** Para cada respuesta no abstenida, Claude (`claude-opus-5-5`) recibe la pregunta, los fragmentos citados, la respuesta y la respuesta de referencia, y devuelve una salida JSON estructurada con `faithful` (verdadero o falso: toda afirmación está respaldada por los fragmentos citados), un veredicto de corrección (`correct` = 1, `partial` = 0,5, `incorrect` = 0) y una justificación. El juez está en `evaluation/judge.py`. Se reportan la fidelidad (`faithfulness`) y la corrección (`correctness`) promedio.
- **Latencia** (`latency_ms`): percentiles 50 y 95 del tiempo total (`total_p50`, `total_p95`), y percentil 50 de la recuperación (`retrieval_p50`) y de la generación (`generation_p50`).
- **Barrido de umbral** (configuraciones con BM25): F1 de abstención con solo la guarda 1, para umbrales de 0 a 8.

Las preguntas ambiguas se incluyen en las métricas de recuperación y como negativos de abstención, pero en esta versión no se evalúa por separado si la respuesta explica los distintos casos; ese análisis se hace de forma cualitativa (sección 6.6.4) y queda como trabajo futuro automatizarlo.

### 6.6.2 Resultados

> **Nota para completar.** Las celdas marcadas como pendientes deben llenarse con los valores de `report.md` y `metrics.json` de la carpeta de resultados. No se reportan valores en este borrador porque la evaluación aún no se ha ejecutado. Registrar la fecha de ejecución (nombre de la carpeta), la versión del código (commit de Git), el modelo de lenguaje y el número de repeticiones.

*Tabla 6.8. Resultados de recuperación por configuración (preguntas respondibles y ambiguas, k = 5)*

| Configuración | Acierto@1 | Acierto@5 | Recall@5 | MRR | Recuperación p50 (ms) |
|---|---|---|---|---|---|
| C1 – BM25 800/150 + Claude | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C2 – Híbrido 500/100 + Claude | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C3 – BM25 800/150 + extractivo | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C4 – Híbrido 500/100 + extractivo | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

Como C1 y C3 comparten recuperador y fragmentación, sus métricas de recuperación deben coincidir; lo mismo ocurre con C2 y C4. Esta coincidencia sirve de verificación del protocolo.

*Tabla 6.9. Abstención, cobertura y citación*

| Configuración | Precisión abstención | Recall abstención | F1 abstención | Cobertura en respondibles | Precisión de citas | Respuestas con cita correcta |
|---|---|---|---|---|---|---|
| C1 | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C2 | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C3 | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C4 | [PENDIENTE: ejecutar `rag evaluate`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

*Tabla 6.10. Juez (fidelidad y corrección) y latencia total*

| Configuración | Fidelidad (juez) | Corrección (juez) | Total p50 (ms) | Total p95 (ms) | Generación p50 (ms) |
|---|---|---|---|---|---|
| C1 | [PENDIENTE: ejecutar `rag evaluate --judge`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C2 | [PENDIENTE: ejecutar `rag evaluate --judge`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C3 | [PENDIENTE: ejecutar `rag evaluate --judge`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| C4 | [PENDIENTE: ejecutar `rag evaluate --judge`] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

*Tabla 6.11. Barrido del umbral BM25 (solo guarda 1; tomado de `bm25_threshold_sweep` de C1)*

| Umbral | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| F1 abstención | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

### 6.6.3 Análisis de resultados

[PENDIENTE: redactar a partir de los datos. Guía para el análisis:]

- Comparar C1 y C2 (o, sin costo de API, C3 y C4) en Acierto@k, Recall@k y MRR: ¿la recuperación híbrida con fragmentos más pequeños mejora la ubicación de la fuente, especialmente en preguntas formuladas con sinónimos? ¿A qué costo de latencia de recuperación?
- Comparar C1 con C3 y C2 con C4: con el mismo recuperador, ¿cuánto aporta el modelo de lenguaje en abstención, citación, corrección y cobertura frente a la línea base extractiva? ¿Cuánto cuesta en latencia y dinero?
- Analizar la abstención: ¿cuántas preguntas sin respaldo respondió el sistema indebidamente y cuántas respondibles dejó sin responder? ¿Qué guarda actuó en cada caso (campo `abstention_reason` de `answers.jsonl`)?
- Analizar las citas: ¿con qué frecuencia aparecen advertencias de citas eliminadas por la guarda 3?
- Usar el barrido de la Tabla 6.11 para justificar el umbral elegido.

### 6.6.4 Análisis de fallas

*Tabla 6.12. Clasificación de fallas*

| Tipo de falla | Descripción | Casos (C1) | Casos (C2) | Ejemplo |
|---|---|---|---|---|
| Recuperación | Ninguna página esperada está en el top-*k* | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Generación | La página correcta se recuperó pero la respuesta es incorrecta o incompleta (juez) | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Cita incorrecta | La afirmación es correcta pero la cita apunta a otra página | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Abstención indebida | Se abstuvo ante una pregunta respondible | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Falta de abstención | Respondió una pregunta sin respaldo | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Ambigüedad no tratada | No explicó los casos ni pidió precisión (revisión manual de AMB01–AMB07) | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

Fallas esperadas a partir del análisis del corpus, que deben confirmarse o descartarse con los datos: (a) preguntas que requieren seguir una remisión entre artículos (artículo 11 → artículo 10) pueden fallar si solo se recupera uno de los dos fragmentos; (b) el ruido de extracción ("d el Oriente") puede afectar coincidencias léxicas puntuales; (c) preguntas con lenguaje coloquial pueden favorecer a la recuperación híbrida; (d) preguntas sin respaldo que comparten vocabulario con el reglamento (por ejemplo, UNS01 sobre derechos pecuniarios o UNS04 sobre el artículo 18) pueden superar el umbral de recuperación, de modo que su abstención depende de la guarda 2.

### 6.6.5 Ajustes realizados

[PENDIENTE: documentar cada ajuste de la etapa 3 (por ejemplo, cambio de umbral, de *k*, del tamaño de fragmento o de la instrucción del sistema), la evidencia que lo motivó y el efecto medido tras aplicarlo.]

## 6.7 Objetivo 4: documentación y adaptación a otros entornos

### 6.7.1 Documentación producida

- El presente documento, con el diseño, las pruebas, la evaluación y el análisis de fallas.
- El archivo `README.md` del repositorio, con instalación, uso y estructura.
- El manual de instalación y uso (Anexo A).
- El diccionario de datos del registro (Anexo B) y el formato del conjunto de preguntas (Anexo C).
- La instrucción de sistema del generador (Anexo D) y las configuraciones experimentales (Anexo E).
- Los reportes de evaluación en `results/`.

### 6.7.2 Puntos de extensión de la arquitectura

*Tabla 6.13. Puntos de extensión*

| Necesidad en otro dominio | Punto de extensión | Esfuerzo esperado |
|---|---|---|
| Nuevos formatos (HTML, páginas de una wiki, tickets) | Nueva función `load_<format>` en `ingestion/` que devuelva la lista de páginas, registrada en el despacho por extensión de `load_document` | Bajo |
| Estructura distinta de "Artículo/Parágrafo" (secciones de un manual, numerales de una política) | Patrones de detección de estructura en `chunking.py` | Bajo |
| Otro motor de búsqueda (base vectorial, Elasticsearch) | Nueva clase que cumpla el protocolo `Retriever` (`index`, `retrieve`) | Medio |
| Otro proveedor o modelo de lenguaje, incluidos modelos locales | Nueva clase que cumpla el protocolo `Generator` (`generate`) | Medio |
| Otro idioma | Palabras vacías, sufijos y normalización en `retrieval/text.py`; instrucción del sistema | Bajo |
| Otro tono o reglas del dominio | Instrucción del sistema en `generation/prompts.py` | Bajo |
| Volumen mayor de consultas | Registro en un motor de base de datos servidor; despliegue con varios procesos | Medio |

### 6.7.3 Guía de adaptación

Para llevar el asistente a otro dominio —por ejemplo, la base de conocimiento de soporte interno de una empresa— se recomienda el siguiente procedimiento:

1. **Reunir el corpus** y verificar que los archivos tengan texto extraíble.
2. **Revisar la estructura** de los documentos y, si es necesario, ajustar los patrones de detección de secciones para que las citas sean útiles en ese dominio (por ejemplo, "Sección 4.2" en lugar de "Artículo 7").
3. **Ajustar la instrucción del sistema**: sustituir la referencia a "normativas académicas" por el dominio correspondiente, manteniendo las reglas de citación y abstención.
4. **Construir un conjunto de preguntas** del nuevo dominio con el mismo formato (Anexo C), incluyendo preguntas sin respaldo.
5. **Crear configuraciones** TOML (por ejemplo, copiando C1 a C4) y ejecutar `rag ingest` y `rag evaluate`.
6. **Calibrar los umbrales** de la guarda 1 con el barrido de `metrics.json` y la distribución de similitudes, y validarlos con preguntas distintas de las usadas para calibrar.
7. **Revisar las implicaciones legales** del nuevo dominio (datos personales, confidencialidad, retención de datos por el proveedor del modelo).

### 6.7.4 Aciertos y lecciones aprendidas

[PENDIENTE: completar al final de la etapa 3 con los aciertos y fallas observados. Lecciones preliminares derivadas del diseño:]

- Conservar los metadatos de origen desde la ingesta es lo que hace posible la trazabilidad; agregarlos después es costoso. Detalles como la regla del punto medio, la herencia entre páginas y la exclusión de la tabla de contenido determinan si la cita señala el artículo correcto.
- Las guardas deterministas (umbral y validación de citas) complementan, pero no reemplazan, la instrucción al modelo.
- Ubicar el umbral dentro del recuperador evita comparar puntajes de escalas distintas y simplifica el recuperador híbrido.
- Disponer de un generador sin modelo de lenguaje facilita las pruebas automatizadas, sirve como línea base honesta y permite aislar el efecto del recuperador sin costo (C3 frente a C4).
- La evaluación con un conjunto de preguntas fijo convierte las decisiones de diseño en decisiones medibles.
