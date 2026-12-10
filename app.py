import streamlit as st
from openai import OpenAI
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
from io import BytesIO

st.set_page_config(
    page_title="My Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My Personal AI Assistant")
st.write("Ask questions or upload multiple documents.")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_names" not in st.session_state:
    st.session_state.document_names = []

if "file_signature" not in st.session_state:
    st.session_state.file_signature = None

# Multiple document upload
st.sidebar.header("📁 Upload Documents")

uploaded_files = st.sidebar.file_uploader(
    "Select multiple PDF, Word or Excel files",
    type=["pdf", "docx", "xlsx"],
    accept_multiple_files=True
)

if uploaded_files:
    signature = tuple(
        (f.name, f.size) for f in uploaded_files
    )

    if signature != st.session_state.file_signature:
        combined_text = ""
        document_names = []

        for uploaded_file in uploaded_files:
            try:
                file_bytes = uploaded_file.getvalue()
                text = ""

                if uploaded_file.name.lower().endswith(".pdf"):
                    reader = PdfReader(BytesIO(file_bytes))
                    for page in reader.pages:
                        text += (page.extract_text() or "") + "\n"

                elif uploaded_file.name.lower().endswith(".docx"):
                    doc = Document(BytesIO(file_bytes))
                    for paragraph in doc.paragraphs:
                        text += paragraph.text + "\n"

                elif uploaded_file.name.lower().endswith(".xlsx"):
                    workbook = load_workbook(
                        BytesIO(file_bytes),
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

                if text.strip():
                    combined_text += (
                        f"\n\nDOCUMENT: {uploaded_file.name}\n{text}"
                    )
                    document_names.append(uploaded_file.name)
                else:
                    st.sidebar.warning(
                        f"No readable text: {uploaded_file.name}"
                    )

            except Exception as e:
                st.sidebar.error(
                    f"Error in {uploaded_file.name}: {e}"
                )

        st.session_state.document_text = combined_text[:40000]
        st.session_state.document_names = document_names
        st.session_state.file_signature = signature

        if document_names:
            st.sidebar.success(
                f"{len(document_names)} document(s) uploaded!"
            )

if st.session_state.document_names:
    st.sidebar.write("**Uploaded Documents:**")
    for name in st.session_state.document_names:
        st.sidebar.write("📄 " + name)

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

            system_prompt = """
            You are a helpful personal AI assistant.

            Language rules:
            - If user writes in Roman Urdu, reply in Roman Urdu.
            - If user writes in English, reply in English.
            - Explain technical topics in simple language.
            - Give step-by-step instructions.
            - Help with SQL, PL/SQL, MAXIMO and Siebel.

            Document rules:
            - Use all uploaded documents when answering.
            - Mention the document name when relevant.
            - Explain procedures step by step.
            - If information is missing, clearly say so.
            - Never invent information.
            """

            if st.session_state.document_text:
                system_prompt += (
                    "\n\nUPLOADED DOCUMENTS:\n"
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
