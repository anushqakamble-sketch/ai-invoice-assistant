import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from models import VerifiedInvoice
from app.invoice_repository import (
    save_invoice,
    get_invoices,
    DuplicateInvoiceError
)

router = APIRouter(prefix="/invoices", tags=["Invoices"])

logger = logging.getLogger(__name__)


@router.post("", status_code=201)
def create_invoice(invoice: VerifiedInvoice):

    if not invoice.vendor_name.strip() or not invoice.invoice_number.strip():
        raise HTTPException(
            status_code=422,
            detail="Vendor and invoice number cannot be blank"
        )

    try:
        return save_invoice(invoice)

    except DuplicateInvoiceError as e:
        raise HTTPException(
            status_code=409,
            detail=str(e)
        )

    except SQLAlchemyError:
        logger.error("Database invoice save failed")
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


@router.get("")
def list_invoices():

    try:
        return get_invoices()

    except SQLAlchemyError:
        logger.error("Database invoice retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve invoices"
        )