from fastapi import FastAPI, UploadFile, File
import shutil
import os
from pydantic import BaseModel
from core.ingestion import ingest_file
from core.generation import get_rag_chain

app = FastAPI(title="Ask My Docs API")

os.makedirs("uploads", exist_ok=True)

class QueryRequest(BaseModel):
    query: str

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Trigger ingestion
    try:
        chunks = ingest_file(file_path)
        
        # Rebuild BM25 index on upload
        from core.retrieval import save_bm25_index
        from core.retrieval import get_chroma_vectorstore
        from langchain_core.documents import Document
        
        vectorstore = get_chroma_vectorstore()
        all_docs = vectorstore.get()
        
        docs = []
        if all_docs['documents']:
            docs = [Document(page_content=doc, metadata=meta) 
                   for doc, meta in zip(all_docs['documents'], all_docs['metadatas'])]
            save_bm25_index(docs)
        
        return {"message": f"Successfully ingested {file.filename}, created {len(chunks)} chunks."}
    except Exception as e:
        return {"error": str(e)}

@app.post("/query")
async def query_docs(request: QueryRequest):
    try:
        chain = get_rag_chain()
        response = chain.invoke({"input": request.query})
        
        # Extract citations
        sources = []
        for doc in response['context']:
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', 'N/A')
            sources.append(f"{source} (Page {page})")
            
        return {
            "answer": response['answer'],
            "sources": list(set(sources))
        }
    except Exception as e:
        import traceback
        return {"error": traceback.format_exc()}
