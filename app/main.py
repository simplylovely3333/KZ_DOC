import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.i18n import (
    COOKIE_NAME as LANG_COOKIE,
    SUPPORTED_LOCALES,
    i18n_context,
    load_locales,
)
from app.pdf.generator import generate_act_pdf, generate_invoice_pdf, generate_offer_pdf
from app.schemas import ActRequest, InvoiceRequest, OfferRequest
from app.sensitive_logging import install_log_filters

install_log_filters()
logger = logging.getLogger("kz_docs")

_WEB_DIR = Path(__file__).parent / "web"
_TEMPLATES = Jinja2Templates(directory=str(_WEB_DIR / "templates"))

load_locales()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Запускаем Chromium один раз на старте, переиспользуем в каждом запросе."""
    pw = None
    browser = None
    try:
        from playwright.async_api import async_playwright

        pw = await async_playwright().start()
        browser = await pw.chromium.launch()
    except Exception as exc:  # noqa: BLE001
        # Если Playwright недоступен — приложение всё равно стартует,
        # PDF-роуты будут возвращать 503.
        print(f"⚠️  Playwright unavailable: {exc}")
    app.state.browser = browser
    app.state.playwright = pw
    try:
        yield
    finally:
        if browser is not None:
            await browser.close()
        if pw is not None:
            await pw.stop()


app = FastAPI(
    title="KZ Docs",
    description="Генератор PDF-документов для ИП Казахстана",
    version="0.1.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=str(_WEB_DIR / "static")), name="static")

limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> Response:
    if exc.status_code == 404 and "text/html" in request.headers.get("accept", ""):
        ctx = i18n_context(request)
        return _TEMPLATES.TemplateResponse(
            request, "404.html", {**ctx, "active": ""}, status_code=404
        )
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422 без 'input' и 'ctx' — там бы могли быть raw ИИН/ИИК."""
    safe_errors = []
    for err in exc.errors():
        safe = {
            "loc": err.get("loc", []),
            "msg": err.get("msg", ""),
            "type": err.get("type", ""),
        }
        safe_errors.append(safe)
    return JSONResponse({"detail": safe_errors}, status_code=422)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Никаких tracebacks с сырыми значениями в логах/ответах. Лог-фильтр всё равно
    маскирует, но дополнительно ловим исключения и отдаём generic 500."""
    logger.error("Unhandled error on %s %s: %s", request.method, request.url.path, type(exc).__name__)
    return JSONResponse({"detail": "Internal server error"}, status_code=500)


def _safe_filename(value: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in value) or "doc"


def get_browser(request: Request) -> Any:
    """Возвращает живой Chromium-инстанс или 503. Вызывается ВНУТРИ роутов
    после валидации тела, чтобы 422 не превращался в 503."""
    browser = getattr(request.app.state, "browser", None)
    if browser is None:
        raise HTTPException(
            status_code=503,
            detail="PDF-движок недоступен: Playwright Chromium не инициализирован.",
        )
    return browser


def _render_page(request: Request, template: str, i18n: dict[str, Any], **extra: Any) -> HTMLResponse:
    response = _TEMPLATES.TemplateResponse(request, template, {**i18n, **extra})
    response.headers["Content-Language"] = i18n["locale"]
    if request.query_params.get("lang") in SUPPORTED_LOCALES:
        response.set_cookie(LANG_COOKIE, i18n["locale"], max_age=60 * 60 * 24 * 365, samesite="lax")
    return response


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def page_index(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "index.html", i18n, active="home")


@app.get("/invoice", response_class=HTMLResponse)
async def page_invoice(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "invoice_form.html", i18n, active="invoice")


@app.get("/act", response_class=HTMLResponse)
async def page_act(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "act_form.html", i18n, active="act")


@app.get("/offer", response_class=HTMLResponse)
async def page_offer(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "offer_form.html", i18n, active="offer")


@app.get("/privacy", response_class=HTMLResponse)
async def page_privacy(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "privacy.html", i18n, active="privacy")


@app.get("/terms", response_class=HTMLResponse)
async def page_terms(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "terms.html", i18n, active="terms")


@app.get("/contact", response_class=HTMLResponse)
async def page_contact(request: Request, i18n: dict[str, Any] = Depends(i18n_context)) -> HTMLResponse:
    return _render_page(request, "contact.html", i18n, active="contact")


@app.get("/lang/{code}")
async def set_lang(code: str, request: Request) -> RedirectResponse:
    target = request.headers.get("referer") or "/"
    if code not in SUPPORTED_LOCALES:
        return RedirectResponse(target, status_code=303)
    resp = RedirectResponse(target, status_code=303)
    resp.set_cookie(LANG_COOKIE, code, max_age=60 * 60 * 24 * 365, samesite="lax")
    return resp


def _pdf_response(content: bytes, filename: str) -> Response:
    return Response(
        content=content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@app.post("/api/generate/invoice")
@limiter.limit("10/minute")
async def api_generate_invoice(req: InvoiceRequest, request: Request) -> Response:
    pdf = await generate_invoice_pdf(get_browser(request), req)
    return _pdf_response(pdf, f"schet_{_safe_filename(req.invoice_number)}.pdf")


@app.post("/api/generate/act")
@limiter.limit("10/minute")
async def api_generate_act(req: ActRequest, request: Request) -> Response:
    pdf = await generate_act_pdf(get_browser(request), req)
    return _pdf_response(pdf, f"akt_{_safe_filename(req.act_number)}.pdf")


@app.post("/api/generate/offer")
@limiter.limit("10/minute")
async def api_generate_offer(req: OfferRequest, request: Request) -> Response:
    pdf = await generate_offer_pdf(get_browser(request), req)
    return _pdf_response(pdf, f"oferta_{req.offer_date.isoformat()}.pdf")


@app.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
async def robots_txt(request: Request) -> PlainTextResponse:
    base = str(request.base_url).rstrip("/")
    body = f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {base}/sitemap.xml\n"
    return PlainTextResponse(body)


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml(request: Request) -> Response:
    base = str(request.base_url).rstrip("/")
    pages = ["/", "/invoice", "/act", "/offer"]
    urls = "\n".join(
        f"  <url><loc>{base}{p}</loc><changefreq>monthly</changefreq></url>"
        for p in pages
    )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n"
        "</urlset>\n"
    )
    return Response(content=body, media_type="application/xml")
