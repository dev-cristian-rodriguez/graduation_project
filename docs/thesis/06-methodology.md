# 5. Metodología

## 5.1 Tipo y enfoque de investigación

El proyecto corresponde a una **investigación aplicada**, en los términos del parágrafo 1 del artículo 7 del Reglamento de opciones de grado, pues busca resolver una necesidad puntual de una población específica —la consulta de normativa académica por parte de los estudiantes de la ETO— mediante la creación y sistematización de información y de un artefacto tecnológico.

El enfoque es **cuantitativo**, con un **diseño experimental comparativo** sobre el artefacto (Hernández Sampieri & Mendoza Torres, 2018): se manipulan deliberadamente las configuraciones del sistema (variable independiente) y se miden sus efectos sobre indicadores de calidad y desempeño (variables dependientes), manteniendo constantes el corpus y el conjunto de preguntas. Dado que no se trabaja con sujetos humanos asignados aleatoriamente sino con un conjunto fijo de casos de prueba aplicados a todas las configuraciones, el diseño puede caracterizarse como de medidas repetidas sobre los mismos casos.

## 5.2 Población, muestra y corpus

- **Población beneficiaria:** estudiantes del programa de Ingeniería de Software de la ETO que se encuentran en la etapa de opción de grado, y por extensión docentes y coordinadores que atienden sus consultas. [VERIFICAR: número aproximado de estudiantes por cohorte, si se dispone del dato.]
- **Corpus documental:** el Reglamento de opciones de grado de la ETO (32 páginas, 7 capítulos, artículos 1 a 28). El corpus puede ampliarse con otros documentos institucionales de carácter público para la comunidad académica, como el reglamento estudiantil o guías de trámites, siempre que se registre su fuente y versión.
- **Muestra de casos de prueba:** un conjunto construido intencionalmente de 52 preguntas: 36 respondibles (con página y artículo esperados), 7 ambiguas (cuya respuesta depende de la modalidad y que tienen varias páginas esperadas) y 9 sin respaldo en el corpus. El muestreo es intencional (no probabilístico) y busca cubrir las distintas modalidades de grado, tipos de dato (porcentajes, notas, tiempos, actores responsables, requisitos documentales) y dificultades (sinónimos, remisiones entre artículos, excepciones, temas de otros reglamentos y artículos inexistentes).

## 5.3 Variables

**Variable independiente: configuración del sistema.** Se definen cuatro configuraciones, almacenadas en `configs/` como archivos TOML con las secciones `[chunking]`, `[retrieval]`, `[generation]` y `[paths]` (Anexo E):

| Configuración | Archivo | Recuperación | Fragmento (caracteres) | Solapamiento | Generador |
|---|---|---|---|---|---|
| C1 | `c1_bm25_claude.toml` | BM25 (léxica), umbral 4,0 | 800 | 150 | Claude (LLM) |
| C2 | `c2_hybrid_claude.toml` | Híbrida BM25 + densa (RRF, k = 60), evidencia en ambos componentes | 500 | 100 | Claude (LLM) |
| C3 | `c3_bm25_extractive.toml` | BM25 (léxica), umbral 4,0 | 800 | 150 | Extractivo (sin LLM) |
| C4 | `c4_hybrid_extractive.toml` | Híbrida, igual que C2 | 500 | 100 | Extractivo (sin LLM) |

El diseño es factorial 2 × 2: recuperador y fragmentación (BM25 800/150 frente a híbrido 500/100) por generador (Claude frente a extractivo). La comparación C1 frente a C2 aísla el efecto de la recuperación y del tamaño de fragmento con el modelo de lenguaje; C3 frente a C4 aísla ese mismo efecto **sin costo de API**; y C1 frente a C3 (o C2 frente a C4) aísla el aporte del modelo de lenguaje frente a la línea base extractiva con el mismo recuperador.

**Variables dependientes e indicadores** (relevancia definida por página; *k* = 5):

| Dimensión | Indicador | Definición |
|---|---|---|
| Recuperación | Acierto@1 y Acierto@k | Proporción de preguntas respondibles y ambiguas en las que una página esperada aparece en la primera posición o entre las *k* primeras. |
| Recuperación | Recall@k | Fracción promedio de las páginas esperadas cubiertas por los *k* primeros fragmentos. |
| Recuperación | MRR | Promedio de 1/posición del primer fragmento de una página esperada (0 si no aparece). |
| Abstención | Precisión, exhaustividad y F1 | Clase positiva: pregunta sin respaldo en la que el sistema se abstuvo; falso positivo: abstención ante una respondible o ambigua. |
| Cobertura | Cobertura en respondibles | Porcentaje de preguntas respondibles en las que el sistema no se abstuvo. |
| Trazabilidad | Precisión de citas | Fragmentos citados cuya página es esperada, sobre el total de fragmentos citados (tras eliminar las citas inválidas). |
| Trazabilidad | Respuestas con cita correcta | Porcentaje de respuestas no abstenidas con al menos una cita a una página esperada. |
| Fidelidad y corrección | Juez LLM (opcional) | Fidelidad: proporción de respuestas cuyas afirmaciones están respaldadas por los fragmentos citados. Corrección: promedio de correcta = 1, parcial = 0,5, incorrecta = 0 frente a la respuesta de referencia. |
| Eficiencia | Latencia | Percentiles 50 y 95 del tiempo total; percentil 50 de la recuperación y de la generación, en milisegundos. |

## 5.4 Técnicas e instrumentos de recolección de información

1. **Revisión documental:** lectura y análisis del Reglamento de opciones de grado y de la literatura científica sobre RAG, recuperación de información y evaluación.
2. **Construcción del conjunto de evaluación:** archivo `data/evaluation/questions.jsonl`, en el que cada línea registra la pregunta, su tipo, el documento, las páginas y el artículo esperados y la respuesta de referencia (formato en el Anexo C).
3. **Registro automático de consultas:** base de datos SQLite en la que el sistema almacena cada consulta con sus fragmentos, respuesta, citas, latencias y configuración (diccionario de datos en el Anexo B).
4. **Módulo de evaluación:** comando `rag evaluate`, que ejecuta todas las preguntas sobre una o varias configuraciones y escribe, en una carpeta `results/<YYYYMMDD-HHMMSS>/`, un reporte comparativo (`report.md`) y, por configuración, las respuestas (`answers.jsonl`) y las métricas (`metrics.json`).
5. **Juez automático (opcional):** con la opción `--judge`, un modelo de lenguaje valora la fidelidad y la corrección de cada respuesta con una rúbrica fija y salida estructurada.
6. **Revisión manual de una muestra:** el investigador revisa cualitativamente las respuestas incorrectas o dudosas, y todas las respuestas a preguntas ambiguas, para clasificar los tipos de falla (error de recuperación, error de generación, cita incorrecta, abstención indebida, falta de abstención, ambigüedad no tratada).
7. **Encuesta de percepción (opcional):** si el tiempo lo permite, un pequeño grupo de estudiantes utiliza la interfaz web y responde un cuestionario breve de utilidad y confianza. [VERIFICAR con el director si se incluye; en tal caso, se requiere consentimiento informado y anonimización conforme a la Ley 1581 de 2012.]

## 5.5 Metodología de desarrollo de software

El prototipo se construye con un modelo **iterativo e incremental** (Sommerville, 2016), adecuado para un proyecto con requisitos que se refinan a medida que la evaluación revela fallas. Cada iteración produce una versión ejecutable del sistema, con pruebas automatizadas (pytest) que se ejecutan antes de integrar cambios, y control de versiones con Git. Las cuatro etapas de la propuesta se convierten en las fases del proyecto:

| Etapa | Nombre | Actividades principales | Entregables |
|---|---|---|---|
| 1 | Organización | Revisión de literatura; selección de documentos; construcción del conjunto de preguntas; ajuste del formato con el director y el Comité de Investigaciones; especificación de requisitos. | Anteproyecto; corpus; `questions.jsonl` v1; documento de requisitos. |
| 2 | Prototipo funcional | Implementación de ingesta, fragmentación, índices, generadores, guardas, registro, API, CLI e interfaz web; pruebas unitarias e integración. | Prototipo v1 con flujo completo de consulta con citas y abstención. |
| 3 | Pruebas y ajustes | Ejecución de `rag evaluate` sobre las configuraciones; análisis de fallas; ajustes (tamaño de fragmentos, *k*, umbral, instrucciones del modelo); nueva ejecución. | Reportes de evaluación; prototipo v2; análisis de errores. |
| 4 | Cierre | Redacción final del documento; manual de instalación; guía de adaptación a otros dominios; preparación de la demostración y la sustentación. | Informe final; código; presentación. |

## 5.6 Procedimiento experimental

1. Ingerir el corpus con cada configuración (`rag ingest --config configs/<c>.toml`); los fragmentos quedan en caché identificados por la huella del corpus, lo que garantiza que todas las ejecuciones usan los mismos documentos.
2. Verificar que el conjunto de preguntas y el corpus no se modifiquen durante la medición (se registra el commit de Git).
3. Ejecutar `rag evaluate` con las cuatro configuraciones en una sola llamada (`--config` repetido) y, para C1 y C2, con la opción `--judge`.
4. Repetir la ejecución de las configuraciones con modelo de lenguaje al menos dos veces para estimar la variabilidad de la generación y de la latencia de red, y reportar el promedio.
5. Calibrar los umbrales de la guarda 1: para BM25, con el barrido de umbrales de 0 a 8 que reporta `metrics.json`; para el recuperador denso, con la distribución de la similitud del primer resultado (sección 6.3.7). Dado que la calibración usa el mismo conjunto de evaluación, existe riesgo de sobreajuste; se recomienda validar los umbrales con un conjunto de preguntas separado.
6. Consolidar los resultados en las tablas del capítulo 6 y analizar los casos de falla.
7. Realizar ajustes justificados en el análisis y repetir la medición, conservando la carpeta de resultados de cada ronda para su trazabilidad.

## 5.7 Técnicas de análisis

Se emplea estadística descriptiva (proporciones, medias y percentiles) para comparar las configuraciones. Dado el tamaño de la muestra de preguntas (52), las diferencias pequeñas entre configuraciones deben interpretarse con cautela; cuando sea pertinente, se reporta el número de preguntas que cambian de acierto a fallo entre configuraciones, lo que permite un análisis pareado (por ejemplo, una prueba de McNemar sobre aciertos de recuperación) [VERIFICAR con el director si se exige prueba de significancia]. El análisis cualitativo de fallas complementa los indicadores.

## 5.8 Consideraciones éticas

- No se recolectan datos personales de usuarios; el registro de consultas es anónimo.
- Se informa al usuario que las respuestas son orientativas y que la fuente oficial es el documento citado.
- Las credenciales del servicio del modelo de lenguaje se gestionan mediante variables de entorno o el perfil de autenticación del proveedor, nunca en el código fuente.
- Si se realiza la encuesta opcional, se obtiene consentimiento informado y se anonimizan las respuestas.
