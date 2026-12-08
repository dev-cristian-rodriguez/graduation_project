# 4. Marcos referenciales

## 4.1 Marco teórico

### 4.1.1 Recuperación de información

La recuperación de información (*Information Retrieval*, IR) estudia cómo encontrar, dentro de una colección grande de documentos no estructurados, aquellos que satisfacen una necesidad de información expresada por un usuario (Manning et al., 2008). Un sistema de IR típico se compone de un proceso de indexación, que transforma los documentos en una representación eficiente para la búsqueda, y de un proceso de consulta, que compara la pregunta con esa representación y produce una lista ordenada por relevancia.

**Modelo de espacio vectorial y TF-IDF.** En el modelo de espacio vectorial, documentos y consultas se representan como vectores sobre el vocabulario. El peso de cada término combina su frecuencia en el documento (TF) con su frecuencia inversa en la colección (IDF), de modo que los términos raros y discriminativos pesan más que los términos comunes (Manning et al., 2008).

**BM25.** El modelo probabilístico de relevancia y su función de puntuación BM25 (*Best Matching 25*) son la línea base léxica más utilizada en IR (Robertson & Zaragoza, 2009). Para una consulta *Q* con términos *q₁…qₙ* y un documento *D*, la puntuación es:

> score(D, Q) = Σᵢ IDF(qᵢ) · [ f(qᵢ, D) · (k₁ + 1) ] / [ f(qᵢ, D) + k₁ · (1 − b + b · |D| / avgdl) ]

donde *f(qᵢ, D)* es la frecuencia del término en el documento, *|D|* la longitud del documento, *avgdl* la longitud promedio en la colección, *k₁* (típicamente entre 1,2 y 2,0) controla la saturación de la frecuencia y *b* (típicamente 0,75) controla la normalización por longitud. El IDF se calcula como ln(1 + (N − n(qᵢ) + 0,5) / (n(qᵢ) + 0,5)), con *N* documentos en total y *n(qᵢ)* documentos que contienen el término. BM25 es eficiente, no requiere entrenamiento y es particularmente fuerte cuando la consulta comparte vocabulario exacto con el texto, lo que es frecuente en documentos normativos (por ejemplo, "parágrafo", "créditos académicos", "sustentación").

**Recuperación densa.** La recuperación densa representa consultas y pasajes mediante vectores continuos (*embeddings*) producidos por redes neuronales, y mide la relevancia por similitud del coseno o producto interno (Karpukhin et al., 2020). Modelos como Sentence-BERT (Reimers & Gurevych, 2019) y la familia E5 multilingüe (Wang et al., 2024) permiten capturar similitud semántica aun cuando la pregunta y el texto usan palabras distintas (por ejemplo, "¿cuánto dura la defensa?" frente a "tiempo de sustentación"). Su desventaja es el costo computacional de calcular los vectores y una menor precisión ante términos exactos poco frecuentes, como números de artículo.

**Recuperación híbrida y fusión por rango recíproco.** Dado que los enfoques léxico y denso fallan en casos distintos, es común combinarlos. La fusión por rango recíproco (*Reciprocal Rank Fusion*, RRF) combina varias listas ordenadas sin necesidad de normalizar puntuaciones heterogéneas (Cormack et al., 2009):

> RRF(d) = Σ_{r ∈ R} 1 / (k + rank_r(d))

donde *R* es el conjunto de listas, *rank_r(d)* la posición del documento *d* en la lista *r* y *k* una constante (60 en la propuesta original), que atenúa el peso de las primeras posiciones.

### 4.1.2 Modelos de lenguaje de gran tamaño

Los modelos de lenguaje de gran tamaño son redes neuronales basadas en la arquitectura *Transformer* (Vaswani et al., 2017), entrenadas con grandes volúmenes de texto para predecir la siguiente unidad de texto (*token*). A partir de cierto tamaño, estos modelos exhiben capacidad para seguir instrucciones y resolver tareas a partir de pocos ejemplos en el propio texto de entrada (Brown et al., 2020). Su conocimiento, sin embargo, está fijado en sus parámetros al momento del entrenamiento: no incluye documentos privados o recientes de una institución y no permite rastrear de qué fuente proviene una afirmación.

**Ventana de contexto.** Los modelos actuales aceptan entradas muy extensas, lo que podría sugerir introducir el reglamento completo en cada consulta. Esta alternativa, sin embargo, incrementa el costo y la latencia por consulta, no escala a colecciones de muchos documentos y puede degradar la atención del modelo sobre la información relevante cuando esta se encuentra en medio de un contexto largo (Liu et al., 2024). La recuperación selectiva de fragmentos sigue siendo, por ello, una estrategia pertinente.

**Alucinación.** Se denomina alucinación a la generación de contenido sin sentido o no fiel a la fuente proporcionada (Ji et al., 2023). Se distingue entre alucinación intrínseca (contradice la fuente) y extrínseca (agrega información que no puede verificarse con la fuente). En un sistema RAG ambos tipos son relevantes: el modelo puede tergiversar un fragmento recuperado o completar con conocimiento propio lo que los fragmentos no dicen.

### 4.1.3 Generación Aumentada por Recuperación (RAG)

Lewis et al. (2020) propusieron RAG como un modelo que combina una memoria paramétrica (el modelo generativo) con una memoria no paramétrica (un índice de documentos consultado por un recuperador). En la práctica actual, el término designa de manera amplia cualquier arquitectura en la que, ante una pregunta, se recuperan fragmentos de una colección y se incluyen en la instrucción enviada al modelo de lenguaje para que la respuesta se fundamente en ellos (Gao et al., 2024).

Gao et al. (2024) clasifican la evolución de RAG en tres paradigmas:

- **RAG ingenuo (*Naive RAG*):** indexación, recuperación y generación en secuencia.
- **RAG avanzado:** añade optimizaciones antes de la recuperación (fragmentación, metadatos, reescritura de la consulta) y después de ella (reordenamiento, compresión del contexto).
- **RAG modular:** organiza el sistema en módulos intercambiables (búsqueda, memoria, fusión, enrutamiento), lo que facilita adaptarlo a distintos escenarios.

El prototipo de este proyecto se ubica entre el RAG avanzado y el modular: incorpora fragmentación con metadatos, recuperación híbrida y controles posteriores a la generación, organizados en módulos con interfaces explícitas.

**Fragmentación (*chunking*).** La unidad de recuperación no es el documento completo sino el fragmento. Fragmentos muy grandes diluyen la relevancia y consumen contexto; fragmentos muy pequeños pierden información necesaria para responder. El solapamiento entre fragmentos consecutivos reduce el riesgo de cortar una regla por la mitad. En documentos normativos, respetar la estructura (artículos y parágrafos) y conservar esa estructura como metadato es clave para la trazabilidad.

**Citación y atribución.** Para que una respuesta sea verificable, cada afirmación debe asociarse a la fuente que la respalda. Trabajos como el de Gao, Yen et al. (2023) muestran que es posible instruir a los modelos de lenguaje para generar texto con citas y evaluar automáticamente la calidad de esas citas, aunque los modelos no siempre citan de forma correcta, lo que justifica verificar las citas después de la generación.

**Abstención.** Un sistema confiable debe reconocer cuándo no sabe. En RAG, la falta de respaldo puede detectarse antes de generar (la recuperación no encuentra fragmentos suficientemente relevantes) o durante la generación (el modelo, instruido para ello, declara que el contexto no contiene la respuesta).

### 4.1.4 Evaluación de sistemas RAG

La evaluación de un sistema RAG debe considerar por separado sus componentes:

- **Recuperación.** Métricas clásicas de IR (Manning et al., 2008): *Recall@k*, proporción de preguntas para las que al menos un fragmento relevante aparece entre los *k* primeros resultados; y *MRR* (*Mean Reciprocal Rank*), promedio del inverso de la posición del primer resultado relevante.
- **Generación.** La *fidelidad* (*faithfulness*) mide si las afirmaciones de la respuesta pueden inferirse del contexto recuperado; la *relevancia de la respuesta* mide si responde a la pregunta. Marcos como RAGAS (Es et al., 2024) automatizan estas métricas usando un modelo de lenguaje como evaluador ("LLM como juez").
- **Abstención.** Se trata como un problema de clasificación binaria (responder / abstenerse), evaluado con precisión, exhaustividad (*recall*) y F1 sobre preguntas cuyo comportamiento esperado es conocido.
- **Eficiencia.** Latencia por etapa y total, típicamente reportada como percentiles 50 y 95.

### 4.1.5 Arquitectura de software modular

La arquitectura de puertos y adaptadores (o hexagonal) y los principios de arquitectura limpia proponen que la lógica central de una aplicación dependa de abstracciones (puertos) y no de detalles de infraestructura, que se conectan mediante adaptadores intercambiables (Martin, 2017). En un sistema RAG, esto significa que el flujo de consulta depende de interfaces como "Recuperador" y "Generador" —y la ingesta, de funciones de carga intercambiables por formato—, y no de un formato de archivo, una biblioteca de búsqueda o un proveedor de modelo concretos. Este principio es la base técnica del objetivo de reutilización en otros dominios.

### 4.1.6 Calidad del producto de software

El modelo de calidad del producto ISO/IEC 25010 (ISO, 2011) define características como la adecuación funcional, la eficiencia de desempeño, la usabilidad, la fiabilidad, la seguridad, la mantenibilidad y la portabilidad. En este proyecto, la adecuación funcional se relaciona con la exactitud de las respuestas y citas; la eficiencia de desempeño, con la latencia; la mantenibilidad y la portabilidad, con la modularidad y la facilidad de adaptación; y la seguridad, con el tratamiento de la información y de las credenciales del servicio de modelo de lenguaje.

## 4.2 Marco conceptual

| Concepto | Definición operativa en este proyecto |
|---|---|
| Corpus | Conjunto de documentos oficiales cargados en el sistema (inicialmente, el Reglamento de opciones de grado de la ETO). |
| Documento | Archivo de origen (PDF, DOCX, TXT o MD) con un identificador y un título. |
| Fragmento | Porción contigua de texto de un documento, con metadatos: documento, página, capítulo, artículo, parágrafo e identificador estable. |
| Metadatos de origen | Información que permite ubicar el fragmento en la fuente original y construir la cita. |
| Recuperador (`Retriever`) | Componente que, dada una pregunta, devuelve los *k* fragmentos más relevantes con su puntuación. |
| Generador (`Generator`) | Componente que redacta la respuesta a partir de la pregunta y los fragmentos recuperados. |
| Cita | Referencia de la forma [F*n*] dentro de la respuesta, que el sistema traduce a documento, página y artículo. |
| Abstención | Respuesta explícita de que los documentos no contienen información suficiente; se marca internamente con `NO_SUPPORT`. |
| Guarda | Regla de control que se aplica antes o después de la generación para evitar respuestas sin respaldo. |
| Configuración | Combinación de parámetros (estrategia de recuperación, tamaño y solapamiento de fragmentos, *k*, generador, umbral) que se evalúa como una unidad. |
| Pregunta respondible | Pregunta cuya respuesta está explícitamente en el corpus. |
| Pregunta ambigua | Pregunta que admite varias respuestas según la modalidad o el caso, o que está formulada de forma incompleta. |
| Pregunta sin respaldo | Pregunta cuya respuesta no está en el corpus; el comportamiento esperado es la abstención. |
| Latencia | Tiempo transcurrido entre la recepción de la pregunta y la entrega de la respuesta, medido también por etapa. |

## 4.3 Marco de antecedentes (estado del arte)

**Antecedentes internacionales.** El trabajo fundacional de Lewis et al. (2020) demostró que combinar un recuperador denso con un generador mejora el desempeño en tareas de preguntas y respuestas intensivas en conocimiento respecto a modelos puramente paramétricos, y produce respuestas más específicas y factuales. Karpukhin et al. (2020) mostraron que un recuperador denso entrenado puede superar a BM25 en preguntas de dominio abierto, aunque estudios posteriores evidenciaron que BM25 sigue siendo competitivo, en especial fuera del dominio de entrenamiento del modelo denso. La revisión de Gao et al. (2024) sistematiza las técnicas de RAG y destaca la evaluación como uno de los desafíos abiertos. Es et al. (2024) propusieron RAGAS, un marco de evaluación sin referencias humanas centrado en fidelidad y relevancia. Gao, Yen et al. (2023) formalizaron la generación de texto con citas y su evaluación automática. Liu et al. (2024) documentaron que los modelos aprovechan peor la información ubicada en medio de contextos largos, lo que respalda recuperar pocos fragmentos relevantes en lugar de entregar documentos completos.

**Antecedentes en el ámbito educativo y normativo.** En los últimos años se han reportado numerosos asistentes conversacionales universitarios basados en RAG para responder preguntas frecuentes de estudiantes sobre trámites, admisiones y reglamentos. [VERIFICAR: el estudiante debe incluir aquí de dos a cuatro antecedentes concretos, preferiblemente de universidades latinoamericanas o colombianas, consultando bases como Google Scholar, Scopus, IEEE Xplore o repositorios institucionales, con su referencia completa en APA 7. No se incluyen antecedentes específicos en este borrador para no citar trabajos no verificados.]

**Antecedentes institucionales.** [VERIFICAR: consultar con la Coordinación de Investigaciones o el repositorio de la ETO si existen proyectos de grado previos relacionados con chatbots, inteligencia artificial o sistemas de consulta institucional, y referenciarlos.]

**Brecha identificada.** Los antecedentes revisados muestran que la técnica RAG es madura en su concepción, pero que la calidad de un despliegue concreto depende de decisiones de diseño que deben evaluarse en el contexto de uso. Para documentos normativos institucionales en español, con estructura de artículos y parágrafos y preguntas que dependen de cifras y excepciones, es pertinente construir un prototipo que priorice la trazabilidad y la abstención y que mida de forma explícita el efecto de las configuraciones, como lo propone este proyecto.

## 4.4 Marco legal

- **Ley Estatutaria 1581 de 2012** (Congreso de la República de Colombia, 2012), por la cual se dictan disposiciones generales para la protección de datos personales. El prototipo no requiere datos personales para funcionar: el registro de consultas almacena el texto de la pregunta, los fragmentos usados, la respuesta, las latencias y la configuración, sin nombre, documento de identidad, correo ni dirección IP del usuario. Se recomienda advertir en la interfaz que no se ingresen datos personales en las preguntas, dado que el texto de la consulta se envía al proveedor del modelo de lenguaje.
- **Ley 23 de 1982** sobre derechos de autor (Congreso de la República de Colombia, 1982). Los documentos del corpus son de autoría institucional y se usan con fines académicos internos; el sistema reproduce fragmentos únicamente para citar la fuente de cada respuesta.
- **Reglamento de opciones de grado de la ETO, artículo 26 y parágrafo 1:** la propiedad intelectual y comercial de las opciones de grado y de los productos que generen, incluidos prototipos y modelos, queda en poder de la Corporación Escuela Tecnológica del Oriente; su traducción, reproducción, distribución o publicación requiere autorización expresa de la Institución. Esto incluye el código fuente del prototipo y, por tanto, condiciona su eventual publicación en repositorios públicos.
- **Reglamento de opciones de grado, artículo 15:** el plagio parcial o total se remite al Comité de Ética de la Investigación. Todas las fuentes usadas en este documento se citan conforme a las normas APA, séptima edición.
- **Términos de uso del proveedor del modelo de lenguaje.** El uso de la API de Anthropic está sujeto a sus condiciones comerciales y políticas de uso [VERIFICAR: revisar las condiciones vigentes al momento de la sustentación, en particular sobre retención de datos].

## 4.5 Marco institucional

La Corporación Escuela Tecnológica del Oriente es una institución de educación superior que, según la presentación de su Reglamento de opciones de grado, asume como parte de sus funciones sustantivas el desarrollo de procesos que fortalezcan la investigación y la transferencia de conocimiento hacia los sectores que inciden en el desarrollo de las comunidades, la región y el país. [VERIFICAR: completar con la misión, visión, ubicación y datos del programa de Ingeniería de Software tomados de fuentes oficiales de la ETO.]

El proyecto se enmarca en la modalidad de Proyecto de grado, definida en el artículo 7 del reglamento como "un proceso de carácter científico que desarrolla el estudiante, indagando para la generación de conocimiento con aplicación directa a los problemas de la sociedad o el sector productivo", en su variante de investigación aplicada: "el conjunto organizado de acciones encaminadas a recopilar, crear y sistematizar información que permita responder a un problema planteado cuya solución satisface una necesidad puntual en una población específica". [VERIFICAR: indicar la línea de investigación institucional o del programa a la que se adscribe el proyecto.]
