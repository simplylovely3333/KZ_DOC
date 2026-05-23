"""Тесты маскировки ИИН/БИН/ИИК в логах и 422-ответах."""

from __future__ import annotations

import logging
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.sensitive_logging import redact, redact_deep, RedactSensitiveFilter


class TestRedact:
    def test_iin_masked(self):
        result = redact("Some text 850721300056 more")
        assert "850721300056" not in result
        assert "<iin:" in result

    def test_bin_masked_same_as_iin(self):
        # 12 цифр — независимо от смысла маскируется
        result = redact("BIN: 900101000018")
        assert "900101000018" not in result
        assert "<iin:" in result

    def test_iik_masked(self):
        result = redact("Account KZ75125KZT1001300335 owned by")
        assert "KZ75125KZT1001300335" not in result
        assert "<iik:" in result

    def test_multiple_in_one_string(self):
        result = redact("IIN 850721300056 IIK KZ75125KZT1001300335")
        assert "850721300056" not in result
        assert "KZ75125KZT1001300335" not in result
        assert result.count("<iin:") == 1
        assert result.count("<iik:") == 1

    def test_non_sensitive_unchanged(self):
        plain = "GET /invoice HTTP/1.1 200"
        assert redact(plain) == plain

    def test_short_digits_not_masked(self):
        # 11 цифр — не ИИН, не маскируем
        assert "11111111111" in redact("phone 11111111111")
        # 13 цифр — тоже не маскируем
        assert "1234567890123" in redact("ref 1234567890123")

    def test_hash_is_deterministic(self):
        a = redact("IIN 850721300056")
        b = redact("IIN 850721300056")
        assert a == b

    def test_hash_differs_for_different_values(self):
        a = redact("850721300056")
        b = redact("900101000018")
        assert a != b


class TestRedactDeep:
    def test_nested_dict(self):
        data = {"seller": {"iin": "850721300056"}, "items": ["x", "KZ75125KZT1001300335"]}
        result = redact_deep(data)
        assert "850721300056" not in str(result)
        assert "KZ75125KZT1001300335" not in str(result)


class TestLoggingFilter:
    def test_filter_redacts_msg(self):
        flt = RedactSensitiveFilter()
        rec = logging.LogRecord("test", logging.INFO, "", 0, "User with IIN 850721300056", None, None)
        flt.filter(rec)
        assert "850721300056" not in rec.getMessage()
        assert "<iin:" in rec.getMessage()

    def test_filter_redacts_args(self):
        flt = RedactSensitiveFilter()
        rec = logging.LogRecord("test", logging.INFO, "", 0, "%s", ("KZ75125KZT1001300335",), None)
        flt.filter(rec)
        assert "KZ75125KZT1001300335" not in rec.getMessage()


class TestValidationErrorScrubbing:
    def test_422_response_has_no_raw_iin(self):
        """При битом ИИН в 422-ответе не должно быть raw значения."""
        client = TestClient(app)
        payload = {
            "seller": {
                "name": "ИП Тест",
                "iin": "111111111111",  # битый checksum
                "bank_name": "АО Kaspi",
                "bik": "CASPKZKA",
                "iik": "KZ75125KZT1001300335",
                "kbe": "19",
                "address": "Алматы",
            },
            "buyer": {"name": "ТОО X", "bin_or_iin": "850721300056", "address": "Астана"},
            "invoice_number": "1",
            "invoice_date": "2026-05-23",
            "items": [{"name": "услуга", "quantity": "1", "unit": "шт", "price": "1000"}],
        }
        r = client.post("/api/generate/invoice", json=payload)
        assert r.status_code == 422
        body = r.text
        # raw значение не должно появиться в ответе
        assert "111111111111" not in body
        # сообщение об ошибке должно остаться
        assert "ИИН" in body
