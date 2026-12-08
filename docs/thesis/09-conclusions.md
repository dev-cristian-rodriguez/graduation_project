# 8. Conclusiones y recomendaciones

## 8.1 Conclusiones

> **Nota para completar.** Las conclusiones 2 y 3 dependen de los resultados de la evaluación y están redactadas como hipótesis de trabajo. Una vez ejecutado `rag evaluate`, deben confirmarse, matizarse o reescribirse con los valores obtenidos; no deben presentarse como hallazgos antes de ello.

1. **Respecto al objetivo 1.** Se conformó un corpus a partir del Reglamento de opciones de grado de la ETO y un conjunto de preguntas de evaluación que cubre las modalidades de grado y distingue preguntas respondibles, ambiguas y sin respaldo. El análisis del documento evidenció características que condicionan el diseño de un asistente normativo —remisiones entre artículos, datos que varían según la modalidad, artículos extensos que abarcan varias páginas y ruido en la extracción de texto— y que justifican conservar la estructura del documento como metadato de cada fragmento.

2. **Respecto al objetivo 2.** Se construyó un prototipo funcional que implementa el flujo completo de carga, fragmentación con metadatos, recuperación, generación con citas, control de respuestas sin respaldo y registro de consultas, accesible por línea de comandos, API REST e interfaz web. La combinación de tres guardas —umbral de recuperación, abstención explícita del modelo y validación posterior de citas— garantiza por construcción que toda cita mostrada al usuario corresponde a un fragmento real del corpus. [PENDIENTE: confirmar con los resultados en qué medida las guardas evitaron respuestas sin respaldo.]

3. **Respecto al objetivo 3.** Hipótesis a contrastar con los datos: (a) la recuperación híbrida con fragmentos más pequeños (C2) mejora Recall@k y MRR frente a BM25 (C1) en preguntas formuladas con lenguaje distinto al del documento, con un aumento moderado de la latencia de recuperación; (b) el generador con modelo de lenguaje (C1) supera a la línea base extractiva (C3) en el manejo de preguntas ambiguas y en la claridad de la respuesta, a cambio de una latencia y un costo mayores; (c) la latencia total está dominada por la etapa de generación; (d) la comparación C3 frente a C4 reproduce, sin costo de API, la diferencia de recuperación observada entre C1 y C2; (e) el umbral denso calibrado (0,86) mejora la abstención en C2 y C4, aunque, por haberse calibrado sobre el mismo conjunto, este resultado debe validarse con preguntas nuevas. [PENDIENTE: reemplazar por las conclusiones sustentadas en las Tablas 6.8 a 6.11.]

4. **Respecto al objetivo 4.** La organización del sistema en puertos y adaptadores (protocolos `Retriever` y `Generator`, y funciones de carga por formato) y la externalización de los parámetros en archivos de configuración permiten adaptar el asistente a otros dominios documentales modificando adaptadores, patrones de estructura e instrucciones, sin alterar el flujo de consulta. La guía de adaptación y el protocolo de evaluación documentados hacen que esa adaptación pueda medirse con el mismo rigor que el caso de estudio.

5. **Conclusión general.** El proyecto muestra que es viable construir, con herramientas de código abierto y un servicio de modelo de lenguaje de costo moderado, un asistente de consulta normativa que prioriza la verificabilidad sobre la fluidez: responde con la fuente exacta y prefiere abstenerse a inventar. [PENDIENTE: matizar con el desempeño medido.]

## 8.2 Recomendaciones

1. **Ampliar el corpus** con el reglamento estudiantil, los acuerdos de derechos pecuniarios y las guías de trámites, cuidando el control de versiones de cada documento y reindexando cuando cambien.
2. **Evaluar con usuarios reales**, mediante una prueba de usabilidad y confianza con estudiantes del programa, con consentimiento informado.
3. **Ampliar el conjunto de evaluación** con preguntas reales recogidas (de forma anónima) del registro de consultas, para reducir el sesgo de un conjunto construido por el investigador.
4. **Explorar mejoras de recuperación**, como el reordenamiento con un modelo de reordenamiento (*reranker*), la expansión o reescritura de consultas y la fragmentación por artículo y parágrafo en lugar de por tamaño fijo.
5. **Tratar las remisiones entre artículos**, por ejemplo recuperando automáticamente el artículo referido cuando un fragmento contenga "ver artículo N" o "lo descrito en el artículo N".
6. **Validar los umbrales con un conjunto separado** de preguntas (nuevas o sobre otros documentos), dado que los umbrales actuales se calibraron sobre el conjunto de evaluación y pueden estar sobreajustados.
7. **Evaluar automáticamente las preguntas ambiguas**, verificando si la respuesta distingue los casos por modalidad, aspecto que en esta versión se revisa de forma manual.
8. **Evaluar modelos locales** de lenguaje como alternativa al servicio externo, para escenarios con restricciones de privacidad o de costo, usando el mismo protocolo de evaluación.
9. **Formalizar el despliegue**, si la Institución decide adoptarlo: autenticación institucional, monitoreo, política de retención del registro y revisión periódica de la calidad.
10. **Obtener autorización institucional** antes de publicar el código o el prototipo, conforme al artículo 26 del Reglamento de opciones de grado.
