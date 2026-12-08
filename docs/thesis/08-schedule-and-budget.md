# 7. Cronograma y presupuesto

## 7.1 Cronograma

El cronograma se plantea para 16 semanas, iniciando la semana del 11 de enero de 2027 y finalizando la semana del 26 de abril de 2027. Las fechas son ajustables según el calendario de investigación y la ruta de investigación formativa que defina el Comité de Investigaciones, y según lo que se concierte con el director del proyecto (parágrafo 4 del artículo 7 del Reglamento de opciones de grado). Se contemplan como mínimo cinco tutorías en el semestre, conforme a la nota del artículo 24.

*Tabla 7.1. Cronograma de actividades (S = semana)*

| Etapa | Actividad | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 | S13 | S14 | S15 | S16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. Organización | Revisión de literatura y antecedentes | X | X | X | | | | | | | | | | | | | |
| 1. Organización | Selección y preparación del corpus | X | X | | | | | | | | | | | | | | |
| 1. Organización | Construcción y revisión del conjunto de preguntas | | X | X | X | | | | | | | | | | | | |
| 1. Organización | Especificación de requisitos y ajuste del formato con el director | | X | X | | | | | | | | | | | | | |
| 1. Organización | Entrega del anteproyecto | | | | X | | | | | | | | | | | | |
| 2. Prototipo | Ingesta y fragmentación con metadatos | | | X | X | | | | | | | | | | | | |
| 2. Prototipo | Índices BM25, denso e híbrido | | | | X | X | | | | | | | | | | | |
| 2. Prototipo | Generadores, guardas y registro | | | | | X | X | | | | | | | | | | |
| 2. Prototipo | API, interfaz web y CLI | | | | | | X | X | | | | | | | | | |
| 2. Prototipo | Pruebas unitarias y de integración | | | X | X | X | X | X | | | | | | | | | |
| 3. Pruebas y ajustes | Primera ronda de evaluación (C1, C2, C3) | | | | | | | | X | X | | | | | | | |
| 3. Pruebas y ajustes | Análisis de fallas y ajustes | | | | | | | | | X | X | X | | | | | |
| 3. Pruebas y ajustes | Segunda ronda de evaluación | | | | | | | | | | | X | X | | | | |
| 3. Pruebas y ajustes | Evaluación de usabilidad (opcional) | | | | | | | | | | | X | X | | | | |
| 4. Cierre | Redacción de resultados, conclusiones y anexos | | | | | | | | | | | | X | X | X | | |
| 4. Cierre | Revisión del director y ajustes al documento | | | | | | | | | | | | | | X | X | |
| 4. Cierre | Entrega del informe final al Comité | | | | | | | | | | | | | | | X | |
| 4. Cierre | Preparación de la demostración y la sustentación | | | | | | | | | | | | | | | X | X |
| Transversal | Tutorías con el director (mínimo 5) | X | | | X | | | X | | | X | | | X | | X | |

**Hitos:** H1 — anteproyecto entregado (S4); H2 — prototipo funcional con flujo completo (S7); H3 — primera evaluación completa (S9); H4 — evaluación final y prototipo v2 (S12); H5 — informe final entregado (S15); H6 — sustentación (según calendario del Comité; el reglamento prevé hasta cinco días hábiles para correcciones tras la revisión de los calificadores).

## 7.2 Presupuesto

Los valores de la Tabla 7.2 son **estimaciones** en pesos colombianos (COP) para el periodo de 16 semanas. Los rubros de personal y equipos se presentan como contrapartida en especie (no implican un desembolso adicional), con el fin de dimensionar el costo real del proyecto. [VERIFICAR: si la Institución exige un formato o tarifas específicas, ajustar los valores.]

*Tabla 7.2. Presupuesto estimado*

| Rubro | Descripción | Cantidad | Valor unitario (COP) | Total (COP) | Fuente |
|---|---|---|---|---|---|
| Personal | Horas de trabajo del estudiante (investigación, desarrollo y documentación) | 240 h (15 h/semana) | 25.000 | 6.000.000 | Estudiante (especie) |
| Personal | Horas de asesoría del director | 16 h | 60.000 | 960.000 | Institución (especie) |
| Equipos | Uso de computador personal (depreciación estimada de 4 meses) | 1 | 300.000 | 300.000 | Estudiante (especie) |
| Servicios | Conexión a Internet | 4 meses | 80.000 | 320.000 | Estudiante |
| Servicios | Consumo de la API del modelo de lenguaje (desarrollo, evaluación y juez) | ~80 USD | ~4.100 por USD [VERIFICAR TRM] | 328.000 | Estudiante |
| Software | Python, FastAPI, pypdf, SQLite, sentence-transformers, Git | — | 0 (código abierto) | 0 | — |
| Materiales | Papelería, impresión y empaste (si se requiere) | 1 | 150.000 | 150.000 | Estudiante |
| Subtotal | | | | 8.058.000 | |
| Imprevistos | 10 % del subtotal | | | 805.800 | |
| **Total** | | | | **8.863.800** | |

**Estimación del costo de la API.** Con el modelo `claude-opus-5-5` (tarifa de referencia de 4 USD por millón de *tokens* de entrada y 20 USD por millón de *tokens* de salida [VERIFICAR la tarifa vigente]), una consulta típica envía unos 3.000 *tokens* de entrada (instrucción de sistema, cinco fragmentos y pregunta) y recibe del orden de 500 a 1.000 *tokens* de salida, lo que equivale aproximadamente a entre 0,02 y 0,04 USD por consulta. Una ronda de evaluación con 52 preguntas, dos configuraciones con modelo de lenguaje (C1 y C2; C3 y C4 no usan la API), dos repeticiones y juez implica del orden de 400 llamadas (aproximadamente 8 a 16 USD). Con tres rondas y el consumo de desarrollo, el rubro de 80 USD deja un margen razonable. El generador extractivo y el umbral de recuperación (que evita invocar el modelo cuando no hay respaldo) reducen este costo.

El desembolso efectivo del estudiante (servicios, API y materiales) se estima en **COP 798.000**, más imprevistos.
