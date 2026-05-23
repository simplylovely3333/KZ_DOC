"""Тесты HTTP endpoint'ов."""

from __future__ import annotations

from typing import Any, Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Лёгкий клиент без lifespan — для тестов без PDF (валидация, health)."""
    return TestClient(app)


@pytest.fixture(scope="module")
def pdf_client() -> Iterator[TestClient]:
    """Клиент с lifespan: поднимает Chromium через Playwright один раз на модуль."""
    with TestClient(app) as c:
        yield c


class TestHealth:
    def test_ok(self, client: TestClient):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


class TestInvoiceValidation:
    def test_missing_seller(self, client: TestClient, invoice_payload: dict[str, Any]):
        invoice_payload.pop("seller")
        r = client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 422

    def test_bad_iin(self, client: TestClient, invoice_payload: dict[str, Any]):
        invoice_payload["seller"]["iin"] = "111111111111"
        r = client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 422
        assert "ИИН" in r.text

    def test_bad_iik(self, client: TestClient, invoice_payload: dict[str, Any]):
        invoice_payload["seller"]["iik"] = "RU12345678901234567"
        r = client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 422
        assert "ИИК" in r.text

    def test_empty_items(self, client: TestClient, invoice_payload: dict[str, Any]):
        invoice_payload["items"] = []
        r = client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 422


class TestPages:
    @pytest.mark.parametrize("path", ["/", "/invoice", "/act", "/offer"])
    def test_renders(self, client: TestClient, path: str):
        r = client.get(path)
        assert r.status_code == 200
        assert "<html" in r.text.lower()


class TestI18n:
    def test_set_lang_cookie(self, client: TestClient):
        r = client.get("/lang/en", headers={"Referer": "/"}, follow_redirects=False)
        assert r.status_code == 303
        assert "lang=en" in r.headers["set-cookie"]

    def test_unknown_lang_no_cookie(self, client: TestClient):
        r = client.get("/lang/xx", follow_redirects=False)
        assert r.status_code == 303
        assert "set-cookie" not in r.headers

    def test_query_param_renders_en(self, client: TestClient):
        r = client.get("/?lang=en")
        assert "Generate Documents" in r.text


class TestInvoicePDF:
    def test_returns_pdf(self, pdf_client: TestClient, invoice_payload: dict[str, Any]):
        r = pdf_client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 200, r.text
        assert r.headers["content-type"] == "application/pdf"
        assert 'attachment; filename="schet_0001.pdf"' in r.headers["content-disposition"]
        assert r.content[:4] == b"%PDF"
        assert len(r.content) > 5000

    def test_filename_sanitized(self, pdf_client: TestClient, invoice_payload: dict[str, Any]):
        invoice_payload["invoice_number"] = "../../etc/passwd"
        r = pdf_client.post("/api/generate/invoice", json=invoice_payload)
        assert r.status_code == 200
        cd = r.headers["content-disposition"]
        assert "/" not in cd
        assert "\\" not in cd

    def test_act_returns_pdf(self, pdf_client: TestClient, invoice_payload: dict[str, Any]):
        act_payload = {
            "seller": invoice_payload["seller"],
            "buyer": invoice_payload["buyer"],
            "act_number": "A-1",
            "act_date": "2026-05-23",
            "contract_ref": "Договор № 1 от 01.05.2026",
            "items": invoice_payload["items"],
            "with_vat": False,
        }
        r = pdf_client.post("/api/generate/act", json=act_payload)
        assert r.status_code == 200, r.text
        assert r.content[:4] == b"%PDF"

    def test_offer_returns_pdf(self, pdf_client: TestClient, invoice_payload: dict[str, Any]):
        offer_payload = {
            "seller": invoice_payload["seller"],
            "subject": "разработка ПО",
            "services": ["прототип", "консультация"],
            "price_terms": "По счёту",
            "payment_method": "Безналичный расчёт",
            "delivery_terms": "30 дней",
            "offer_date": "2026-05-23",
        }
        r = pdf_client.post("/api/generate/offer", json=offer_payload)
        assert r.status_code == 200, r.text
        assert r.content[:4] == b"%PDF"
