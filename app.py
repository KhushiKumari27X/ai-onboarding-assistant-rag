from data.employees import generate_employee_data
from dotenv import load_dotenv
import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import logging
from assistant import Assistant
from prompts import SYSTEM_PROMPT, WELCOME_MESSAGE
from langchain_groq import ChatGroq
from gui import AssistantGUI
import tempfile

if __name__ == "__main__":

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    st.set_page_config(page_title="AI Onboarding Assistant", page_icon="🤖", layout="wide")

    @st.cache_data(ttl=3600, show_spinner="Loading Employee Data...")
    def get_user_data():
        return generate_employee_data(1)[0]

    @st.cache_resource(ttl=3600, show_spinner="Loading Vector Store...")
    def init_vector_store(pdf_path):
        try:
            loader = PyPDFLoader(pdf_path)
            docs = loader.load()
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=2000, chunk_overlap=200
            )
            splits = text_splitter.split_documents(docs)

            embedding_function = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

            # Unique temp directory per session/upload — avoids
            # cross-contamination between uploads AND in-memory threading issues
            persist_path = tempfile.mkdtemp()

            vectorstore = Chroma.from_documents(
                documents=splits,
                embedding=embedding_function,
                persist_directory=persist_path,
            )
            return vectorstore
        except Exception as e:
            logging.error(f"Error initializing vector store: {str(e)}")
            st.error(f"Failed to initialize vector store: {str(e)}")
            return None

    customer_data = get_user_data()

    st.sidebar.subheader("Upload Company Policy Document")
    uploaded_file = st.sidebar.file_uploader(
        "Upload a PDF containing your company's policies", type="pdf"
    )

    vector_store = None

    if uploaded_file is not None:
        if "tmp_pdf_path" not in st.session_state:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getbuffer())
                st.session_state.tmp_pdf_path = tmp_file.name

        vector_store = init_vector_store(st.session_state.tmp_pdf_path)
    else:
        st.info("Please upload a company policy PDF in the sidebar to get started.")

    if vector_store is not None:
        if "customer" not in st.session_state:
            st.session_state.customer = customer_data
        if "messages" not in st.session_state:
            st.session_state.messages = [{"role": "ai", "content": WELCOME_MESSAGE}]

        llm = ChatGroq(model="llama-3.3-70b-versatile")

        assistant = Assistant(
            system_prompt=SYSTEM_PROMPT,
            llm=llm,
            message_history=st.session_state.messages,
            employee_information=st.session_state.customer,
            vector_store=vector_store,
        )

        gui = AssistantGUI(assistant)
        gui.render()