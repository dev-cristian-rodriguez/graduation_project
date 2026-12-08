"""Normalization and tokenization of Spanish text for lexical search."""

from __future__ import annotations

import re
import unicodedata

# Spanish stop words (written without accents, as produced by `strip_accents`).
STOP_WORDS = set(
    """a al algo algunas algunos ante antes como con contra cual cuales cuando de del desde donde
    durante e el ella ellas ellos en entre era es esa esas ese eso esos esta estas este esto estos
    fue fueron ha han hasta hay la las le les lo los mas me mi mientras muy ni no nos o otra otras
    otro otros para pero poco por porque que quien se sea segun ser si sin sino so sobre son su sus
    tal tambien tan tanto te tiene tienen todo todos tu un una unas uno unos y ya yo cual cuanto
    cuanta cuantos cuantas debe deben puede pueden hace hacer cada otro mismo misma""".split()
)

_TOKEN_RE = re.compile(r"[a-z0-9ñ]+(?:[.,][0-9]+)?")
# Light Spanish suffix stripping, longest first.
_SUFFIXES = ("aciones", "acion", "amiento", "imientos", "imiento", "mente", "idades", "idad", "ores", "es", "s")


def strip_accents(text: str) -> str:
    """Lower-case and remove accents, keeping the ñ."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c) or c == "̃")
    return unicodedata.normalize("NFC", text)


def stem(token: str) -> str:
    """Light stemming for Spanish: removes plurals and a few frequent endings. Enough to
    match "créditos"/"crédito" or "calificadores"/"calificador"."""
    if token.isdigit() or len(token) <= 4:
        return token
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


def tokenize(text: str) -> list[str]:
    return [stem(t) for t in _TOKEN_RE.findall(strip_accents(text)) if t not in STOP_WORDS]
