import os

import requests

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def extract_invoice(uploaded_file):
    return requests.post(
        f"{BASE_URL}/extract",
        files={
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        },
        timeout=300
    )


def save_invoice(data):
    return requests.post(
        f"{BASE_URL}/invoices",
        json=data,
        timeout=30
    )


def get_invoices():
    response = requests.get(
        f"{BASE_URL}/invoices",
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def record_payment(invoice_id, data):
    return requests.post(
        f"{BASE_URL}/invoices/{invoice_id}/payments",
        json=data,
        timeout=30
    )


def get_payments(invoice_id):
    response = requests.get(
        f"{BASE_URL}/invoices/{invoice_id}/payments",
        timeout=30
    )

    response.raise_for_status()
    return response.json()

def ask_assistant(question):
    response = requests.post(
        f"{BASE_URL}/assistant",
        json={"question": question},
        timeout=120
    )

    response.raise_for_status()
    return response.json()["answer"]
