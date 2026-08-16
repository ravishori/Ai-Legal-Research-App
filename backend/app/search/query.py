"""FTS5 MATCH query construction. Isolated from storage and HTTP layers."""

from __future__ import annotations

import re

_SAFE_TOKEN = re.compile(r"[A-Za-z0-9]+")
_PHRASE = re.compile(r'"([^"]+)"')


def build_fts_match(query: str) -> str | None:
    """Build a conservative FTS5 MATCH expression.

    Supports:
    - keywords (498A)
    - quoted phrases ("live in relationship")
    - provision-style queries (Section 498A)
    """
    if not query or not query.strip():
        return None

    raw = query.strip()
    phrases = [match.group(1).strip() for match in _PHRASE.finditer(raw)]
    remainder = _PHRASE.sub(" ", raw)

    parts: list[str] = []
    for phrase in phrases:
        tokens = _SAFE_TOKEN.findall(phrase)
        if tokens:
            parts.append('"' + " ".join(tokens) + '"')

    tokens = _SAFE_TOKEN.findall(remainder)
    # Keep legal tokens such as 498A and common words.
    for token in tokens:
        if token.lower() in {"section", "sec", "art", "article", "act"}:
            parts.append(token)
        else:
            parts.append(token)

    if not parts:
        return None

    # AND together tokens so "Section 498A" requires both terms.
    return " AND ".join(parts)


def extract_suggestion_tokens(query: str) -> str:
    tokens = _SAFE_TOKEN.findall(query or "")
    return " ".join(tokens[:6])
