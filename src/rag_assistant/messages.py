"""User-facing messages. The assistant serves Spanish-speaking students, so Spanish is the default."""

ABSTENTION = {
    "es": (
        "No encontré información suficiente en los documentos cargados para responder con respaldo. "
        "Intenta reformular la pregunta con más detalle o consulta directamente a la dependencia encargada."
    ),
    "en": (
        "I could not find enough information in the loaded documents to give a supported answer. "
        "Try rephrasing the question with more detail or contact the office in charge directly."
    ),
}

DETAIL_PREFIX = {"es": "Detalle", "en": "Detail"}


def abstention_message(language: str, detail: str = "") -> str:
    message = ABSTENTION.get(language, ABSTENTION["es"])
    if detail:
        message += f"\n\n{DETAIL_PREFIX.get(language, 'Detalle')}: {detail}"
    return message
