import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Ask My Docs", layout="wide")
st.title("📚 Ask My Docs - Intelligent RAG System")

st.sidebar.header("1. Upload Documents")
uploaded_file = st.sidebar.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])

if st.sidebar.button("Ingest Document"):
    if uploaded_file is not None:
        with st.spinner("Uploading and indexing..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            try:
                response = requests.post(f"{API_URL}/upload", files=files)
                if response.status_code == 200:
                    data = response.json()
                    if "error" in data:
                        st.sidebar.error(data["error"])
                    else:
                        st.sidebar.success(data.get("message"))
                else:
                    st.sidebar.error("Error during ingestion.")
            except requests.exceptions.ConnectionError:
                st.sidebar.error("Could not connect to FastAPI server. Is it running?")
    else:
        st.sidebar.warning("Please select a file first.")

st.header("2. Ask Questions")
query = st.text_input("Enter your question based on the ingested documents:")

if st.button("Ask"):
    if query:
        with st.spinner("Generating answer..."):
            try:
                response = requests.post(f"{API_URL}/query", json={"query": query})
                if response.status_code == 200:
                    data = response.json()
                    if "error" in data:
                        st.error(f"Error: {data['error']}")
                    else:
                        st.write("### Answer")
                        st.write(data["answer"])
                        st.write("### Sources")
                        for source in data.get("sources", []):
                            st.write(f"- {source}")
                else:
                    st.error("Error connecting to the API.")
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to FastAPI server. Is it running?")
    else:
        st.warning("Please enter a question.")
