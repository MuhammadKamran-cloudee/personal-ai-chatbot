
import streamlit as st

st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My Personal AI Assistant")

st.write("Welcome! Your personal AI chatbot is ready.")

question = st.chat_input("Ask me anything...")

if question:
    st.chat_message("user").write(question)
    st.chat_message("assistant").write(
        "Hello! I received your question: " + question
    )
