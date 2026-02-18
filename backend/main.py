from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import os

from backend.rag_pipeline import get_answer
from backend.upload_pdf import ingest_pdf   # we’ll create this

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
# Upload PDF Endpoint
# ------------------------
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    result = ingest_pdf(file)
    return result


# ------------------------
# Ask Question Endpoint
# ------------------------
@app.post("/ask")
def ask_question(request: QueryRequest):
    answer = get_answer(request.question)
    return {"answer": answer}
