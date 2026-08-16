import html
import re

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def sanitize_plain_text(value: str | None, max_length: int = 50_000) -> str | None:
    """Strip control characters and bound length for stored/displayed text."""
    if value is None:
        return None
    cleaned = _CONTROL_CHARS.sub("", value).strip()
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned or None


def escape_html(value: str | None) -> str:
    if not value:
        return ""
    return html.escape(value, quote=True)
