import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables import RunnableLambda

from backend.vector_store import get_vectorstore

# Load environment variables
load_dotenv()

# -------------------------
# 1️⃣ Create a lazy retriever that gets documents at query time
# -------------------------
def get_context(query: str):
    """Retrieve context documents for a query."""
    try:
        vectorstore = get_vectorstore()
        
        # Get all documents to check if DB is populated
        try:
            all_docs = vectorstore.get()
            print(f"Total documents in DB: {len(all_docs.get('ids', []))}")
        except:
            pass
        
        retriever = vectorstore.as_retriever(search_kwargs={"k": 12})
        docs = retriever.invoke(query)
        
        print(f"Retrieved {len(docs)} documents for query: {query}")
        
        if not docs:
            return "[No documents found - database may be empty or query doesn't match content]"
        
        # Format docs as context string
        context = "\n\n---\n\n".join([doc.page_content for doc in docs])
        print(f"Context length: {len(context)} characters")
        return context
    except Exception as e:
        print(f"Error in get_context: {e}")
        import traceback
        traceback.print_exc()
        return f"[Error retrieving documents: {str(e)}]"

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
You are a helpful assistant that answers questions about the provided document.
Use the context to provide accurate answers. If you cannot find relevant information in the context, say so clearly.

Context:
{context}

Question:
{question}

Answer:""")

# -------------------------
# 4️⃣ RAG Chain
# -------------------------
rag_chain = (
    {"context": RunnableLambda(get_context), "question": RunnablePassthrough()}
    | prompt
    | llm
)

# -------------------------
# 5️⃣ Function for FastAPI
# -------------------------
def get_answer(query: str):
    response = rag_chain.invoke(query)
    return response.content
