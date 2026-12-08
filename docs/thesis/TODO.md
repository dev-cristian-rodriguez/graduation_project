# Pendientes del documento del proyecto de grado

Lista de lo que el estudiante debe completar o verificar antes de entregar. Buscar en los capítulos
las marcas `[PENDIENTE` y `[VERIFICAR` (por ejemplo: `grep -rn "PENDIENTE\|VERIFICAR" docs/thesis/*.md`).

## Datos personales e institucionales
- [ ] Portada: nombre, código, escuela, director(a) y su título, ciudad, mes y año.
- [ ] Nota de aceptación, dedicatoria y agradecimientos (opcionales).
- [ ] Marco institucional: misión, visión y datos del programa desde fuentes oficiales de la ETO.
- [ ] Línea de investigación a la que se adscribe el proyecto.
- [ ] Referencia completa del Reglamento de opciones de grado (año, número de acuerdo, órgano).
- [ ] Confirmar el salto de numeración del artículo 16 al 22 en el reglamento vigente.
- [ ] Ajustar el documento al formato institucional (RPSI-36-02 u otro que indique el Comité): márgenes, fuente, interlineado, normas APA/ICONTEC.

## Marco referencial
- [ ] Agregar de 2 a 4 antecedentes concretos de asistentes RAG o chatbots universitarios (preferible Colombia/Latinoamérica), verificados.
- [ ] Consultar si existen proyectos de grado previos relacionados en la ETO.
- [ ] Verificar páginas de Gao, Yen et al. (2023) y fecha de consulta de la documentación de Anthropic.
- [ ] Revisar las condiciones de uso y retención de datos vigentes del proveedor del modelo.

## Metodología
- [ ] Número aproximado de estudiantes de la población.
- [ ] Decidir con el director si se hace la encuesta de usabilidad (requiere consentimiento informado).
- [ ] Decidir si se exige prueba de significancia (p. ej., McNemar).

## Desarrollo y resultados (requieren ejecutar el código)
- [ ] Quién revisó el conjunto de 52 preguntas y cuándo (conteos ya incluidos).
- [ ] Valor final de `bm25_threshold` (barrido de `metrics.json`); validar `dense_threshold = 0.86` con un conjunto de preguntas separado (riesgo de sobreajuste).
- [ ] Sección 6.4.2: fragmentos de código clave y capturas de pantalla.
- [ ] Resultado de las 29 pruebas automatizadas (`pytest`) y cobertura.
- [ ] Tablas 6.8 a 6.12 con los valores de `rag evaluate` sobre C1–C4 (carpeta de resultados, commit, modelo, repeticiones) y revisión manual de las ambiguas AMB01–AMB07.
- [ ] Análisis de resultados (6.6.3), ajustes realizados (6.6.5) y lecciones aprendidas (6.7.4).
- [ ] Si se amplía el corpus, listar los documentos agregados (6.1.1).

## Cierre
- [ ] Resumen y abstract: agregar la frase con los resultados principales.
- [ ] Conclusiones 2, 3 y 5: reescribir con los datos (hoy son hipótesis).
- [ ] Cronograma: ajustar fechas al calendario de investigación del Comité.
- [ ] Presupuesto: verificar TRM, tarifa vigente de la API y tarifas institucionales.
- [ ] Anexos D (confirmar prompt final), E (regenerar si cambian las configs), F y G.
- [ ] Regenerar el documento: `.venv/bin/python -I tools/build_thesis.py` y actualizar la tabla de contenido en Word (clic derecho → Actualizar campos) si se inserta un índice automático.
- [ ] Confirmar contra el código traducido: nombre del extra opcional (`dense`), del índice de la tabla `queries` y los campos del juez (`faithful`, veredicto `correct|partial|incorrect`); copiar de nuevo los ejemplos del Anexo C desde `data/evaluation/questions.jsonl`.
