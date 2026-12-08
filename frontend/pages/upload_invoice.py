import streamlit as st
import requests
import json
import csv
import io

from datetime import date
from api_client import extract_invoice, save_invoice


st.title("📄 Upload Invoice")
st.caption("Extract, review and save invoice information")


# Session state

if "invoice" not in st.session_state:
    st.session_state.invoice = None

if "verified_invoice" not in st.session_state:
    st.session_state.verified_invoice = None

if "form_version" not in st.session_state:
    st.session_state.form_version = 0


def reset_invoice():
    st.session_state.invoice = None
    st.session_state.verified_invoice = None
    st.session_state.form_version += 1


# Upload invoice

uploaded_file = st.file_uploader(
    "Upload your invoice",
    type=["pdf"],
    on_change=reset_invoice
)


if uploaded_file is not None:

    if st.button("Extract Invoice Details"):

        reset_invoice()

        with st.spinner("Processing your invoice..."):

            try:
                response = extract_invoice(uploaded_file)

                if response.status_code == 200:
                    st.session_state.invoice = response.json()
                    st.success("Invoice processed successfully!")

                else:
                    st.error(response.text)

            except requests.RequestException as e:
                st.error(f"Connection error: {e}")


# Human verification

if uploaded_file is not None and st.session_state.invoice is not None:

    invoice = st.session_state.invoice

    st.subheader("Review Extracted Information")

    st.info(
        "Verify the extracted information against "
        "the original invoice before saving."
    )

    with st.form(
        f"verification_form_{st.session_state.form_version}"
    ):

        vendor_name = st.text_input(
            "Vendor Name",
            value=invoice.get("vendor_name") or ""
        )

        invoice_number = st.text_input(
            "Invoice Number",
            value=invoice.get("invoice_number") or ""
        )

        amount = invoice.get("total_amount")

        total_amount = st.number_input(
            "Total Amount",
            min_value=0.0,
            value=float(amount) if amount is not None else None,
            format="%.2f"
        )

        currency = st.selectbox(
            "Currency",
            ["Unknown", "USD", "INR", "EUR", "GBP", "CAD", "PHP"]
        )

        extracted_date = invoice.get("due_date")

        due_date = st.date_input(
            "Due Date",
            value=date.fromisoformat(extracted_date)
            if extracted_date else None
        )

        submitted = st.form_submit_button(
            "Confirm and Save Invoice"
        )

        if submitted:

            st.session_state.verified_invoice = None

            if (
                not vendor_name.strip()
                or not invoice_number.strip()
                or total_amount is None
            ):
                st.error(
                    "Vendor name, invoice number and "
                    "total amount are required."
                )

            else:

                verified_invoice = {
                    "vendor_name": vendor_name.strip(),
                    "invoice_number": invoice_number.strip(),
                    "total_amount": f"{total_amount:.2f}",
                    "currency": currency if currency != "Unknown" else None,
                    "due_date": due_date.isoformat() if due_date else None,
                    "source_filename": uploaded_file.name
                }

                try:

                    response = save_invoice(verified_invoice)

                    if response.status_code == 201:

                        st.session_state.verified_invoice = verified_invoice

                        st.success(
                            "Invoice verified and saved successfully!"
                        )

                    elif response.status_code == 409:

                        st.warning(
                            "Duplicate invoice detected. "
                            "This invoice already exists."
                        )

                    else:
                        st.error(response.text)

                except requests.RequestException:
                    st.error(
                        "Request failed. Check invoice history "
                        "before attempting to save again."
                    )


# Export saved invoice

if st.session_state.verified_invoice is not None:

    verified = st.session_state.verified_invoice

    st.subheader("Saved Invoice")

    st.json(verified)

    json_data = json.dumps(verified, indent=4)

    csv_buffer = io.StringIO()

    writer = csv.DictWriter(
        csv_buffer,
        fieldnames=verified.keys()
    )

    writer.writeheader()

    # Prevent spreadsheet formulas in exported text fields
    safe_row = {
        key: (
            "'" + value
            if isinstance(value, str)
            and value.lstrip().startswith(("=", "+", "-", "@"))
            else value
        )
        for key, value in verified.items()
    }

    writer.writerow(safe_row)

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download JSON",
            data=json_data,
            file_name="verified_invoice.json",
            mime="application/json"
        )

    with col2:

        st.download_button(
            "Download CSV",
            data=csv_buffer.getvalue(),
            file_name="verified_invoice.csv",
            mime="text/csv"
        )