import streamlit as st
import requests

from datetime import date
from decimal import Decimal
from api_client import get_invoices

st.title("📊 Financial Dashboard")
st.caption("Monitor invoices and outstanding payments")


try:
    invoices = get_invoices()

except requests.RequestException:
    st.error("Unable to retrieve invoice records.")
    st.stop()


today = date.today()

paid = [
    i for i in invoices
    if i["payment_status"] == "paid"
]

pending = [
    i for i in invoices
    if i["payment_status"] in ["unpaid", "partial"]
]

overdue = [
    i for i in pending
    if i["due_date"]
    and date.fromisoformat(i["due_date"]) < today
    and Decimal(str(i["remaining_balance"])) > 0
]


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Invoices", len(invoices))
col2.metric("Paid Invoices", len(paid))
col3.metric("Pending Invoices", len(pending))
col4.metric("Overdue Invoices", len(overdue))


st.divider()
st.subheader("Outstanding Balances")

balances = {}

for invoice in pending:

    currency = invoice["currency"] or "Unknown"

    balances[currency] = (
        balances.get(currency, Decimal("0"))
        + Decimal(str(invoice["remaining_balance"]))
    )

for currency, amount in balances.items():
    st.metric(f"Outstanding — {currency}", f"{amount:,.2f}")

if not balances:
    st.info("No outstanding balances.")


st.divider()
st.subheader("Payment Status")

st.bar_chart({
    "Unpaid": sum(
        i["payment_status"] == "unpaid"
        for i in invoices
    ),
    "Partial": sum(
        i["payment_status"] == "partial"
        for i in invoices
    ),
    "Paid": len(paid)
})


st.subheader("Overdue Invoices")

if overdue:
    st.dataframe(overdue, hide_index=True)
else:
    st.success("No overdue invoices.")