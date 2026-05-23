"""Pydantic-схемы для документов KZ Docs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator

from app.validators import validate_bik, validate_iik, validate_iin


def _blank_to_none(value: object) -> object:
    if isinstance(value, str) and value.strip() == "":
        return None
    return value


class Seller(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=200)
    iin: str
    bin: str | None = None
    bank_name: str = Field(..., min_length=1, max_length=200)
    bik: str
    iik: str
    kbe: str = Field(default="19")
    address: str = Field(..., min_length=1, max_length=300)
    phone: str | None = None
    email: EmailStr | None = None

    @field_validator("bin", "phone", "email", mode="before")
    @classmethod
    def _empty_str_to_none(cls, v: object) -> object:
        return _blank_to_none(v)

    @field_validator("iin")
    @classmethod
    def _check_iin(cls, v: str) -> str:
        if not validate_iin(v):
            raise ValueError("Некорректный ИИН: должно быть 12 цифр с контрольным разрядом")
        return v

    @field_validator("bin")
    @classmethod
    def _check_bin(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if not validate_iin(v):
            raise ValueError("Некорректный БИН: должно быть 12 цифр с контрольным разрядом")
        return v

    @field_validator("iik", mode="before")
    @classmethod
    def _normalize_iik(cls, v: object) -> object:
        if isinstance(v, str):
            return v.replace(" ", "").upper()
        return v

    @field_validator("iik")
    @classmethod
    def _check_iik(cls, v: str) -> str:
        if not validate_iik(v):
            raise ValueError("Некорректный ИИК: KZ + 18 знаков, IBAN mod97")
        return v

    @field_validator("bik", mode="before")
    @classmethod
    def _normalize_bik(cls, v: object) -> object:
        if isinstance(v, str):
            return v.replace(" ", "").upper()
        return v

    @field_validator("bik")
    @classmethod
    def _check_bik(cls, v: str) -> str:
        if not validate_bik(v):
            raise ValueError("Некорректный БИК: 8 символов, позиция 5-6 = 'KZ'")
        return v

    @field_validator("kbe")
    @classmethod
    def _check_kbe(cls, v: str) -> str:
        if not v.isdigit() or len(v) != 2:
            raise ValueError("КБЕ должен быть 2 цифры")
        return v


class Buyer(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=200)
    bin_or_iin: str
    address: str = Field(..., min_length=1, max_length=300)

    @field_validator("bin_or_iin")
    @classmethod
    def _check(cls, v: str) -> str:
        if not validate_iin(v):
            raise ValueError("Некорректный БИН/ИИН покупателя")
        return v


class LineItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=300)
    quantity: Decimal = Field(..., gt=Decimal(0))
    unit: str = Field(..., min_length=1, max_length=20)
    price: Decimal = Field(..., ge=Decimal(0))

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total(self) -> Decimal:
        return (self.quantity * self.price).quantize(Decimal("0.01"))


class _DocWithItems(BaseModel):
    """Общая логика подсчёта итогов для документов с таблицей позиций."""

    items: list[LineItem]
    with_vat: bool
    vat_rate: Decimal

    @computed_field  # type: ignore[prop-decorator]
    @property
    def subtotal(self) -> Decimal:
        return sum((i.total for i in self.items), start=Decimal(0)).quantize(Decimal("0.01"))

    @computed_field  # type: ignore[prop-decorator]
    @property
    def vat_amount(self) -> Decimal:
        if not self.with_vat:
            return Decimal("0.00")
        return (self.subtotal * self.vat_rate / Decimal(100)).quantize(Decimal("0.01"))

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total(self) -> Decimal:
        return (self.subtotal + self.vat_amount).quantize(Decimal("0.01"))


class InvoiceRequest(_DocWithItems):
    seller: Seller
    buyer: Buyer
    invoice_number: str = Field(..., min_length=1, max_length=50)
    invoice_date: date
    basis: str = Field(default="Согласно устной договорённости", max_length=300)
    items: list[LineItem] = Field(..., min_length=1, max_length=200)
    payment_due: date | None = None
    with_vat: bool = False
    vat_rate: Decimal = Field(default=Decimal("12"), ge=0, le=100)


class ActRequest(_DocWithItems):
    seller: Seller
    buyer: Buyer
    act_number: str = Field(..., min_length=1, max_length=50)
    act_date: date
    contract_ref: str = Field(..., min_length=1, max_length=300)
    items: list[LineItem] = Field(..., min_length=1, max_length=200)
    with_vat: bool = False
    vat_rate: Decimal = Field(default=Decimal("12"), ge=0, le=100)
    no_complaints: bool = True


class OfferRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    seller: Seller
    subject: str = Field(..., min_length=2, max_length=500)
    services: list[str] = Field(..., min_length=1, max_length=50)
    price_terms: str = Field(..., min_length=2, max_length=2000)
    payment_method: str = Field(..., min_length=2, max_length=1000)
    delivery_terms: str = Field(..., min_length=2, max_length=2000)
    offer_date: date
