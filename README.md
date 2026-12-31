# 📚 AskMyDocs — Production-Grade Hybrid RAG Application

An end-to-end Retrieval-Augmented Generation (RAG) system built with **FastAPI**, **Streamlit**, and **LangChain**, featuring **Hybrid Search (BM25 + Dense ChromaDB)**, **Cohere Reranking**, and **RAGAS automated evaluation**.

---

## 🌟 Key Features

- **Document Ingestion**: Supports multi-page PDFs and text files with intelligent recursive chunking and metadata preservation (source file name, page numbers).
- **Hybrid Retrieval Pipeline**:
  - **Dense Vector Search**: Powered by ChromaDB using HuggingFace `all-MiniLM-L6-v2` embeddings for semantic similarity.
  - **Sparse Keyword Search**: BM25 index for exact phrase and technical keyword matching.
  - **Reciprocal Rank Fusion (RRF)**: Merges sparse and dense search results for high-precision recall.
- **Cross-Encoder Re-ranking**: Uses Cohere's state-of-the-art `rerank-english-v3.0` to filter top-k relevant context chunks and eliminate hallucinations.
- **Generative Synthesis**: Employs Cohere's `command-r-08-2024` with prompt-engineered grounding and citation attribution (source document & page numbers).
- **Microservices Architecture**: Decoupled backend (FastAPI) and frontend (Streamlit) for modularity and independent scaling.
- **Evaluation & Benchmarking**: Scripted evaluation pipeline with **RAGAS** (Faithfulness, Answer Relevance, Context Precision, and Context Recall).

---

## 🏗️ Architecture

```
User Query / PDF Upload
       │
   [Streamlit UI] (app.py)
       │ HTTP REST
   [FastAPI Backend] (api.py)
       ├── Document Ingestion (core/ingestion.py)
       │    └── PyPDFLoader -> RecursiveTextSplitter -> ChromaDB + BM25 Index
       │
       └── Hybrid Retrieval & Generation (core/retrieval.py & core/generation.py)
            ├── Dense Search (ChromaDB)   ──┐
            ├── Sparse Search (BM25)       ──┴──> RRF Score Combination
            ├── Cohere Reranker (Top-K reranking)
            └── Cohere Command-R (LCEL Chain with In-line Citations)
```

---

## 📁 Repository Structure

```
AskMyDocs/
│
├── core/
│   ├── ingestion.py       # PDF/text loading, text splitting, Chroma vectorstore ingestion
│   ├── retrieval.py       # Dense + BM25 hybrid search, RRF merge, and Cohere reranker
│   └── generation.py      # LCEL RAG prompt template and Cohere generation chain
│
├── scripts/
│   └── evaluate.py        # Automated RAGAS evaluation pipeline
│
├── api.py                 # FastAPI backend endpoints (/upload and /query)
├── app.py                 # Streamlit web user interface
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
└── .gitignore             # Git ignore rules for virtualenvs, keys, and DBs
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/AskMyDocs.git
cd AskMyDocs
```

### 2. Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your API tokens:
```bash
cp .env.example .env
```
Inside `.env`:
```env
HUGGINGFACEHUB_API_TOKEN=your_huggingface_token
COHERE_API_KEY=your_cohere_key
```

---

## 💻 Running the Application

Open two terminal windows:

### Terminal 1: Start FastAPI Backend
```bash
uvicorn api:app --reload --port 8000
```
- API Docs available at `http://localhost:8000/docs`

### Terminal 2: Start Streamlit Frontend
```bash
streamlit run app.py
```
- Web UI accessible at `http://localhost:8501`

---

## 📊 Evaluation with RAGAS

To run the automated RAG evaluation benchmark:
```bash
python scripts/evaluate.py
```
Evaluates:
1. **Faithfulness**: Verifies the answer is strictly derived from retrieved context.
2. **Answer Relevance**: Checks whether the generated response directly addresses the query.
3. **Context Precision / Recall**: Measures retrieval accuracy against ground truth documents.

---

## 📜 License
MIT License
