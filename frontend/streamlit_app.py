import streamlit as st

st.set_page_config(
    page_title="AI Invoice Assistant",
    page_icon="📄",
    layout="wide"
)
st.markdown("""
<style>
    .stAppDeployButton {
        display: none;
    }

    #MainMenu {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("Invoice Assistant")

st.sidebar.caption(
    "Intelligent Accounts Payable Management"
)

navigation = st.navigation([
    st.Page(
        "pages/dashboard.py",
        title="Dashboard",
        icon="📊"
    ),
    st.Page(
        "pages/upload_invoice.py",
        title="Upload Invoice",
        icon="📄"
    ),
    st.Page(
        "pages/invoice_history.py",
        title="Invoice History",
        icon="📋"
    ),
    st.Page(
        "pages/payments.py",
        title="Payments",
        icon="💳"
    ),
    st.Page(
    "pages/assistant.py",
    title="AI Assistant",
    icon="🤖"
    )
])

navigation.run()