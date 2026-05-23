# KZ Docs — Генератор документов для ИП Казахстана

> Бесплатный веб-инструмент: счёт на оплату, акт выполненных работ, договор-оферта. PDF за 30 секунд без регистрации.

---

## 0. Юридическая основа (важно прочитать первым)

В Казахстане есть три уровня документов:

| Документ | Юридический статус | Где делается |
|---|---|---|
| **ЭСФ** (электронная счёт-фактура) | Налоговый документ для НДС-плательщиков | Только в `esf.gov.kz` |
| **Счёт на оплату** | Платёжный документ между сторонами | Произвольная форма, можно генерить |
| **Акт выполненных работ (Форма Р-1)** | Первичный учётный документ | Утверждённая форма приказом МФ РК №562, генерить можно |
| **Договор-оферта** | Договорной документ по ГК РК | Произвольная форма, можно генерить |

**Наш проект делает три нижних, не ЭСФ.** На сайте обязательно дисклеймер: «Для НДС-счетов-фактур используйте esf.gov.kz».

### Что нельзя забыть в каждом документе

**Счёт на оплату** — нет строгой формы, но традиционно содержит:
- Реквизиты продавца (ИП): ФИО, ИИН, БИН (если есть), банк, БИК, ИИК, КБЕ, адрес
- Реквизиты покупателя
- Номер счёта, дата
- Таблица позиций (наименование, кол-во, ед.изм., цена, сумма)
- Итого + НДС (для упрощёнки обычно «Без НДС»)
- Срок оплаты
- Подпись/печать (опционально)

**Акт выполненных работ — Форма Р-1** (обязательная по приказу МФ РК №562):
- Шапка: номер, дата составления
- Заказчик: название, БИН/ИИН, адрес
- Исполнитель: название, БИН/ИИН, адрес  
- Договор-основание (номер, дата)
- Таблица: №, наименование работ/услуг, ед.изм., кол-во, цена, сумма
- Итого по акту + НДС
- Сумма прописью
- Подписи сторон, печати
- Информация о приёмке работ (без замечаний / с замечаниями)

**Договор-оферта** (упрощённый шаблон):
- Преамбула: «ИП такой-то предлагает заключить договор на условиях…»
- Предмет договора
- Стоимость и порядок расчётов
- Права и обязанности сторон
- Ответственность
- Срок действия
- Реквизиты ИП
- Акцепт = оплата (стандартная формулировка)

---

## 1. Архитектура

### Стек

```
Backend:   Python 3.12 + FastAPI
Frontend:  Jinja2 + HTMX + Tailwind CSS (через CDN)
PDF:       WeasyPrint (HTML → PDF)
Validation: Pydantic v2
Deploy:    Railway или Fly.io (Docker)
Domain:    что-то типа docs.kz / nadoschet.kz / schet.kz (~5000₸/год на ps.kz)
Шрифты:    Inter или PT Sans (Google Fonts, кириллица)
```

**Почему так:**
- FastAPI — ты уже знаешь по CyberBooking
- WeasyPrint — лучший HTML→PDF в Python для документов с таблицами
- HTMX без React — простой динамический фронт без сборки
- Tailwind через CDN — никакой Node.js, никакого webpack
- Stateless: никакой БД, всё в `localStorage` у юзера

### Структура проекта

```
kz-docs/
├── app/
│   ├── main.py                      # FastAPI app, роуты
│   ├── schemas.py                   # Pydantic-модели для всех 3 документов
│   ├── validators.py                # ИИН checksum, IBAN-check для KZ
│   ├── pdf/
│   │   ├── __init__.py
│   │   ├── generator.py             # generate_pdf(doc_type, data) -> bytes
│   │   ├── invoice_template.html    # шаблон счёта
│   │   ├── act_template.html        # шаблон акта (Форма Р-1)
│   │   ├── offer_template.html      # шаблон оферты
│   │   └── pdf.css                  # стили для PDF (A4, шрифты, таблицы)
│   └── web/
│       ├── templates/
│       │   ├── base.html            # layout с шапкой и подвалом
│       │   ├── index.html           # лендинг
│       │   ├── invoice_form.html    # форма счёта
│       │   ├── act_form.html        # форма акта
│       │   └── offer_form.html      # форма оферты
│       └── static/
│           ├── style.css
│           └── app.js               # localStorage, копирование, мелочи
├── tests/
│   ├── test_validators.py
│   ├── test_pdf_generation.py
│   └── test_endpoints.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml               # для локального dev
├── railway.json                     # конфиг для Railway
├── README.md
└── .gitignore
```

### Endpoints

```
GET  /                          → лендинг
GET  /invoice                   → форма счёта на оплату
GET  /act                       → форма акта Р-1
GET  /offer                     → форма договора-оферты

POST /api/generate/invoice      → принимает JSON, возвращает PDF
POST /api/generate/act          → то же для акта
POST /api/generate/offer        → то же для оферты

GET  /api/banks                 → список банков КЗ с БИК (статичный JSON)

GET  /health                    → для Railway healthcheck
```

---

## 2. День 1 — Backend + первый документ (8 часов)

### Час 1: Setup
- Создать репо `kz-docs` (или другое имя)
- `pyproject.toml` (или requirements.txt) с зависимостями
- Базовая FastAPI-приложение с одним health-endpoint
- Dockerfile под Python 3.12-slim
- Локально поднять: `uvicorn app.main:app --reload`

**Зависимости:**
```
fastapi==0.115.x
uvicorn[standard]
jinja2
weasyprint==62.x
pydantic==2.x
python-multipart
babel              # для форматирования денег и дат на русском
pytest             # для тестов
httpx              # для тестов endpoint'ов
```

### Часы 2-3: Pydantic-схемы и валидаторы

**`schemas.py`** — модели:

```python
# Общие
class Seller(BaseModel):
    name: str  # ИП ФИО
    iin: str   # 12 цифр
    bin: str | None = None  # 12 цифр, опционально
    bank_name: str
    bik: str   # 8 символов
    iik: str   # KZ + 18 цифр = 20
    kbe: str = "19"  # обычно 19 для ИП
    address: str
    phone: str | None = None
    email: EmailStr | None = None

class Buyer(BaseModel):
    name: str
    bin_or_iin: str  # 12 цифр
    address: str

class LineItem(BaseModel):
    name: str
    quantity: Decimal
    unit: str  # "шт", "услуга", "час" и т.д.
    price: Decimal
    @property
    def total(self) -> Decimal:
        return self.quantity * self.price

# Счёт на оплату
class InvoiceRequest(BaseModel):
    seller: Seller
    buyer: Buyer
    invoice_number: str
    invoice_date: date
    basis: str  # "Договор №..." или "Согласно устной договорённости"
    items: list[LineItem]
    payment_due: date | None = None
    with_vat: bool = False  # для упрощёнки обычно False
    vat_rate: Decimal = Decimal("12")

# Акт Р-1
class ActRequest(BaseModel):
    seller: Seller
    buyer: Buyer
    act_number: str
    act_date: date
    contract_ref: str  # "Договор №X от Y"
    items: list[LineItem]
    with_vat: bool = False
    no_complaints: bool = True  # "работы выполнены без замечаний"

# Оферта
class OfferRequest(BaseModel):
    seller: Seller
    subject: str  # предмет договора
    services: list[str]  # перечень услуг
    price_terms: str  # как считается стоимость
    payment_method: str  # как оплачивается
    delivery_terms: str  # сроки и порядок оказания услуг
    offer_date: date
```

**`validators.py`** — спецификации для KZ:

```python
def validate_iin(iin: str) -> bool:
    """12 цифр, контрольный разряд по алгоритму."""
    if len(iin) != 12 or not iin.isdigit():
        return False
    # ИИН checksum алгоритм (есть стандартный, нагуглить)
    return _check_iin_checksum(iin)

def validate_iik(iik: str) -> bool:
    """KZ + 18 знаков, IBAN-валидация по mod 97."""
    if len(iik) != 20 or not iik.startswith("KZ"):
        return False
    return _iban_mod97(iik) == 1

def validate_bik(bik: str) -> bool:
    """8 символов: 4 буквы банка + 'KZ' + 2 символа."""
    return len(bik) == 8 and bik[4:6] == "KZ"
```

Используется в Pydantic через `field_validator`.

### Часы 4-6: PDF-генерация для счёта на оплату

**`pdf/generator.py`:**

```python
from weasyprint import HTML, CSS
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader("app/pdf"))

def format_money(amount: Decimal) -> str:
    """150000 -> '150 000,00'"""
    return f"{amount:,.2f}".replace(",", " ").replace(".", ",")

def format_date_ru(d: date) -> str:
    """date(2026,5,21) -> '21 мая 2026 г.'"""
    months = ["января","февраля","марта","апреля","мая","июня",
              "июля","августа","сентября","октября","ноября","декабря"]
    return f"{d.day} {months[d.month-1]} {d.year} г."

def amount_in_words(amount: Decimal) -> str:
    """123456.78 -> 'Сто двадцать три тысячи четыреста пятьдесят шесть тенге 78 тиын'"""
    # Использовать num2words(lang='ru') или написать руками
    pass

def generate_invoice_pdf(data: InvoiceRequest) -> bytes:
    template = env.get_template("invoice_template.html")
    html = template.render(
        doc=data,
        total=sum(item.total for item in data.items),
        format_money=format_money,
        format_date=format_date_ru,
    )
    return HTML(string=html).write_pdf(
        stylesheets=[CSS(filename="app/pdf/pdf.css")]
    )
```

**`pdf/invoice_template.html`** — HTML-шаблон счёта:
- Шапка с реквизитами банка (БИК, ИИК, КБЕ — обычно делают табличкой сверху)
- "Образец платёжного поручения" формат (по традиции)
- Заголовок: «Счёт на оплату №X от DD.MM.YYYY»
- Блок «Поставщик» и «Покупатель»
- Основание
- Таблица позиций с шапкой
- Итого
- Сумма прописью
- Подписи
- Footer с примечанием

**`pdf/pdf.css`** — стили под печать A4:
```css
@page {
  size: A4;
  margin: 15mm 20mm;
}
body {
  font-family: 'Inter', sans-serif;
  font-size: 10pt;
  color: #000;
}
table { border-collapse: collapse; width: 100%; }
.no-break { page-break-inside: avoid; }
/* и т.д. */
```

### Час 7: Endpoint и валидация

**`main.py`:**
```python
@app.post("/api/generate/invoice")
async def generate_invoice(req: InvoiceRequest):
    pdf_bytes = generate_invoice_pdf(req)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 
                f'attachment; filename="schet_{req.invoice_number}.pdf"'
        }
    )
```

### Час 8: Тесты + smoke check

```python
def test_invoice_minimal():
    data = InvoiceRequest(seller=..., buyer=..., items=[...])
    pdf = generate_invoice_pdf(data)
    assert pdf[:4] == b"%PDF"
    assert len(pdf) > 5000  # не пустой
```

Дёрнуть curl'ом:
```bash
curl -X POST http://localhost:8000/api/generate/invoice \
  -H "Content-Type: application/json" \
  -d @test_invoice.json \
  -o test.pdf
open test.pdf
```

**Checkpoint конца дня 1:** PDF счёта на оплату генерится корректно, открывается, выглядит профессионально.

---

## 3. День 2 — Фронт + два других документа + деплой (8 часов)

### Часы 1-3: Веб-формы

**`templates/base.html`** — layout:
- Шапка с навигацией (Счёт / Акт / Оферта)
- Подвал с дисклеймером и ссылкой на esf.gov.kz
- Tailwind через CDN: `<script src="https://cdn.tailwindcss.com"></script>`

**`templates/invoice_form.html`** — главная форма:
- Блок «Продавец» (один раз введёшь, сохраняется в localStorage)
- Блок «Покупатель»
- Блок «Реквизиты счёта»: номер, дата, основание, срок оплаты
- Динамическая таблица позиций:
  ```html
  <div id="items">
    <div class="item-row">[поля name, qty, unit, price]</div>
  </div>
  <button hx-post="/api/items/new-row" hx-target="#items" hx-swap="beforeend">
    + Добавить позицию
  </button>
  ```
- Кнопка «Скачать PDF» → отправка JSON через fetch

**`static/app.js`:**
```js
// Сохранение реквизитов продавца в localStorage
function saveSeller() {
  const seller = collectSellerFields();
  localStorage.setItem('seller', JSON.stringify(seller));
}

function loadSeller() {
  const saved = localStorage.getItem('seller');
  if (saved) fillSellerFields(JSON.parse(saved));
}

// Генерация PDF
async function generatePDF(docType) {
  const data = collectFormData();
  const res = await fetch(`/api/generate/${docType}`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  });
  if (!res.ok) {
    const err = await res.json();
    showError(err);
    return;
  }
  const blob = await res.blob();
  downloadBlob(blob, `${docType}_${data.invoice_number || 'doc'}.pdf`);
}
```

### Часы 4-5: Акт и оферта

**Акт (Форма Р-1)** — на 80% та же логика что счёт, отличия:
- Другой шаблон HTML (структура Формы Р-1)
- Поле "договор-основание" обязательное
- Сумма прописью обязательна
- Подписи обеих сторон, печати
- Поле «работы выполнены без замечаний» / «с замечаниями»

**Оферта** — отдельный шаблон, без таблицы позиций:
- Длинный документ с разделами (Предмет, Стоимость, Срок, Реквизиты)
- Шаблонные формулировки которые подставляются с подстановкой переменных
- Можно сделать в два режима: «Услуги» и «Поставка товаров»

### Час 6: Лендинг + SEO

**`templates/index.html`:**
- H1: «Документы для ИП Казахстана за 30 секунд»
- Подзаголовок: «Счёт на оплату, акт выполненных работ, договор-оферта. Бесплатно, без регистрации.»
- Три карточки-ссылки на формы
- Блок «Зачем это»: «Все ИП заполняют эти документы в Word и тратят время. Мы делаем за минуту, шаблон сохраняется на твоей стороне.»
- Блок «Что НЕ делает этот сайт»: «ЭСФ для НДС → esf.gov.kz»
- FAQ снизу: «Где хранятся мои данные?» «Безопасно ли вводить ИИН?» «Можно ли использовать для налоговой?»

**Meta-теги:**
```html
<title>Счёт на оплату для ИП Казахстана — бесплатный PDF-генератор</title>
<meta name="description" content="Создайте счёт на оплату, акт выполненных работ или договор-оферту для ИП Казахстана за 30 секунд. Бесплатно, без регистрации, скачивается PDF.">
<meta property="og:title" content="KZ Docs — генератор документов для ИП">
```

**Файлы:**
- `static/robots.txt`
- `static/sitemap.xml`
- Schema.org `Organization` и `Service` разметка

### Час 7: Деплой на Railway

**`Dockerfile`:**
```dockerfile
FROM python:3.12-slim

# Зависимости WeasyPrint
RUN apt-get update && apt-get install -y \
    libpango-1.0-0 libpangoft2-1.0-0 \
    libcairo2 libgdk-pixbuf-2.0-0 \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Railway:**
1. Зарегистрироваться на railway.app (через GitHub)
2. New Project → Deploy from GitHub repo
3. Подключить репо
4. Указать `PORT=8000` в env
5. Дождаться deploy (~3 мин)
6. Открыть `*.railway.app` ссылку

**Домен:**
- На ps.kz зарегать `имя.kz` (~5000₸/год)
- В Railway → Settings → Custom Domain → добавить
- Прописать CNAME в DNS

### Час 8: Финал и публикация

- Проверка с телефона (адаптив)
- Open Graph картинка (1200×630, делается в Figma за 10 минут)
- Favicon
- Post в группы:
  - Группы ИП Казахстана в Telegram
  - Reddit r/Kazakhstan
  - LinkedIn (твой пост)
  - ProductHunt (если решишь)

---

## 4. Подводные камни (от того кто это уже делал)

### Технические

**WeasyPrint на Railway free tier.** Жирный пакет, может не влезть в 512MB лимит памяти. Если упадёт OOM — варианты:
1. Перейти на **Fly.io** (3 машинки бесплатно, по 256MB)
2. Использовать **облачную PDF-генерацию**: PDFShift, DocRaptor, Browserless (есть free tier)
3. Делать **PDF на клиенте** через `jsPDF` + `html2canvas` — медленнее, но 0 нагрузки на сервер

**Шрифты с кириллицей.** WeasyPrint нужен системный шрифт. Поставь в Dockerfile:
```dockerfile
RUN apt-get install -y fonts-liberation fonts-dejavu
```
Или положи `.ttf` файлы в проект и подключи через `@font-face` в CSS.

**Формат денег.** `Decimal` нужен везде. `float` округлит криво. В шаблоне HTML — форматируй через filter.

**Сумма прописью на русском.** Используй `num2words` Python-библиотеку или напиши свою функцию (1-2 часа работы). Это **обязательно** для акта.

**Печать на A4 в браузере.** WeasyPrint рендерит правильно. Но если юзер захочет распечатать **с сайта** (без скачивания) — нужны CSS `@media print`. Я бы не делал.

### Юридические

**Не пиши «налоговая счёт-фактура»** где-либо на сайте. Только «счёт на оплату». Иначе налоговая может прицепиться (теоретически).

**Дисклеймер в подвале каждой страницы:**
> «Документы, генерируемые на этом сайте, являются стандартными платёжными и учётными документами. Для электронных счетов-фактур (ЭСФ) обязательного образца обращайтесь в ИС ЭСФ: esf.gov.kz. Этот сайт не аффилирован с КГД РК.»

**Форма Р-1 для акта.** В РК это обязательная форма (приказ МФ РК №562). Не выдумывай свой формат — повтори утверждённую структуру. Иначе бухгалтер заказчика не примет.

### PII и безопасность

**ИИН — это PII.** Не сохраняй на сервере. Реквизиты юзера — только в `localStorage` у него. На бэкенде — обработал и забыл.

**Не логируй** запросы с PII. Если используешь Sentry / другую observability — настрой scrubbing для полей `iin`, `bin`, `iik`.

**Rate limit.** Иначе кто-то нагенерит 100к PDF за минуту и уронит твой Railway. Простой `slowapi` или nginx-уровень.

**HTTPS** на проде обязателен (Railway даёт автоматом).

### Безопасность WeasyPrint

WeasyPrint **рендерит HTML с инпутом юзера**. Это **SSRF/XSS-вектор** если юзер вставит `<img src="http://internal/...">` или `<link>`. Защита:
- Шаблон рендерится твоим Jinja, юзер кладёт только **значения полей** (не HTML)
- Jinja по умолчанию экранирует `{{ }}`, не отключай autoescape
- Если будешь принимать «многострочный текст» (описания в оферте) — экранируй и запрети HTML-теги

---

## 5. Метрики успеха

Что считать что пет-проект «выстрелил»:

- ✅ **Минимум:** работает на проде, можешь дать другу ссылку
- ✅ **Хорошо:** 10-50 уникальных юзеров за неделю после публикации
- ✅ **Отлично:** 100+ юзеров/неделю, попал в Google по запросу «счёт на оплату ИП Казахстан»
- ✅ **Wow:** кто-то предложил скинуть денег / купить / интегрировать

**Что мерить:**
- Простой Plausible Analytics (бесплатный self-hosted) или Umami (то же)
- Логи количества сгенерированных PDF в день (без содержимого, только counter)
- Откуда трафик (referrer)

**Не мерить:**
- Время на странице — не показатель для документ-генератора
- Bounce rate — у документ-генератора он естественно высокий

---

## 6. Бонусные фичи (если останется время на день 3 или захочешь развивать)

**Простые (1-2 часа каждая):**
- Дублирование документа («сделать копию» из истории localStorage)
- Шаблоны: «Постоянный клиент», «Разовая услуга», «Договор подряда»
- Импорт/экспорт реквизитов в JSON
- Калькулятор НДС (для тех кто на общем режиме)
- Конвертер валют для счетов в USD/EUR/RUB (курс НБ РК)

**Средние (полдня каждая):**
- Telegram-бот @kzdocsbot — то же самое через TG
- Подпись от руки на PDF (загрузка PNG-подписи)
- Печать ИП (загрузка PNG-печати)
- Multi-line подписи (рядом несколько)

**Сложные (отдельный спринт):**
- Premium-режим: история документов на сервере + регистрация (15$/мес)
- API для интеграции с другими приложениями
- Bulk-генерация из Excel-файла (загрузил список → 100 счетов pack'ом)
- Интеграция с CRM (Bitrix24, AmoCRM)

---

## 7. Имя и домен

**Идеи названия:**
- `schet.kz` — короткий, ясный, но скорее всего занят
- `docs.kz` — точно занят
- `kzdocs.app` / `kzdocs.io` — современно
- `nadoschet.kz` — игра слов «надо счёт»
- `ipdoc.kz` — для ИП документ
- `aktschet.kz` — оба основных документа
- `formaR1.kz` — узнаваемо для бухгалтеров

**Проверить занятость:**
```bash
whois schet.kz
# или на ps.kz через веб
```

**Если не хочешь тратить ₸ на домен сразу** — Railway даёт бесплатно `*.up.railway.app`. Сначала проверь идею, потом купи домен.

---

## 8. Стартовый промпт для Claude Code

После того как создашь репо, дай Claude Code такой промпт:

```
Создай FastAPI приложение для генерации PDF документов для ИП Казахстана.

Документы (на старте — только первый):
1. Счёт на оплату (произвольная форма)
2. Акт выполненных работ (Форма Р-1 утверждённая приказом МФ РК №562)
3. Договор-оферта (упрощённый шаблон для услуг)

Структура: см. KZ_DOCS_PLAN.md в корне (приложи план).

Стек:
- Python 3.12, FastAPI, Pydantic v2
- WeasyPrint для HTML→PDF
- Jinja2 шаблоны для HTML и для PDF
- HTMX + Tailwind через CDN на фронте
- Без БД (stateless)
- localStorage у юзера для сохранения реквизитов

Сегодня нужно сделать:
1. Базовая структура проекта по плану
2. Pydantic-схемы Seller, Buyer, LineItem, InvoiceRequest 
   с валидаторами для ИИН (12 цифр + checksum), 
   ИИК (KZ + 18 цифр + IBAN-mod97), 
   БИК (8 символов, позиция 4-5 = "KZ")
3. Endpoint POST /api/generate/invoice
4. HTML-шаблон счёта на оплату с таблицей позиций, 
   шапкой реквизитов банка, итогами и подписями
5. Форматирование: деньги "150 000,00 ₸", даты "21 мая 2026 г.", 
   сумма прописью на русском (через num2words или функцию)
6. CSS под печать A4, шрифт Inter с кириллицей
7. Простой smoke-test что PDF генерится и не пустой

Не делай: фронтенд-форму, акт, оферту, деплой — это позже.
```

---

## 9. Чек-лист перед публикацией

- [ ] Все три документа генерятся
- [ ] PDF выглядит профессионально (открыл на маке, на windows, на телефоне)
- [ ] Формы работают на мобилке (адаптив)
- [ ] localStorage сохраняет реквизиты продавца
- [ ] Валидация ИИН/ИИК/БИК работает на клиенте + бэке
- [ ] Сумма прописью корректная (проверь на 3-5 примерах)
- [ ] Дисклеймер про ЭСФ виден в подвале
- [ ] Privacy policy: «Данные не сохраняются на сервере»
- [ ] SEO: title, description, OG-теги, sitemap, robots
- [ ] Analytics подключен
- [ ] Rate limit на endpoint'ах
- [ ] HTTPS работает
- [ ] Домен или поддомен Railway работает
- [ ] 404 страница оформлена
- [ ] Favicon
- [ ] Open Graph картинка
- [ ] README на GitHub с описанием
- [ ] LICENSE (MIT)

---

## 10. Что НЕ делать на пет-проекте

- ❌ **Auth/регистрация** — режет скорость в 2 раза, юзеры не любят
- ❌ **Платежи** — отдельный спринт, ладно если будет
- ❌ **БД** — без неё проще и быстрее
- ❌ **Микросервисы** — это пет, не Netflix
- ❌ **Сложный CI/CD** — Railway деплоит из main на push, этого хватит
- ❌ **Полный test coverage** — тесты только на critical path (валидаторы, PDF-генерация)
- ❌ **TypeScript на фронте** — HTMX + vanilla JS быстрее для пета
- ❌ **Custom UI library** — Tailwind решает

---

## Стартуем?

Если план зашёл — следующие шаги:

1. **Создай репо** на GitHub: `kz-docs` или своё имя
2. **Закинь этот файл** в корень как `PLAN.md`
3. **Зарегистрируй домен** (опционально, можно потом)
4. **Дай Claude Code стартовый промпт** из секции 8
5. **Начинай День 1, час 1**

Если на каком-то шаге застрянешь — кидай ошибку, разберём.
