"""Тесты валидаторов реквизитов KZ."""

from __future__ import annotations

import pytest

from app.validators import (
    _IIN_WEIGHTS_1,
    _IIN_WEIGHTS_2,
    _iban_char_to_digits,
    validate_bik,
    validate_iik,
    validate_iin,
)


def _make_valid_iin(body11: str) -> str:
    """Дополнить 11-значный body контрольной цифрой по алгоритму КГД РК."""
    assert len(body11) == 11 and body11.isdigit()
    digits = [int(c) for c in body11]
    rem = sum(d * w for d, w in zip(digits, _IIN_WEIGHTS_1)) % 11
    if rem == 10:
        rem = sum(d * w for d, w in zip(digits, _IIN_WEIGHTS_2)) % 11
        if rem == 10:
            raise ValueError("body не порождает валидный ИИН — выбери другой")
    return body11 + str(rem)


def _make_valid_iik(body16: str = "125KZT1001300335") -> str:
    """Собрать валидный ИИК (IBAN KZ) для произвольного 16-знакового тела.

    Возвращает 'KZ' + 2 контрольные цифры + body16, удовлетворяющий IBAN mod97.
    """
    assert len(body16) == 16 and body16.isalnum()
    body16 = body16.upper()
    rearranged = body16 + "KZ00"
    numeric = "".join(_iban_char_to_digits(c) for c in rearranged)
    check = 98 - (int(numeric) % 97)
    return f"KZ{check:02d}{body16}"


class TestValidateIIN:
    def test_valid_generated(self):
        for body in ["85072100000", "90010100001", "01122300005", "99999999999"]:
            try:
                iin = _make_valid_iin(body)
            except ValueError:
                continue
            assert validate_iin(iin), f"должен быть валидным: {iin}"

    def test_wrong_length(self):
        assert not validate_iin("1234567890")
        assert not validate_iin("1234567890123")
        assert not validate_iin("")

    def test_non_digits(self):
        assert not validate_iin("85072100000A")
        assert not validate_iin(" 85072100000")

    def test_wrong_checksum(self):
        valid = _make_valid_iin("85072100000")
        wrong_check = (int(valid[-1]) + 1) % 10
        broken = valid[:-1] + str(wrong_check)
        assert not validate_iin(broken)


class TestValidateIIK:
    def test_valid(self):
        iik = _make_valid_iik("125KZT1001300335")
        assert validate_iik(iik), f"должен быть валидным: {iik}"

    def test_wrong_length(self):
        assert not validate_iik("KZ86125KZT100130033")
        assert not validate_iik("KZ86125KZT10013003355")

    def test_wrong_country(self):
        iik = _make_valid_iik()
        broken = "RU" + iik[2:]
        assert not validate_iik(broken)

    def test_wrong_check_digits(self):
        iik = _make_valid_iik()
        broken = iik[:2] + "99" + iik[4:]
        assert not validate_iik(broken)

    def test_non_alnum_body(self):
        assert not validate_iik("KZ86125KZT1001300!!!")


class TestValidateBIK:
    @pytest.mark.parametrize(
        "bik",
        [
            "HSBKKZKX",  # Halyk
            "CASPKZKA",  # Kaspi
            "KCJBKZKX",  # Jysan
            "ABKZKZJB",
        ],
    )
    def test_valid(self, bik: str):
        assert validate_bik(bik), f"должен быть валидным: {bik}"

    def test_wrong_length(self):
        assert not validate_bik("HSBKKZK")
        assert not validate_bik("HSBKKZKXX")

    def test_wrong_country(self):
        assert not validate_bik("HSBKRUKX")

    def test_lowercase_bank(self):
        assert not validate_bik("hsbkKZKX")

    def test_non_alpha_bank(self):
        assert not validate_bik("HSB1KZKX")
