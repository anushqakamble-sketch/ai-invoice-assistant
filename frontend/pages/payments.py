import streamlit as st
import requests

from datetime import date

from api_client import (
    get_invoices,
    record_payment,
    get_payments
)

st.title("💳 Payment Management")

try:
    invoices = get_invoices()

except requests.RequestException:
    st.error("Unable to retrieve invoices.")
    st.stop()


if not invoices:
    st.info("No invoices available.")
    st.stop()


invoice_map = {
    i["id"]: i for i in invoices
}


invoice_id = st.selectbox(
    "Select Invoice",
    options=list(invoice_map.keys()),
    format_func=lambda id: (
        f"{invoice_map[id]['vendor_name']} — "
        f"{invoice_map[id]['invoice_number']}"
    )
)

invoice = invoice_map[invoice_id]
currency = invoice["currency"] or ""
remaining = float(invoice["remaining_balance"])


col1, col2, col3 = st.columns(3)

col1.metric(
    "Invoice Amount",
    f"{currency} {invoice['total_amount']:,.2f}"
)

col2.metric(
    "Paid Amount",
    f"{currency} {invoice['paid_amount']:,.2f}"
)

col3.metric(
    "Remaining Balance",
    f"{currency} {remaining:,.2f}"
)

st.write("Payment Status:", invoice["payment_status"].upper())


if remaining > 0 and invoice["review_status"] == "verified":

    st.subheader("Record Payment")

    with st.form(f"payment_form_{invoice_id}"):

        amount = st.number_input(
            "Payment Amount",
            min_value=0.01,
            max_value=remaining,
            value=remaining,
            format="%.2f"
        )

        payment_date = st.date_input(
            "Payment Date",
            value=date.today()
        )

        method = st.selectbox(
            "Payment Method",
            ["Bank Transfer", "Card", "Cash", "Cheque", "Other"]
        )

        reference = st.text_input("Reference Number")

        notes = st.text_area("Notes")

        submitted = st.form_submit_button(
            "Record Payment"
        )

        if submitted:

            try:
                response = record_payment(
                    invoice_id,
                    {
                        "amount": f"{amount:.2f}",
                        "payment_date": payment_date.isoformat(),
                        "payment_method": method,
                        "reference_number": reference or None,
                        "notes": notes or None
                    }
                )

                if response.status_code == 201:
                    st.session_state.payment_success = True
                    st.rerun()

                elif response.status_code == 409:
                    st.error(response.json()["detail"])

                else:
                    st.error(response.text)

            except requests.RequestException:
                st.error(
                    "Request failed. Check payment history "
                    "before attempting the payment again."
                )

elif remaining == 0:
    st.success("This invoice has no outstanding balance.")


if st.session_state.pop("payment_success", False):
    st.success("Payment recorded successfully!")


st.divider()
st.subheader("Payment History")

try:
    payments = get_payments(invoice_id)

    if payments:
        st.dataframe(payments, hide_index=True)
    else:
        st.info("No payments recorded yet.")

except requests.RequestException:
    st.error("Unable to retrieve payment history.")