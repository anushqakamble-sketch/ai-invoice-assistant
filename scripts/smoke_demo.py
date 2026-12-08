"""Run against a disposable demo stack. Leaves a synthetic invoice and payment."""

import argparse
from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
from uuid import uuid4

import requests
from PIL import Image, ImageDraw, ImageFont


def scanned_invoice(vendor: str, number: str, due_date: str) -> bytes:
    image = Image.new("RGB", (1100, 800), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=44)
    lines = [
        "SUPPLIER INVOICE",
        f"Vendor: {vendor}",
        f"Invoice Number: {number}",
        "Total Due: USD 100.00",
        f"Due Date: {due_date}",
    ]
    for index, line in enumerate(lines):
        draw.text((75, 85 + index * 90), line, fill="black", font=font)
    result = BytesIO()
    image.save(result, format="PDF", resolution=120)
    return result.getvalue()


def expect(response: requests.Response, status: int):
    if response.status_code != status:
        raise RuntimeError(
            f"{response.request.method} {response.url} returned "
            f"{response.status_code}, expected {status}: {response.text[:400]}"
        )
    return response.json()


def smoke(base_url: str):
    base = base_url.rstrip("/")
    expect(requests.get(f"{base}/health", timeout=10), 200)
    vendor = f"Demo Paper {uuid4().hex[:6]}"
    number = "INV-1001"
    due = (date.today() + timedelta(days=30)).isoformat()
    document = scanned_invoice(vendor, number, due)

    extracted = expect(requests.post(
        f"{base}/extract",
        files={"file": ("synthetic-scan.pdf", document, "application/pdf")},
        timeout=120,
    ), 200)
    expected = {
        "vendor_name": vendor,
        "invoice_number": number,
        "total_amount": 100.0,
        "due_date": due,
    }
    for field, value in expected.items():
        if extracted.get(field) != value:
            raise RuntimeError(
                f"Wrong extracted {field}: {extracted.get(field)!r}; expected {value!r}"
            )
    print("OK scanned PDF upload, OCR, and extraction")

    # Simulate the reviewer confirming the original values.
    verified = {
        "vendor_name": vendor,
        "invoice_number": number,
        "total_amount": "100.00",
        "currency": "USD",
        "due_date": due,
        "source_filename": "synthetic-scan.pdf",
    }
    invoices_url = f"{base}/invoices"
    invoice_id = expect(requests.post(invoices_url, json=verified, timeout=20), 201)["id"]
    expect(requests.post(invoices_url, json=verified, timeout=20), 409)
    before = expect(requests.get(invoices_url, timeout=20), 200)
    assert any(row["id"] == invoice_id for row in before)
    print(f"OK verified save, history, and duplicate check for {vendor}")

    payments_url = f"{invoices_url}/{invoice_id}/payments"
    payment = expect(requests.post(payments_url, json={"amount": "25.00"}, timeout=20), 201)
    assert payment["payment_status"] == "partial"
    assert Decimal(str(payment["remaining_balance"])) == Decimal("75.00")
    expect(requests.post(payments_url, json={"amount": "76.00"}, timeout=20), 409)
    assert len(expect(requests.get(payments_url, timeout=20), 200)) == 1
    print("OK payment, balance update, and overpayment rollback")

    result = expect(requests.post(
        f"{base}/assistant",
        json={"question": f"What is the remaining USD balance for {vendor}, invoice {number}?"},
        timeout=120,
    ), 200)
    assert "75" in result["answer"], result
    print(f"OK SQL assistant: {result['answer']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--confirm-demo-db", action="store_true")
    args = parser.parse_args()
    if not args.confirm_demo_db:
        parser.error("Use --confirm-demo-db only with a disposable demo database.")
    smoke(args.api)
