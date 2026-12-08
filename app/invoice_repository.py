from sqlalchemy import text

from app.database import engine
from models import VerifiedInvoice


class DuplicateInvoiceError(Exception):
    pass


def save_invoice(invoice: VerifiedInvoice):

    with engine.begin() as connection:

        # Find or create the vendor
        vendor_id = connection.execute(
            text("""
                INSERT INTO public.vendors (name)
                VALUES (:name)
                ON CONFLICT (lower(btrim(name)))
                DO UPDATE SET name = vendors.name
                RETURNING id
            """),
            {"name": invoice.vendor_name.strip()}
        ).scalar_one()

        # Insert the verified invoice
        result = connection.execute(
            text("""
                INSERT INTO public.invoices (
                    vendor_id,
                    invoice_number,
                    total_amount,
                    due_date,
                    currency,
                    source_filename,
                    review_status,
                    payment_status,
                    verified_at
                )
                VALUES (
                    :vendor_id,
                    :invoice_number,
                    :total_amount,
                    :due_date,
                    :currency,
                    :source_filename,
                    'verified',
                    'unpaid',
                    NOW()
                )
                ON CONFLICT (
                    vendor_id,
                    lower(btrim(invoice_number))
                )
                DO NOTHING
                RETURNING id
            """),
            {
                "vendor_id": vendor_id,
                "invoice_number": invoice.invoice_number.strip(),
                "total_amount": invoice.total_amount,
                "due_date": invoice.due_date,
                "currency": invoice.currency,
                "source_filename": invoice.source_filename
            }
        )

        invoice_id = result.scalar_one_or_none()

        if invoice_id is None:
            raise DuplicateInvoiceError(
                "This invoice already exists for this vendor."
            )

        return {
            "id": str(invoice_id),
            "message": "Invoice saved successfully"
        }


def get_invoices():

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    i.id,
                    v.name AS vendor_name,
                    i.invoice_number,
                    i.total_amount,
                    i.paid_amount,
                    i.total_amount - i.paid_amount AS remaining_balance,
                    i.currency,
                    i.due_date,
                    i.review_status,
                    i.payment_status,
                    i.created_at
                FROM public.invoices i
                JOIN public.vendors v
                    ON i.vendor_id = v.id
                ORDER BY i.created_at DESC
            """)
        )

        return [dict(row) for row in result.mappings()]