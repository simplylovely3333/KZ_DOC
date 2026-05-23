"""Тесты HTML-рендера и форматтеров (без реального PDF-движка)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from app.pdf.generator import (
    amount_in_words,
    format_date_ru,
    format_money,
    render_invoice_html,
)
from app.schemas import InvoiceRequest


class TestFormatMoney:
    @pytest.mark.parametrize(
        "value,expected",
        [
            (Decimal("0"), "0,00"),
            (Decimal("1"), "1,00"),
            (Decimal("999.5"), "999,50"),
            (Decimal("1000"), "1 000,00"),
            (Decimal("150000"), "150 000,00"),
            (Decimal("1234567.89"), "1 234 567,89"),
            (Decimal("-500"), "-500,00"),
        ],
    )
    def test_format(self, value: Decimal, expected: str):
        assert format_money(value) == expected


class TestFormatDateRu:
    def test_basic(self):
        assert format_date_ru(date(2026, 5, 23)) == "23 мая 2026 г."

    def test_january(self):
        assert format_date_ru(date(2026, 1, 1)) == "1 января 2026 г."

    def test_december(self):
        assert format_date_ru(date(2026, 12, 31)) == "31 декабря 2026 г."


class TestAmountInWords:
    @pytest.mark.parametrize(
        "value,expected",
        [
            (Decimal("0"), "Ноль тенге 00 тиын"),
            (Decimal("1"), "Один тенге 00 тиын"),
            (Decimal("21.50"), "Двадцать один тенге 50 тиын"),
            (Decimal("200000"), "Двести тысяч тенге 00 тиын"),
            (
                Decimal("123456.78"),
                "Сто двадцать три тысячи четыреста пятьдесят шесть тенге 78 тиын",
            ),
            (Decimal("1000000"), "Один миллион тенге 00 тиын"),
        ],
    )
    def test_format(self, value: Decimal, expected: str):
        assert amount_in_words(value) == expected


class TestRenderHTML:
    def test_contains_key_fields(self, invoice_payload: dict[str, Any]):
        inv = InvoiceRequest.model_validate(invoice_payload)
        html = render_invoice_html(inv)
        assert "Счёт на оплату" in html
        assert inv.invoice_number in html
        assert inv.seller.name in html
        assert inv.buyer.name in html
        assert "200 000,00" in html
        assert "224 000,00" in html
        assert "Двести двадцать четыре тысячи тенге 00 тиын" in html

    def test_html_is_escaped(self, invoice_payload: dict[str, Any]):
        invoice_payload["buyer"]["name"] = "<script>alert(1)</script>"
        inv = InvoiceRequest.model_validate(invoice_payload)
        html = render_invoice_html(inv)
        assert "<script>" not in html
        assert "&lt;script&gt;" in html

    def test_no_vat_branch(self, invoice_payload: dict[str, Any]):
        invoice_payload["with_vat"] = False
        inv = InvoiceRequest.model_validate(invoice_payload)
        html = render_invoice_html(inv)
        assert "Без НДС" in html
