import streamlit as st
import requests
from streamlit_extras.metric_cards import style_metric_cards

BACKEND_URL = "http://127.0.0.1:8000"

# Page Configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for a pleasant, professional color theme
st.markdown("""
<style>
    :root{
        --bg: #f6f8fb;
        --card: #ffffff;
        --muted: #eef2f7;
        --accent-start: #0f172a; /* deep navy */
        --accent-end: #2563eb;   /* royal blue */
        --accent: #06b6d4;       /* cyan/teal */
        --text: #0b2545;
    }

    body, .main, .block-container {
        background: var(--bg) !important;
        color: var(--text) !important;
    }

    .main-header {
        text-align: center;
        padding: 24px 0;
        background: linear-gradient(135deg, var(--accent-start) 0%, var(--accent-end) 100%);
        color: white;
        border-radius: 12px;
        margin-bottom: 30px;
        box-shadow: 0 6px 18px rgba(11,37,69,0.12);
    }

    .section-container {
        background: var(--card);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 6px solid var(--accent-end);
        box-shadow: 0 4px 10px rgba(11,37,69,0.04);
    }

    .answer-container {
        background: linear-gradient(180deg, #eef9fb 0%, #ffffff 100%);
        padding: 20px;
        border-radius: 10px;
        border-left: 6px solid var(--accent);
        margin-top: 20px;
        box-shadow: 0 4px 14px rgba(6,182,212,0.08);
    }

    .stButton > button {
        background: linear-gradient(135deg, var(--accent-end) 0%, var(--accent) 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 28px;
        font-size: 16px;
        font-weight: 600;
        box-shadow: 0 6px 18px rgba(37,99,235,0.18);
        transition: transform .18s ease, box-shadow .18s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(37,99,235,0.22);
    }

    h1, h2, h3 { color: var(--text); margin: 0 0 8px 0; }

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
