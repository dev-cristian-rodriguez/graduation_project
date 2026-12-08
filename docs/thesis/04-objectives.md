# 3. Objetivos, alcance y limitaciones

## 3.1 Objetivo general

Desarrollar y evaluar un prototipo de asistente basado en Generación Aumentada por Recuperación (RAG), con trazabilidad de fuentes y control de respuestas cuando falte información, aplicado a la consulta de normativas y procedimientos académicos de la Corporación Escuela Tecnológica del Oriente, sobre una arquitectura modular adaptable a otros contextos.

## 3.2 Objetivos específicos

1. **Preparar los datos de prueba:** reunir y organizar un conjunto inicial de documentos académicos y normativos, y construir un conjunto de preguntas de evaluación que incluya casos respondibles a partir de los documentos, casos ambiguos y casos sin respaldo en el corpus, con su fuente esperada.
2. **Construir el prototipo:** implementar el flujo de carga de documentos, división en fragmentos con datos de origen, búsqueda de contexto, generación de respuestas con citas, control de respuestas sin respaldo y registro de consultas.
3. **Evaluar los resultados:** medir la calidad de la recuperación de información, la fidelidad de las respuestas a los documentos, el comportamiento ante preguntas sin respaldo y el tiempo de respuesta, comparando al menos dos configuraciones del sistema.
4. **Documentar el trabajo:** registrar el diseño, las pruebas realizadas, los aciertos y fallas encontrados, y la forma de adaptar la arquitectura a otros entornos.

## 3.3 Alcance

El proyecto comprende:

- Un prototipo funcional de software (no un producto en producción) compuesto por: módulo de ingesta para documentos PDF, DOCX, TXT y Markdown; módulo de fragmentación con metadatos de origen (documento, página, capítulo, artículo y parágrafo); índices de recuperación léxica (BM25), densa (opcional) e híbrida; generadores de respuesta (con modelo de lenguaje y extractivo sin modelo); guardas contra respuestas sin respaldo; registro de consultas; interfaz de programación (API REST), interfaz web mínima e interfaz de línea de comandos.
- Un corpus inicial conformado por el Reglamento de opciones de grado de la ETO, ampliable con otros documentos institucionales que el estudiante reúna y que tengan carácter público dentro de la institución (por ejemplo, el reglamento estudiantil o guías de trámites).
- Un conjunto de 52 preguntas de evaluación (36 respondibles, 7 ambiguas y 9 sin respaldo) con sus respuestas de referencia y páginas esperadas.
- Un módulo de evaluación automatizada que compara cuatro configuraciones y genera un reporte comparativo en Markdown y el detalle por pregunta y las métricas en JSON.
- La documentación técnica y de adaptación de la arquitectura a otros dominios.

## 3.4 Limitaciones

- **Corpus acotado.** La evaluación principal se realiza sobre un documento normativo de 32 páginas; los resultados no se generalizan automáticamente a colecciones grandes o heterogéneas.
- **Calidad del texto de origen.** La extracción de texto depende de que los PDF contengan texto digital. Los documentos escaneados requerirían reconocimiento óptico de caracteres (OCR), que queda fuera del alcance.
- **Dependencia de un servicio externo.** El generador principal utiliza un modelo de lenguaje accesible mediante API (Claude, de Anthropic), lo que implica costo por uso, necesidad de conexión y envío del texto de la pregunta y de los fragmentos recuperados al proveedor. Para mitigar esta limitación se incluye un generador extractivo local como línea base.
- **No se ofrece asesoría jurídica.** El asistente es una herramienta de consulta que remite al texto oficial; no reemplaza la interpretación de la Institución ni del Comité de Investigaciones, que según el artículo 27 del reglamento es potestad del Consejo Académico en los casos no contemplados.
- **Vigencia documental.** El sistema responde con base en los documentos cargados; si estos se modifican, es necesario volver a ejecutar la ingesta.
- **Evaluación con usuarios.** La evaluación es principalmente automática sobre un conjunto de preguntas construido por el investigador. Una evaluación de usabilidad con estudiantes queda planteada como actividad opcional y como recomendación para trabajos futuros.
