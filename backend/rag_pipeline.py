import os
from dotenv import load_dotenv

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

# Load .env file
load_dotenv()

# -------------------------
# 1️⃣ Embeddings
# -------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -------------------------
# 2️⃣ Load Existing Chroma DB
# -------------------------
persist_directory = "backend/chroma_db"

vectorstore = Chroma(
    persist_directory=persist_directory,
    embedding_function=embeddings
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

# -------------------------
# 3️⃣ Initialize Groq LLM
# -------------------------
llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0
)

# -------------------------
# 4️⃣ Prompt Template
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
# 5️⃣ RAG Chain
# -------------------------
rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
)

# -------------------------
# 6️⃣ Function for FastAPI
# -------------------------
def get_answer(query: str):
    response = rag_chain.invoke(query)
    return response.content
