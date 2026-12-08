import logging

from uuid import UUID
from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models import Payment
from app.payment_repository import (
    record_payment,
    get_payments,
    InvoiceNotFoundError
)

router = APIRouter(
    prefix="/invoices",
    tags=["Payments"]
)

logger = logging.getLogger(__name__)


@router.post("/{invoice_id}/payments", status_code=201)
def create_payment(invoice_id: UUID, payment: Payment):

    try:
        return record_payment(invoice_id, payment)

    except InvoiceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    except IntegrityError as e:

        if getattr(e.orig, "sqlstate", None) == "23514":
            raise HTTPException(
                status_code=409,
                detail="Payment exceeds the remaining balance or invoice is not verified."
            )

        logger.error("Payment integrity error")

        raise HTTPException(
            status_code=500,
            detail="Payment could not be recorded"
        )

    except SQLAlchemyError:
        logger.error("Payment database error")

        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


@router.get("/{invoice_id}/payments")
def list_payments(invoice_id: UUID):

    try:
        return get_payments(invoice_id)

    except InvoiceNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    except SQLAlchemyError:
        logger.error("Payment retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve payments"
        )