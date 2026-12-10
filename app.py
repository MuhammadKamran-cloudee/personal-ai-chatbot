
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My Personal AI Assistant")
st.write("Welcome! Your personal AI assistant is ready.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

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
                api_key=st.secrets["GROQ_API_KEY"],
                base_url="https://api.groq.com/openai/v1"
            )

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful personal AI assistant. "
                            "Explain things in simple language and provide "
                            "step-by-step guidance. Help with SQL, PL/SQL, "
                            "documents and general questions. Reply in "
                            "the language the user prefers."
                        )
                    }
                ] + st.session_state.messages
            )

            answer = response.choices[0].message.content
            st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Error: {e}")
