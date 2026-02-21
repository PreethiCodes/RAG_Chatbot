from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import os

from backend.rag_pipeline import get_answer
from backend.upload_documents import ingest_document

app = FastAPI()

# Ensure folders exist
os.makedirs("backend/uploads", exist_ok=True)
os.makedirs("backend/chroma_db", exist_ok=True)


# ------------------------
# Request Model
# ------------------------
class QueryRequest(BaseModel):
    question: str


# ------------------------
# Upload Document Endpoint (PDF, PPT, Images, Text)
# ------------------------
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and ingest documents.
    Supports: PDF, PPTX (PowerPoint), Images (JPG, PNG, etc.), Text files (TXT, MD, DOC, DOCX)
    """
    result = ingest_document(file)
    return result


# ------------------------
# Ask Question Endpoint
# ------------------------
@app.post("/ask")
def ask_question(request: QueryRequest):
    answer = get_answer(request.question)
    return {"answer": answer}
