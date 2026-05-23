"""Маскировка чувствительных KZ-данных в логах и валидационных ошибках.

Никогда не позволяем raw ИИН/БИН/ИИК попасть в stdout/stderr/файл логов.
Если что-то нужно скоррелировать — пишем короткий sha256-хэш.
"""

from __future__ import annotations

import hashlib
import logging
import re
from typing import Any

# 12 цифр подряд — ИИН или БИН
_IIN_PATTERN = re.compile(r"(?<!\d)\d{12}(?!\d)")
# KZ + 2 цифры + 16 alphanumeric — ИИК (IBAN KZ)
_IIK_PATTERN = re.compile(r"\bKZ\d{2}[A-Z0-9]{16}\b")


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]


def redact(text: str) -> str:
    """Заменить ИИН/БИН/ИИК в строке на хэш-плейсхолдер."""
    text = _IIN_PATTERN.sub(lambda m: f"<iin:{_hash(m.group())}>", text)
    text = _IIK_PATTERN.sub(lambda m: f"<iik:{_hash(m.group())}>", text)
    return text


def redact_deep(value: Any) -> Any:
    """Глубокая маскировка для произвольных структур (dict/list/str)."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: redact_deep(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(redact_deep(v) for v in value)
    return value


class RedactSensitiveFilter(logging.Filter):
    """Logging-фильтр, маскирующий ИИН/БИН/ИИК в record.msg и record.args."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {k: redact(v) if isinstance(v, str) else v for k, v in record.args.items()}
            else:
                record.args = tuple(redact(a) if isinstance(a, str) else a for a in record.args)
        return True


def install_log_filters() -> None:
    """Навесить фильтр на все логгеры FastAPI/Uvicorn и корневой."""
    flt = RedactSensitiveFilter()
    targets = ("", "uvicorn", "uvicorn.access", "uvicorn.error", "fastapi", "asyncio")
    for name in targets:
        logger = logging.getLogger(name)
        logger.addFilter(flt)
        for handler in logger.handlers:
            handler.addFilter(flt)
