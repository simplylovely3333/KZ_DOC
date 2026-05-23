"""Серверный i18n: загрузка локалей из JSON, разрешение языка из request."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import Request

DEFAULT_LOCALE = "ru"
SUPPORTED_LOCALES: tuple[str, ...] = ("ru", "en", "kk")
COOKIE_NAME = "lang"

_LOCALES_DIR = Path(__file__).parent / "web" / "locales"
_messages: dict[str, dict[str, Any]] = {}


def load_locales() -> None:
    for code in SUPPORTED_LOCALES:
        path = _LOCALES_DIR / f"{code}.json"
        with path.open(encoding="utf-8") as f:
            _messages[code] = json.load(f)


def _lookup(node: Any, key: str) -> str | None:
    for part in key.split("."):
        if not isinstance(node, dict):
            return None
        node = node.get(part)
        if node is None:
            return None
    return node if isinstance(node, str) else None


def translate(key: str, locale: str = DEFAULT_LOCALE, **variables: Any) -> str:
    """Возвращает строку перевода. При отсутствии — fallback на default, потом на сам ключ."""
    msg = _lookup(_messages.get(locale), key) if locale in _messages else None
    if msg is None and locale != DEFAULT_LOCALE:
        msg = _lookup(_messages.get(DEFAULT_LOCALE), key)
    if msg is None:
        return key
    if variables:
        try:
            msg = msg.format(**variables)
        except (KeyError, IndexError):
            pass
    return msg


def resolve_locale(request: Request) -> str:
    """Приоритет: ?lang= > cookie lang > Accept-Language > default."""
    qp = request.query_params.get("lang")
    if qp in SUPPORTED_LOCALES:
        return qp
    cookie = request.cookies.get(COOKIE_NAME)
    if cookie in SUPPORTED_LOCALES:
        return cookie
    accept = request.headers.get("accept-language", "")
    for part in accept.split(","):
        code = part.split(";")[0].split("-")[0].strip().lower()
        if code in SUPPORTED_LOCALES:
            return code
    return DEFAULT_LOCALE


def i18n_context(request: Request) -> dict[str, Any]:
    locale = resolve_locale(request)

    def t(key: str, **kw: Any) -> str:
        return translate(key, locale, **kw)

    return {
        "t": t,
        "locale": locale,
        "locales": SUPPORTED_LOCALES,
    }
