import streamlit as st
import requests
from streamlit_extras.metric_cards import style_metric_cards

BACKEND_URL = "http://127.0.0.1:8000"

# Page Configuration
st.set_page_config(
    page_title="RAG PDF Chatbot",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 20px 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .section-container {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 4px solid #667eea;
    }
    .answer-container {
        background: #e8f4f8;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #0088cc;
        margin-top: 20px;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 10px 30px;
        font-size: 16px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: scale(1.05);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>📄 RAG PDF Chatbot</h1>
    <p>Upload PDFs and get instant answers powered by AI</p>
</div>
""", unsafe_allow_html=True)

# Create two columns
col1, col2 = st.columns([1, 1], gap="large")

# ============== LEFT COLUMN - UPLOAD ==============
with col1:
    st.markdown("""
    <div class="section-container">
        <h2>📤 Upload PDF</h2>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", key="pdf_uploader")
    
    if uploaded_file is not None:
        col_a, col_b = st.columns([3, 1])
        
        with col_a:
            st.info(f"📎 File: {uploaded_file.name}")
            st.text(f"Size: {uploaded_file.size / 1024 / 1024:.2f} MB")
        
        with col_b:
            if st.button("Upload", key="upload_btn", use_container_width=True):
                with st.spinner("Processing PDF..."):
                    files = {"file": uploaded_file}
                    response = requests.post(f"{BACKEND_URL}/upload", files=files)

                    if response.status_code == 200:
                        st.success("✅ PDF uploaded successfully!")
                        st.balloons()
                    else:
                        st.error("❌ Failed to upload PDF.")

# ============== RIGHT COLUMN - QUESTION ==============
with col2:
    st.markdown("""
    <div class="section-container">
        <h2>💬 Ask a Question</h2>
    </div>
    """, unsafe_allow_html=True)
    
    question = st.text_area("Enter your question about the PDF:", height=100, placeholder="E.g., What are the main topics discussed?")
    
    col_x, col_y, col_z = st.columns([1, 1, 1])
    with col_y:
        ask_button = st.button("🔍 Ask", key="ask_btn", use_container_width=True)

if ask_button and question:
    with st.spinner("Finding the answer..."):
        response = requests.post(
            f"{BACKEND_URL}/ask",
            json={"question": question}
        )

        if response.status_code == 200:
            answer = response.json()["answer"]
            st.markdown("""
            <div class="answer-container">
                <h3>✨ Answer:</h3>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(answer)
        else:
            st.error("❌ Error getting answer. Please try again.")
elif ask_button and not question:
    st.warning("⚠️ Please enter a question first!")
