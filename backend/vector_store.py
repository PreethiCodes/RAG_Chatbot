"""
Vector store initialization with forward-compatible imports for
HuggingFace embeddings. Prefer `langchain_huggingface` if available
to avoid LangChain deprecation warnings; fall back to previously
used providers when necessary.
"""
CHROMA_DIR = "backend/chroma_db"

try:
    # Preferred new package (requires `pip install langchain-huggingface`)
    from langchain_huggingface import HuggingFaceEmbeddings
    HF_EMBEDDINGS_SOURCE = "langchain_huggingface"
except Exception:
    try:
        # Older compatibility fallback
        from langchain_community.embeddings import HuggingFaceEmbeddings
        HF_EMBEDDINGS_SOURCE = "langchain_community"
    except Exception:
        # Last-resort: try langchain built-in (may be removed in future)
        try:
            from langchain.embeddings import HuggingFaceEmbeddings
            HF_EMBEDDINGS_SOURCE = "langchain"
        except Exception:
            raise ImportError(
                "HuggingFaceEmbeddings not found. Install 'langchain-huggingface' or 'langchain_community'."
            )

from langchain_community.vectorstores import Chroma

# Initialize embeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def get_vectorstore():
    """Return a Chroma vectorstore instance (persistent directory set).

    Uses the `embeddings` instance defined above as the embedding function.
    """
    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embeddings,
        collection_name="documents"
    )


def get_retriever(k: int = 12):
    """Return a retriever configured to return `k` documents.

    Args:
        k: number of documents to retrieve.
    """
    vectorstore = get_vectorstore()
    return vectorstore.as_retriever(search_kwargs={"k": k})
