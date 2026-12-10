
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My Personal AI Assistant")
st.write("Welcome! Ask me anything.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask me anything...")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            client = OpenAI(
                api_key=st.secrets["OPENAI_API_KEY"]
            )

            response = client.responses.create(
                model="gpt-5.5",
                instructions=(
                    "You are a helpful personal AI assistant. "
                    "Explain answers in simple language and provide "
                    "step-by-step instructions when useful. "
                    "You can help with SQL, PL/SQL, documents and "
                    "general questions. Reply in the language "
                    "the user prefers."
                ),
                input=st.session_state.messages
            )

            answer = response.output_text
            st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Error: {e}")
