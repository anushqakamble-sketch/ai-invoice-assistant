import streamlit as st
import requests

from api_client import ask_assistant


st.title("🤖 AI Financial Assistant")

st.caption(
    "Ask questions about your invoices, "
    "payment history and outstanding balances."
)


if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []


if st.button("Clear Conversation"):
    st.session_state.chat_messages = []
    st.rerun()


# Suggested questions

st.subheader("Suggested Questions")

questions = [
    "How many invoices are pending?",
    "How much do we owe this month?",
    "Which invoices are overdue?",
    "Have we paid Union Stores?"
]

selected_question = None

col1, col2 = st.columns(2)

for index, question in enumerate(questions):

    column = col1 if index % 2 == 0 else col2

    with column:
        if st.button(question, key=f"question_{index}"):
            selected_question = question


st.divider()


# Display previous messages

for message in st.session_state.chat_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input

user_input = st.chat_input(
    "Ask me anything about your invoices..."
)

prompt = selected_question or user_input


if prompt:

    st.session_state.chat_messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your financial records..."):

            try:

                answer = ask_assistant(prompt)

                st.markdown(answer)

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.RequestException:
                st.error(
                    "Unable to retrieve an answer. "
                    "Please try again."
                )