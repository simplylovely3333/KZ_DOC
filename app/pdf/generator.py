"""HTML→PDF через async Playwright (Chromium)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import Environment, FileSystemLoader, select_autoescape
from num2words import num2words

from app.schemas import ActRequest, InvoiceRequest, OfferRequest

if TYPE_CHECKING:
    from playwright.async_api import Browser

_PDF_DIR = Path(__file__).parent
_CSS_PATH = _PDF_DIR / "pdf.css"

_RU_MONTHS = (
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
)


def _build_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(_PDF_DIR),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["money"] = format_money
    env.filters["date_ru"] = format_date_ru
    env.filters["words"] = amount_in_words
    return env


def format_money(amount: Decimal | int | float) -> str:
    """150000 → '150 000,00'. Десятичный разделитель — запятая, тысячный — пробел."""
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    quantized = amount.quantize(Decimal("0.01"))
    whole, _, frac = f"{quantized:.2f}".partition(".")
    sign = ""
    if whole.startswith("-"):
        sign, whole = "-", whole[1:]
    groups = []
    while whole:
        groups.append(whole[-3:])
        whole = whole[:-3]
    return f"{sign}{' '.join(reversed(groups))},{frac}"


def format_date_ru(d: date) -> str:
    return f"{d.day} {_RU_MONTHS[d.month - 1]} {d.year} г."


def amount_in_words(amount: Decimal | int | float) -> str:
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    quantized = amount.quantize(Decimal("0.01"))
    whole = int(quantized)
    kopeks = int((quantized - whole) * 100)
    words = num2words(whole, lang="ru")
    return f"{words[0].upper()}{words[1:]} тенге {kopeks:02d} тиын"


_env = _build_env()


def render_invoice_html(data: InvoiceRequest) -> str:
    return _env.get_template("invoice_template.html").render(doc=data)


def render_act_html(data: ActRequest) -> str:
    return _env.get_template("act_template.html").render(doc=data)


def render_offer_html(data: OfferRequest) -> str:
    return _env.get_template("offer_template.html").render(doc=data)


async def html_to_pdf(browser: "Browser", html: str) -> bytes:
    css_text = _CSS_PATH.read_text(encoding="utf-8")
    full_html = (
        '<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8">'
        f"<style>{css_text}</style>"
        "</head><body>"
        f"{html}"
        "</body></html>"
    )
    context = await browser.new_context()
    try:
        page = await context.new_page()
        await page.set_content(full_html, wait_until="domcontentloaded")
        await page.evaluate("document.fonts && document.fonts.ready")
        return await page.pdf(
            format="A4",
            print_background=True,
            margin={"top": "15mm", "right": "18mm", "bottom": "15mm", "left": "18mm"},
        )
    finally:
        await context.close()


async def generate_invoice_pdf(browser: "Browser", data: InvoiceRequest) -> bytes:
    return await html_to_pdf(browser, render_invoice_html(data))


async def generate_act_pdf(browser: "Browser", data: ActRequest) -> bytes:
    return await html_to_pdf(browser, render_act_html(data))


async def generate_offer_pdf(browser: "Browser", data: OfferRequest) -> bytes:
    return await html_to_pdf(browser, render_offer_html(data))
