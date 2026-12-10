import streamlit as st
from openai import OpenAI
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook

st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My Personal AI Assistant")
st.write("Ask questions or upload your documents.")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_name" not in st.session_state:
    st.session_state.document_name = ""

# Document upload
st.sidebar.header("📁 Upload Documents")

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF, Word or Excel",
    type=["pdf", "docx", "xlsx"]
)

if uploaded_file:
    if st.session_state.document_name != uploaded_file.name:
        try:
            text = ""

            if uploaded_file.name.endswith(".pdf"):
                reader = PdfReader(uploaded_file)
                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"

            elif uploaded_file.name.endswith(".docx"):
                doc = Document(uploaded_file)
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"

            elif uploaded_file.name.endswith(".xlsx"):
                workbook = load_workbook(
                    uploaded_file,
                    data_only=True,
                    read_only=True
                )

                for sheet in workbook.worksheets:
                    text += f"\nSheet: {sheet.title}\n"
                    for row in sheet.iter_rows(values_only=True):
                        text += " | ".join(
                            str(cell) if cell is not None else ""
                            for cell in row
                        ) + "\n"

            st.session_state.document_text = text[:20000]
            st.session_state.document_name = uploaded_file.name

            if text.strip():
                st.sidebar.success("Document uploaded successfully!")
            else:
                st.sidebar.warning(
                    "No readable text found in this document."
                )

        except Exception as e:
            st.sidebar.error(f"Document error: {e}")

if st.session_state.document_name:
    st.sidebar.info(
        f"Current document: {st.session_state.document_name}"
    )

    if st.sidebar.button("Remove document"):
        st.session_state.document_text = ""
        st.session_state.document_name = ""
        st.rerun()

# Display chat history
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
                api_key=st.secrets["GROQ_API_KEY"],
                base_url="https://api.groq.com/openai/v1"
            )

            system_prompt = """
            You are a helpful personal AI assistant.

            Language rules:
            - If the user writes in Roman Urdu, reply in Roman Urdu.
            - If the user writes in English, reply in English.
            - Explain technical topics in simple language.
            - Give step-by-step instructions when useful.
            - Help with SQL, PL/SQL, MAXIMO, Siebel and general topics.

            Document rules:
            - If a document is provided, answer using its content.
            - Explain document procedures step by step.
            - If information is missing, clearly say so.
            - Do not invent information.
            """

            if st.session_state.document_text:
                system_prompt += (
                    "\n\nUploaded document: "
                    + st.session_state.document_name
                    + "\n\nDocument content:\n"
                    + st.session_state.document_text
                )

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": system_prompt}
                ] + st.session_state.messages
            )

            answer = response.choices[0].message.content

            st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Error: {e}")
