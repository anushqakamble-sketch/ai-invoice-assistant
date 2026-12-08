from uuid import UUID

from sqlalchemy import text

from app.database import engine
from models import Payment


class InvoiceNotFoundError(Exception):
    pass


def record_payment(invoice_id: UUID, payment: Payment):

    with engine.begin() as connection:

        # Check whether the invoice exists
        invoice = connection.execute(
            text("""
                SELECT id
                FROM public.invoices
                WHERE id = :invoice_id
                FOR UPDATE
            """),
            {"invoice_id": invoice_id}
        ).scalar_one_or_none()

        if invoice is None:
            raise InvoiceNotFoundError("Invoice not found")

        # Record payment
        payment_id = connection.execute(
            text("""
                INSERT INTO public.payments (
                    invoice_id,
                    amount,
                    payment_date,
                    payment_method,
                    reference_number,
                    notes
                )
                VALUES (
                    :invoice_id,
                    :amount,
                    :payment_date,
                    :payment_method,
                    :reference_number,
                    :notes
                )
                RETURNING id
            """),
            {
                "invoice_id": invoice_id,
                **payment.model_dump()
            }
        ).scalar_one()

        # Retrieve the automatically updated invoice
        updated_invoice = connection.execute(
            text("""
                SELECT
                    total_amount,
                    paid_amount,
                    total_amount - paid_amount AS remaining_balance,
                    currency,
                    payment_status
                FROM public.invoices
                WHERE id = :invoice_id
            """),
            {"invoice_id": invoice_id}
        ).mappings().one()

        return {
            "payment_id": str(payment_id),
            "message": "Payment recorded successfully",
            **dict(updated_invoice)
        }


def get_payments(invoice_id: UUID):

    with engine.connect() as connection:

        invoice = connection.execute(
            text("""
                SELECT id
                FROM public.invoices
                WHERE id = :invoice_id
            """),
            {"invoice_id": invoice_id}
        ).scalar_one_or_none()

        if invoice is None:
            raise InvoiceNotFoundError("Invoice not found")

        result = connection.execute(
            text("""
                SELECT *
                FROM public.payments
                WHERE invoice_id = :invoice_id
                ORDER BY payment_date DESC, created_at DESC
            """),
            {"invoice_id": invoice_id}
        )

        return [dict(row) for row in result.mappings()]