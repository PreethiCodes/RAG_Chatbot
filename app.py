import streamlit as st
import requests
import json
from datetime import datetime

BACKEND_URL = "http://127.0.0.1:8000"

# Page Configuration
st.set_page_config(
    page_title="ChatGPT-like Document Chat",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Modern ChatGPT-style CSS
st.markdown("""
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    :root {
        --primary: #10a37f;
        --text-primary: #0d0d0d;
        --text-secondary: #565869;
        --bg-primary: #ffffff;
        --bg-secondary: #f7f7f7;
        --border: #d1d5db;
        --border-light: #e5e7eb;
    }

    html, body {
        background: var(--bg-secondary);
        color: var(--text-primary);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        overflow: hidden;
        font-size: 18px;
    }

    p, div, span {
        font-size: 18px !important;
    }

    .main {
        background: transparent !important;
        padding: 0 !important;
    }

    .stApp {
        background: var(--bg-secondary) !important;
    }

    /* Main container */
    .main-container {
        display: flex;
        flex-direction: column;
        height: 100vh;
        background: var(--bg-primary);
    }

    /* Header */
    .header {
        padding: 12px 20px;
        border-bottom: 1px solid var(--border-light);
        background: var(--bg-primary);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .header-title {
        font-size: 20px;
        font-weight: 600;
        color: var(--text-primary);
    }

    .header-subtitle {
        font-size: 15px;
        color: var(--text-secondary);
    }

    .header-info {
        padding: 0 20px;
    }

    /* Chat container */
    .chat-messages {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    /* Message bubbles */
    .message {
        display: flex;
        gap: 12px;
        margin-bottom: 16px;
        animation: fadeIn 0.3s ease-in;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .message.user {
        justify-content: flex-end;
    }

    .message.assistant {
        justify-content: flex-start;
    }

    .message-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;
    }

    .message-avatar.user {
        background: var(--primary);
        color: white;
    }

    .message-avatar.assistant {
        background: var(--bg-secondary);
        color: var(--text-primary);
    }

    .message-bubble {
        max-width: 70%;
        padding: 12px 16px;
        border-radius: 12px;
        word-wrap: break-word;
        line-height: 1.8;
        font-size: 18px;
        color: inherit;
    }

    .message-bubble.user {
        background: var(--primary);
        color: white;
        border-radius: 18px;
    }

    .message-bubble.assistant {
        background: var(--bg-secondary);
        color: var(--text-primary);
        border: 1px solid var(--border-light);
    }

    /* Empty state */
    .empty-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;
        padding: 40px 20px;
        text-align: center;
    }

    .empty-state-icon {
        font-size: 48px;
        margin-bottom: 16px;
    }

    .empty-state-title {
        font-size: 36px;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 8px;
    }

    .empty-state-subtitle {
        font-size: 20px;
        color: var(--text-secondary);
        margin-bottom: 24px;
    }

    /* Input area */
    .input-container {
        padding: 16px 20px 20px;
        border-top: 1px solid var(--border-light);
        background: var(--bg-primary);
        display: flex;
        gap: 12px;
        align-items: flex-end;
    }

    .input-wrapper {
        flex: 1;
        position: relative;
    }

    .stTextArea textarea {
        border: 1px solid var(--border-light) !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        font-size: 18px !important;
        font-family: inherit !important;
        resize: none !important;
        background: var(--bg-secondary) !important;
        color: var(--text-primary) !important;
        max-height: 120px !important;
        line-height: 1.6 !important;
    }

    .stTextArea textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 2px rgba(16, 163, 127, 0.1) !important;
    }

    .send-button {
        padding: 8px 12px;
        background: var(--primary);
        color: white;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.2s;
    }

    .send-button:hover {
        opacity: 0.9;
        transform: scale(1.02);
    }

    /* Upload area */
    .upload-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;
        padding: 40px 20px;
        text-align: center;
    }

    .upload-box {
        border: 2px dashed var(--border);
        border-radius: 12px;
        padding: 24px;
        max-width: 600px;
        background: linear-gradient(135deg, rgba(16, 163, 127, 0.02) 0%, transparent 100%);
    }

    .upload-icon {
        font-size: 48px;
        margin-bottom: 16px;
    }

    .upload-title {
        font-size: 32px;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 8px;
    }

    .upload-subtitle {
        font-size: 20px;
        color: var(--text-secondary);
        margin-bottom: 24px;
    }

    /* File info */
    .file-info {
        background: linear-gradient(135deg, rgba(16, 163, 127, 0.05) 0%, rgba(16, 163, 127, 0.02) 100%);
        border-left: 3px solid var(--primary);
        border-radius: 8px;
        padding: 16px;
        margin: 20px 0;
        font-size: 18px;
        text-align: left;
        line-height: 1.8;
    }

    .file-info-row {
        display: flex;
        justify-content: space-between;
        margin: 4px 0;
    }

    .file-info-label {
        font-weight: 600;
        color: var(--text-primary);
    }

    .file-info-value {
        color: var(--text-secondary);
    }

    /* Buttons */
    .stButton > button {
        background: var(--primary) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 14px 28px !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        width: 100% !important;
        transition: all 0.2s !important;
    }

    .stButton > button:hover {
        opacity: 0.9 !important;
    }

    /* File uploader */
    .stFileUploader section {
        padding: 20px !important;
        border: none !important;
        background: transparent !important;
    }

    /* Alerts */
    .stAlert {
        border-radius: 8px !important;
        margin: 12px 0 !important;
    }

    .stSuccess {
        background: rgba(16, 163, 127, 0.1) !important;
        border: 1px solid rgba(16, 163, 127, 0.2) !important;
    }

    .stError {
        background: rgba(244, 67, 54, 0.1) !important;
        border: 1px solid rgba(244, 67, 54, 0.2) !important;
    }

    .stWarning {
        background: rgba(255, 193, 7, 0.1) !important;
        border: 1px solid rgba(255, 193, 7, 0.2) !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: transparent;
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(0, 0, 0, 0.2);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(0, 0, 0, 0.3);
    }

    /* Responsive */
    @media (max-width: 768px) {
        .message-bubble {
            max-width: 85%;
        }
        
        .empty-state-title {
            font-size: 20px;
        }

        .upload-box {
            padding: 24px;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "upload"
if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None
if "uploaded_file_type" not in st.session_state:
    st.session_state.uploaded_file_type = None
if "chunks_added" not in st.session_state:
    st.session_state.chunks_added = 0
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def page_upload():
    """Upload page - ChatGPT style"""
    st.markdown("""
    <div class="main-container">
        <div class="upload-container">
            <div class="upload-box">
                <div class="upload-icon">📄</div>
                <div class="upload-title">Upload your document</div>
                <div class="upload-subtitle">Chat with your PDFs, documents, and files</div>
    """, unsafe_allow_html=True)

    # File uploader
    uploaded_file = st.file_uploader(
        "Drop your file here",
        type=["pdf", "pptx", "ppt", "jpg", "jpeg", "png", "bmp", "gif", "webp", "txt", "md", "doc", "docx"],
        key="document_uploader",
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        file_size_mb = uploaded_file.size / 1024 / 1024
        st.markdown(f"""
        <div class="file-info">
            <div class="file-info-row">
                <span class="file-info-label">File Name:</span>
                <span class="file-info-value">{uploaded_file.name}</span>
            </div>
            <div class="file-info-row">
                <span class="file-info-label">File Size:</span>
                <span class="file-info-value">{file_size_mb:.2f} MB</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Upload & Continue", use_container_width=True, key="upload_btn"):
            with st.spinner("Processing document..."):
                try:
                    response = requests.post(f"{BACKEND_URL}/upload", files={"file": uploaded_file})
                    if response.status_code == 200:
                        data = response.json()
                        if "error" in data:
                            st.error(f"Error: {data['error']}")
                        else:
                            st.session_state.uploaded_file_name = data.get("file_name", uploaded_file.name)
                            st.session_state.uploaded_file_type = data.get("file_type", "Document")
                            st.session_state.chunks_added = data.get("chunks_added", 0)
                            st.session_state.chat_history = []
                            st.session_state.page = "chat"
                            st.success("Document uploaded! Starting chat...")
                            st.rerun()
                    else:
                        st.error("Upload failed. Please try again.")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    st.markdown("""
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def page_chat():
    """Chat page - ChatGPT style"""
    # Header
    st.markdown(f"""
    <div class="header">
        <div class="header-info">
            <div class="header-title">{st.session_state.uploaded_file_name}</div>
            <div class="header-subtitle">{st.session_state.uploaded_file_type} • {st.session_state.chunks_added} chunks</div>
        </div>
        <button onclick="location.reload();" style="background: var(--bg-secondary); border: 1px solid var(--border-light); border-radius: 8px; padding: 10px 18px; cursor: pointer; font-weight: 600; font-size: 16px;">+ New Chat</button>
    </div>
    """, unsafe_allow_html=True)

    # Chat messages area
    st.markdown('<div class="chat-messages" id="chat-container">', unsafe_allow_html=True)
    
    if not st.session_state.chat_history:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">💬</div>
            <div class="empty-state-title">How can I help?</div>
            <div class="empty-state-subtitle">Ask me anything about your document</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.chat_history:
            role = msg.get("role")
            content = msg.get("content")
            
            if role == "user":
                st.markdown(f"""
                <div class="message user">
                    <div class="message-bubble user">{content}</div>
                    <div class="message-avatar user">👤</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="message assistant">
                    <div class="message-avatar assistant">✨</div>
                    <div class="message-bubble assistant">{content}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Input area
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    
    with st.form(key="chat_form", clear_on_submit=True):
        col1, col2 = st.columns([20, 1])
        with col1:
            question = st.text_area(
                "Message",
                height=50,
                placeholder="Ask about your document...",
                key="chat_input",
                label_visibility="collapsed"
            )
        
        with col2:
            submit = st.form_submit_button("➤", use_container_width=True, help="Send message")

        if submit:
            if not question or not question.strip():
                st.warning("Please enter a question")
            else:
                st.session_state.chat_history.append({"role": "user", "content": question})
                
                with st.spinner("Thinking..."):
                    try:
                        response = requests.post(f"{BACKEND_URL}/ask", json={"question": question})
                        if response.status_code == 200:
                            answer = response.json().get("answer", "Sorry, I couldn't find an answer.")
                            st.session_state.chat_history.append({"role": "assistant", "content": answer})
                            st.rerun()
                        else:
                            st.error("Failed to get response")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

    st.markdown('</div>', unsafe_allow_html=True)


# Main app logic
if st.session_state.page == "upload":
    page_upload()
elif st.session_state.page == "chat":
    page_chat()
