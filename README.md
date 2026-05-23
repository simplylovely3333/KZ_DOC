# IP Docs — генератор документов для ИП Казахстана

Бесплатный веб-сервис генерации PDF: счёт на оплату, акт выполненных работ (Форма Р-1 по приказу МФ РК № 562), договор-оферта. 30 секунд, без регистрации, без БД.

## Стек

- **Backend:** Python 3.12 + FastAPI + Pydantic v2
- **PDF:** Playwright (headless Chromium)
- **Frontend:** Jinja2 + Tailwind (CDN) + vanilla JS
- **i18n:** RU / EN / KK
- **Rate limit:** slowapi (10/min на PDF, 120/min глобально)
- **Storage:** stateless, реквизиты живут в `localStorage` на клиенте

## Локальный запуск

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --reload
```

Сервер: http://localhost:8000 · health: http://localhost:8000/health

## Запуск через Docker

```bash
docker build -t kz-docs .
docker run -p 8000:8000 kz-docs
```

Образ основан на `mcr.microsoft.com/playwright/python:v1.49.0-jammy` — Chromium и системные либы уже внутри.

## Деплой на Render.com

Репозиторий содержит [`render.yaml`](render.yaml) — Blueprint для Render. После подключения GitHub-репо Render автоматически прочитает конфиг и развернёт сервис.

Шаги:
1. На [render.com](https://render.com) → New → Blueprint
2. Connect GitHub repo `simplylovely3333/KZ_DOC`
3. Apply

## Тесты

```bash
.venv/bin/pytest tests/ -v
```

52 теста: валидаторы ИИН/БИН/ИИК/БИК, форматтеры (деньги, дата, сумма прописью), HTML-рендер, endpoint-валидация, реальный PDF-рендер через Playwright.

## Структура

```
app/
├── main.py                    # FastAPI app, роуты, lifespan, rate limit
├── schemas.py                 # Pydantic-модели + KZ-валидаторы
├── validators.py              # ИИН/БИН (checksum), ИИК (IBAN mod97), БИК
├── i18n.py                    # Серверная локализация
├── pdf/
│   ├── generator.py           # Playwright async PDF render
│   ├── invoice_template.html
│   ├── act_template.html
│   ├── offer_template.html
│   └── pdf.css
└── web/
    ├── templates/             # base, index, форма-страницы, partials
    ├── static/                # app.js, style.css
    └── locales/               # ru.json, en.json, kk.json
```

## Дисклеймер

Сайт **не выпускает** электронные счёт-фактуры (ЭСФ). ЭСФ обязательного образца — только через [esf.gov.kz](https://esf.gov.kz). Здесь — счёт на оплату (произвольная форма), акт Р-1 (утверждённая форма) и договор-оферта. Юридическую силу документы приобретают после подписания сторонами.

## Лицензия

MIT.
