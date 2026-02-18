import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from backend.vector_store import get_retriever

# Load environment variables
load_dotenv()

# -------------------------
# 1️⃣ Get retriever from vector_store
# -------------------------
retriever = get_retriever()

# -------------------------
# 2️⃣ Initialize Groq LLM
# -------------------------
llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0
)

# -------------------------
# 3️⃣ Prompt Template
# -------------------------
prompt = ChatPromptTemplate.from_template("""
You are an assistant for question-answering tasks.
Use the following retrieved context to answer the question.
If you don't know the answer, say you don't know.

Context:
{context}

Question:
{question}

Answer:
""")

# -------------------------
# 4️⃣ RAG Chain
# -------------------------
rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
)

# -------------------------
# 5️⃣ Function for FastAPI
# -------------------------
def get_answer(query: str):
    response = rag_chain.invoke(query)
    return response.content
