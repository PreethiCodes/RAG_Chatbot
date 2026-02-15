from fastapi import FastAPI
from pydantic import BaseModel
from backend.rag_pipeline import get_answer

app = FastAPI()

class QueryRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_question(request: QueryRequest):
    answer = get_answer(request.question)
    return {"answer": answer}
