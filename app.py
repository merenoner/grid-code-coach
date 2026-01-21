"""
Grid Code Coach Streamlit Web Interface
"""

import streamlit as st
from grid_analyzer import GridCodeCoach
from prompts import WELCOME_MESSAGE
import os
from dotenv import load_dotenv

# Load .env file if exists (developer mode) - u can also set env vars directly
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Grid Code Coach - Technical Regulations Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional look
st.markdown("""
<style>
    /* Main header styling */
    .main-header {
        font-size: 2.2rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #1e3a5f 0%, #2d5a87 50%, #1e3a5f 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 1.5rem;
    }
    
    /* Stats cards */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    
    /* Source citation box */
    .source-box {
        background-color: #f0f2f6;
        border-left: 4px solid #1e3a5f;
        padding: 0.8rem;
        margin: 0.5rem 0;
        border-radius: 0 5px 5px 0;
        font-size: 0.85rem;
    }
    
    /* Warning box for critical values */
    .critical-warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0 5px 5px 0;
        margin: 1rem 0;
    }
    
    /* Chat messages */
    .user-msg {
        background-color: #e3f2fd;
        border-radius: 15px 15px 5px 15px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    
    .assistant-msg {
        background-color: #f5f5f5;
        border-radius: 15px 15px 15px 5px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 3px solid #1e3a5f;
    }
    
    /* Sidebar styling */
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #1e3a5f;
        margin-bottom: 1rem;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        border-radius: 5px;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "coach" not in st.session_state:
        st.session_state.coach = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "document_loaded" not in st.session_state:
        st.session_state.document_loaded = False


def render_sidebar():
    """Render the sidebar with controls and info."""
    with st.sidebar:
        # Logo and title
        st.markdown("# ⚡ Grid Code Coach")
        st.markdown("*Technical Regulations Assistant*")
        
        st.divider()
        
        # API Key handling - check .env first, then ask user
        st.markdown("### 🔑 API Configuration")
        
        env_api_key = os.environ.get("OPENAI_API_KEY", "")
        
        if env_api_key:
            # API key found in .env - auto-connect
            st.success("✅ API Key loaded from .env")
            api_key = env_api_key
            if st.session_state.coach is None:
                st.session_state.coach = GridCodeCoach(api_key)
        else:
            # No .env - ask user for API key
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key. Tip: Create a .env file with OPENAI_API_KEY=your-key for auto-login"
            )
            
            if api_key and st.session_state.coach is None:
                st.session_state.coach = GridCodeCoach(api_key)
                st.success("✅ API Connected")
        
        st.divider()
        
        # Document upload
        st.markdown("### 📄 Document Upload")
        uploaded_file = st.file_uploader(
            "Upload Grid Code PDF",
            type=["pdf"],
            help="Upload your Grid Code or technical regulation document"
        )
        
        if uploaded_file and st.session_state.coach:
            if st.button("📤 Load Document", type="primary"):
                with st.spinner("Processing document..."):
                    result = st.session_state.coach.load_pdf(
                        uploaded_file, 
                        uploaded_file.name
                    )
                    if result["success"]:
                        st.session_state.document_loaded = True
                        st.success(f"""
                        ✅ Document loaded!
                        - Pages: {result['pages']}
                        - Chunks: {result['chunks']}
                        """)
                        st.rerun()
        
        # Document info
        if st.session_state.coach and st.session_state.document_loaded:
            doc_info = st.session_state.coach.get_document_info()
            st.divider()
            st.markdown("### 📊 Document Info")
            st.markdown(f"""
            - **File:** {doc_info['name']}
            - **Chunks:** {doc_info['chunks']}
            - **Status:** ✅ Ready
            """)
        
        st.divider()
        
        # Quick questions
        if st.session_state.document_loaded:
            st.markdown("### ⚡ Quick Questions")
            
            quick_questions = [
                "What are the frequency operating limits?",
                "Explain the voltage tolerance requirements",
                "What are the LVRT requirements?",
                "Power factor requirements for generators",
                "Fault ride-through capabilities needed"
            ]
            
            for q in quick_questions:
                if st.button(f"📌 {q[:40]}...", key=f"quick_{q}"):
                    st.session_state.messages.append({
                        "role": "user",
                        "content": q
                    })
                    with st.spinner("Analyzing Grid Code..."):
                        result = st.session_state.coach.query(q, st.session_state.messages[:-1])
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": result["answer"],
                            "sources": result["sources"]
                        })
                    st.rerun()
        
        st.divider()
        
        # Clear chat
        if st.button("🗑️ Clear Conversation"):
            st.session_state.messages = []
            st.rerun()
        
        # Footer
        st.divider()
        st.caption("Grid Code Coach v1.0")
        st.caption("Powered by LangChain & OpenAI")


def render_main_area():
    """Render the main content area."""
    # Header
    st.markdown("""
    <div class="main-header">
        ⚡ Grid Code Coach - Technical Regulations Assistant
    </div>
    """, unsafe_allow_html=True)
    
    # Check if ready
    if not st.session_state.coach:
        st.info("👈 Enter your OpenAI API key in the sidebar to begin.")
        st.markdown(WELCOME_MESSAGE)
        return
    
    if not st.session_state.document_loaded:
        st.info("👈 Upload a Grid Code PDF document to start asking questions.")
        st.markdown(WELCOME_MESSAGE)
        return
    
    # Display conversation
    for message in st.session_state.messages:
        if message["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(message["content"])
        else:
            with st.chat_message("assistant", avatar="⚡"):
                st.markdown(message["content"])
                
                # Show sources if available
                if "sources" in message and message["sources"]:
                    with st.expander("📖 Source References"):
                        for i, source in enumerate(message["sources"], 1):
                            st.markdown(f"""
                            <div class="source-box">
                            <strong>📄 Page {source['page']}</strong><br>
                            {source['content']}
                            </div>
                            """, unsafe_allow_html=True)
    
    # Chat input
    if prompt := st.chat_input("Ask about Grid Code regulations..."):
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant", avatar="⚡"):
            with st.spinner("Searching Grid Code..."):
                result = st.session_state.coach.query(prompt, st.session_state.messages[:-1])
                st.markdown(result["answer"])
                
                # Show sources
                if result["sources"]:
                    with st.expander("📖 Source References"):
                        for i, source in enumerate(result["sources"], 1):
                            st.markdown(f"""
                            <div class="source-box">
                            <strong>📄 Page {source['page']}</strong><br>
                            {source['content']}
                            </div>
                            """, unsafe_allow_html=True)
        
        # Save to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"]
        })


def main():
    """Main application entry point."""
    init_session_state()
    render_sidebar()
    render_main_area()


if __name__ == "__main__":
    main()
