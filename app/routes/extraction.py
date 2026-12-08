import traceback
import os
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.pdf_parser import extract_text
from app.invoice_extractor import extract_invoice_details
from models import Invoice

router = APIRouter(tags=["Extraction"])


@router.post("/extract", response_model=Invoice)
def extract_invoice(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:

            temp_path = temp_file.name
            temp_file.write(file.file.read())

        invoice_text = extract_text(
            temp_path,
            preserve_layout=True
        )

        if not invoice_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in the PDF"
            )

        invoice_details = extract_invoice_details(invoice_text)

        if invoice_details is None:
            raise HTTPException(
                status_code=422,
                detail="Invoice extraction failed"
            )

        return invoice_details

    except HTTPException:
        raise

    except Exception:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="An unexpected processing error occurred"
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        file.file.close()