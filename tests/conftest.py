"""Общие фикстуры для тестов."""

from __future__ import annotations

from typing import Any

import pytest

from tests.test_validators import _make_valid_iik, _make_valid_iin


@pytest.fixture
def valid_iin() -> str:
    return _make_valid_iin("85072130005")


@pytest.fixture
def valid_iik() -> str:
    return _make_valid_iik("125KZT1001300335")


@pytest.fixture
def invoice_payload(valid_iin: str, valid_iik: str) -> dict[str, Any]:
    return {
        "seller": {
            "name": "ИП Иванов И.И.",
            "iin": valid_iin,
            "bank_name": "АО Kaspi Bank",
            "bik": "CASPKZKA",
            "iik": valid_iik,
            "kbe": "19",
            "address": "г. Алматы, ул. Абая 1",
            "phone": "+7 701 000 00 00",
        },
        "buyer": {
            "name": "ТОО Заказчик",
            "bin_or_iin": valid_iin,
            "address": "г. Астана, ул. Сатпаева 5",
        },
        "invoice_number": "0001",
        "invoice_date": "2026-05-23",
        "basis": "Договор №1 от 01.05.2026",
        "items": [
            {"name": "Разработка прототипа", "quantity": "10", "unit": "час", "price": "15000"},
            {"name": "Консультация по архитектуре", "quantity": "2.5", "unit": "час", "price": "20000"},
        ],
        "payment_due": "2026-05-30",
        "with_vat": True,
        "vat_rate": "12",
    }
