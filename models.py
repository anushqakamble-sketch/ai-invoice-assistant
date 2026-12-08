from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class Invoice(BaseModel):
    vendor_name: str | None = None
    invoice_number: str | None = None
    total_amount: float | None = None
    due_date: date | None = None


class VerifiedInvoice(BaseModel):
    vendor_name: str = Field(min_length=1)
    invoice_number: str = Field(min_length=1)
    total_amount: Decimal = Field(
        ge=0,
        max_digits=14,
        decimal_places=2
    )
    due_date: date | None = None
    currency: str | None = Field(
        default=None,
        pattern=r"^[A-Z]{3}$"
    )
    source_filename: str | None = None

class Payment(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    payment_date: date = Field(default_factory=date.today)
    payment_method: str | None = None
    reference_number: str | None = None
    notes: str | None = None

class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )