import os
from fastapi import UploadFile
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
import io

# Lazy imports for optional dependencies
PPTX_AVAILABLE = False
PIL_AVAILABLE = False
PYTESSERACT_AVAILABLE = False
PADDLE_AVAILABLE = False

try:
    from pptx import Presentation
    PPTX_AVAILABLE = True
except ImportError:
    pass

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    pass

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    pass

try:
    from paddleocr import PaddleOCR
    PADDLE_AVAILABLE = True
except ImportError:
    pass

UPLOAD_DIR = "backend/uploads"
CHROMA_DIR = "backend/chroma_db"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHROMA_DIR, exist_ok=True)

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ==========================================
# File Type Detectors
# ==========================================

def get_file_extension(filename: str) -> str:
    """Extract file extension."""
    return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ""

def is_pdf(filename: str) -> bool:
    return get_file_extension(filename) == "pdf"

def is_pptx(filename: str) -> bool:
    return get_file_extension(filename) in ["pptx", "ppt"]

def is_image(filename: str) -> bool:
    return get_file_extension(filename) in ["jpg", "jpeg", "png", "bmp", "gif", "webp"]

def is_text(filename: str) -> bool:
    return get_file_extension(filename) in ["txt", "md", "doc", "docx"]

# ==========================================
# Text Extraction Functions
# ==========================================

def extract_pdf_text(file_path: str) -> list[Document]:
    """Extract text from PDF."""
    loader = PyMuPDFLoader(file_path)
    docs = loader.load()
    return docs

def extract_pptx_text(file_path: str) -> list[Document]:
    """Extract text from PowerPoint files."""
    if not PPTX_AVAILABLE:
        return [Document(
            page_content="[PowerPoint extraction not available. Install python-pptx: pip install python-pptx]",
            metadata={"source": file_path, "file_type": "pptx", "error": True}
        )]
    
    prs = Presentation(file_path)
    text_content = []
    
    for slide_idx, slide in enumerate(prs.slides):
        slide_text = f"--- Slide {slide_idx + 1} ---\n"
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                slide_text += shape.text + "\n"
        text_content.append(slide_text)
    
    # Create a single document per file
    full_text = "\n\n".join(text_content)
    doc = Document(
        page_content=full_text,
        metadata={"source": file_path, "file_type": "pptx"}
    )
    return [doc]

def extract_image_text(file_path: str) -> list[Document]:
    """Extract text from images using OCR with preprocessing."""
    if not PIL_AVAILABLE:
        return [Document(
            page_content="[Image processing not available. Install pillow: pip install pillow]",
            metadata={"source": file_path, "file_type": "image", "error": True}
        )]
    
    text = ""
    
    try:
        # Open and preprocess image for better OCR
        img = Image.open(file_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Increase contrast and resolution for better OCR
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2)  # Increase contrast
        
        # Try pytesseract first
        if PYTESSERACT_AVAILABLE:
            try:
                text = pytesseract.image_to_string(img)
                if text and text.strip():
                    print(f"Pytesseract extracted {len(text)} characters")
                    doc = Document(
                        page_content=text,
                        metadata={"source": file_path, "file_type": "image", "ocr_method": "pytesseract"}
                    )
                    return [doc]
            except Exception as e:
                print(f"Pytesseract failed: {e}")
                text = ""
    except Exception as e:
        print(f"Image preprocessing failed: {e}")
    
    # Fallback to PaddleOCR
    if PADDLE_AVAILABLE and not text:
        try:
            ocr = PaddleOCR(use_angle_cls=True, lang='en')
            result = ocr.ocr(file_path, cls=True)
            
            if result:
                text_lines = []
                for line in result:
                    if line:
                        for word_info in line:
                            text_lines.append(word_info[1][0])
                        text_lines.append("\n")
                
                text = " ".join(text_lines)
                if text and text.strip():
                    print(f"PaddleOCR extracted {len(text)} characters")
                    doc = Document(
                        page_content=text,
                        metadata={"source": file_path, "file_type": "image", "ocr_method": "paddle"}
                    )
                    return [doc]
        except Exception as e:
            print(f"PaddleOCR failed: {e}")
    
    # If no OCR successful, return error message
    error_text = "[Image text extraction failed. The image may not contain readable text, or OCR libraries need configuration.]"
    doc = Document(
        page_content=error_text,
        metadata={"source": file_path, "file_type": "image", "error": True}
    )
    return [doc]

def extract_text_file(file_path: str) -> list[Document]:
    """Extract text from plain text, markdown, or Word-like files."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        content = f"[Error reading file: {e}]"
    
    doc = Document(
        page_content=content,
        metadata={"source": file_path, "file_type": "text"}
    )
    return [doc]

# ==========================================
# Main Ingestion Function
# ==========================================

def ingest_document(file: UploadFile):
    """
    Universal document ingestion function.
    Handles PDF, PPTX, images, and text files.
    """
    filename = file.filename
    file_extension = get_file_extension(filename)
    
    # Validate file type
    supported_types = ["pdf", "pptx", "ppt", "jpg", "jpeg", "png", "bmp", "gif", "webp", "txt", "md", "doc", "docx"]
    if file_extension not in supported_types:
        return {
            "error": f"Unsupported file type: {file_extension}",
            "supported_types": supported_types
        }
    
    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    # Extract text based on file type
    docs = []
    try:
        if is_pdf(filename):
            docs = extract_pdf_text(file_path)
            file_type_label = "PDF"
        elif is_pptx(filename):
            docs = extract_pptx_text(file_path)
            file_type_label = "PowerPoint"
        elif is_image(filename):
            docs = extract_image_text(file_path)
            file_type_label = "Image"
        elif is_text(filename):
            docs = extract_text_file(file_path)
            file_type_label = "Text"
        else:
            return {"error": "Unable to determine file type"}
    except Exception as e:
        return {
            "error": f"Failed to extract text from {file_type_label}: {str(e)}"
        }
    
    if not docs:
        return {
            "error": "No text content extracted from file"
        }
    
    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=300
    )
    chunks = splitter.split_documents(docs)
    
    # Add to vector store
    try:
        # Always clear the vector store before adding new documents
        try:
            vectorstore = Chroma(
                persist_directory=CHROMA_DIR,
                embedding_function=embeddings
            )
            # Try to delete existing collection
            vectorstore._client.delete_collection(name="documents")
        except Exception:
            # Collection doesn't exist yet, that's fine
            pass
        
        # Create new vector store with fresh documents
        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=CHROMA_DIR,
            collection_name="documents"
        )
        
        vectorstore.persist()
    except Exception as e:
        return {
            "error": f"Failed to add documents to vector store: {str(e)}"
        }
    
    return {
        "message": f"{file_type_label} ingested successfully",
        "file_name": filename,
        "file_type": file_type_label,
        "chunks_added": len(chunks)
    }
