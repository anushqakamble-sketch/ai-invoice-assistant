import streamlit as st
import requests

from api_client import get_invoices

st.title("📋 Invoice History")

try:
    invoices = get_invoices()

except requests.RequestException:
    st.error("Unable to retrieve invoice history.")
    st.stop()


if not invoices:
    st.info("No saved invoices found.")
    st.stop()


col1, col2 = st.columns(2)

with col1:
    search = st.text_input(
        "Search by vendor or invoice number"
    )

with col2:
    payment_filter = st.selectbox(
        "Payment Status",
        ["All", "unpaid", "partial", "paid"]
    )


filtered = [
    invoice for invoice in invoices
    if (
        search.lower() in invoice["vendor_name"].lower()
        or search.lower() in invoice["invoice_number"].lower()
    )
    and (
        payment_filter == "All"
        or invoice["payment_status"] == payment_filter
    )
]

st.metric("Matching Invoices", len(filtered))

st.dataframe(
    filtered,
    hide_index=True,
    column_config={
        "total_amount": st.column_config.NumberColumn(
            "Total Amount",
            format="%.2f"
        ),
        "paid_amount": st.column_config.NumberColumn(
            "Amount Paid",
            format="%.2f"
        ),
        "remaining_balance": st.column_config.NumberColumn(
            "Remaining Balance",
            format="%.2f"
        )
    }
)