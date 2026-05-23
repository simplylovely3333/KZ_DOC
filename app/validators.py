"""Валидаторы реквизитов Казахстана: ИИН/БИН, ИИК (IBAN KZ), БИК (SWIFT BIC8)."""

from __future__ import annotations

_IIN_WEIGHTS_1: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
_IIN_WEIGHTS_2: tuple[int, ...] = (3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2)


def validate_iin(value: str) -> bool:
    """ИИН/БИН: 12 цифр с контрольным разрядом по алгоритму КГД РК."""
    if len(value) != 12 or not value.isdigit():
        return False

    digits = [int(c) for c in value]
    body, check = digits[:-1], digits[-1]

    rem = sum(d * w for d, w in zip(body, _IIN_WEIGHTS_1)) % 11
    if rem == 10:
        rem = sum(d * w for d, w in zip(body, _IIN_WEIGHTS_2)) % 11
        if rem == 10:
            return False
    return rem == check


def validate_iik(value: str) -> bool:
    """ИИК Казахстана в формате IBAN: 'KZ' + 2 контрольные цифры + 16 знаков, mod 97 == 1."""
    if len(value) != 20 or value[:2] != "KZ":
        return False
    if not value[2:4].isdigit() or not value[2:].isalnum():
        return False

    rearranged = value[4:] + value[:4]
    numeric = "".join(_iban_char_to_digits(c) for c in rearranged)
    return int(numeric) % 97 == 1


def _iban_char_to_digits(c: str) -> str:
    if c.isdigit():
        return c
    return str(ord(c.upper()) - ord("A") + 10)


def validate_bik(value: str) -> bool:
    """БИК = SWIFT BIC8: 4 буквы банка + 'KZ' + 2 знака локации."""
    if len(value) != 8 or not value.isalnum():
        return False
    if not value[:4].isalpha() or not value[:4].isupper():
        return False
    return value[4:6] == "KZ"
