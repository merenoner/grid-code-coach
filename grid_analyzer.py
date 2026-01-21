"""
Grid Code Coach - RAG
PDF loading chunking embedding and retrieval logic for the analysis
"""

import os
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.documents import Document
import pdfplumber
import tempfile
import shutil

from prompts import SYSTEM_PROMPT, RAG_PROMPT_TEMPLATE, NO_CONTEXT_PROMPT


class GridCodeCoach:
    def __init__(self, openai_api_key: str):
        os.environ["OPENAI_API_KEY"] = openai_api_key
        
        self.llm = ChatOpenAI(
            model_name="gpt-4o-mini",  # cost effective but may change
            temperature=0.1
        )
        
        # State
        self.vectorstore = None
        self.retriever = None
        self.document_loaded = False
        self.document_name = None
        self.chunk_count = 0
        
        # ChromaDB path
        self.chroma_path = "./grid_chroma_db"
    
    def load_pdf(self, pdf_file, file_name: str = "grid_code.pdf") -> dict:
        """
        Load and process a Grid Code PDF document.
        
        Args:
            pdf_file: Streamlit UploadedFile object or file path
            file_name: Name of the file for display
            
        Returns:
            dict with loading statistics
        """

        if isinstance(pdf_file, str):
            tmp_path = pdf_file
            delete_after = False
        else:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(pdf_file.getvalue())
                tmp_path = tmp_file.name
            delete_after = True
        
        try:
            pages = []
            with pdfplumber.open(tmp_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    # Simple text extraction - let LLM handle table understanding
                    text = page.extract_text() or ""
                    
                    # Create document with metadata
                    doc = Document(
                        page_content=text,
                        metadata={"source": file_name, "page": i + 1}
                    )
                    pages.append(doc)
            
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,      
                chunk_overlap=200,    
                length_function=len,
                separators=[
                    "\n\n",           
                    "\n",             
                    "Article ",       
                    "Section ",      
                    "Clause ",        
                    ". ",             
                    " ",              
                    ""
                ]
            )
            
            chunks = text_splitter.split_documents(pages)
            
            self._create_vectorstore(chunks)
            
            self.document_loaded = True
            self.document_name = file_name
            self.chunk_count = len(chunks)
            
            return {
                "success": True,
                "pages": len(pages),
                "chunks": len(chunks),
                "file_name": file_name
            }
            
        finally:
            if delete_after:
                os.unlink(tmp_path)
    
    def _create_vectorstore(self, chunks: list):
        if os.path.exists(self.chroma_path):
            try:
                shutil.rmtree(self.chroma_path)
            except PermissionError:
                import uuid
                self.chroma_path = f"./grid_chroma_db_{uuid.uuid4().hex[:8]}"
        

        embeddings = OpenAIEmbeddings()
        

        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=self.chroma_path
        )
        
        self.retriever = self.vectorstore.as_retriever(
            search_type="mmr",  # Maximum Marginal Relevance for diversity
            search_kwargs={
                "k": 6,         # Return 6 chunks
                "fetch_k": 12   # Fetch 12, then pick diverse 6
            }
        )
    
    def query(self, question: str, chat_history: list = None) -> dict:
        if not self.document_loaded:
            return {
                "answer": "❌ Please upload a Grid Code PDF document first.",
                "sources": []
            }
        
        # Retrieve relevant chunks
        docs = self.retriever.invoke(question)
        
        # Build context from retrieved documents
        context_parts = []
        sources = []
        for doc in docs:
            page_num = doc.metadata.get("page", "N/A")
            context_parts.append(f"[Page {page_num}]\n{doc.page_content}")
            sources.append({
                "page": page_num,
                "content": doc.page_content[:200] + "..."
            })
        
        context = "\n\n---\n\n".join(context_parts)
        
        # Build conversation history string (last 5 exchanges max)
        history_str = ""
        if chat_history and len(chat_history) > 0:
            recent_history = chat_history[-10:]  # Last 5 Q&A pairs (10 messages)
            history_parts = []
            for msg in recent_history:
                role = "User" if msg["role"] == "user" else "Assistant"
                # Truncate long messages
                content = msg["content"][:500] + "..." if len(msg["content"]) > 500 else msg["content"]
                history_parts.append(f"{role}: {content}")
            history_str = "\n".join(history_parts)
        
        # prompt burada
        prompt = f"""{SYSTEM_PROMPT}

--- GRID CODE CONTEXT ---
{context}
--- END CONTEXT ---
"""
        
        if history_str:
            prompt += f"""
--- CONVERSATION HISTORY ---
{history_str}
--- END HISTORY ---

IMPORTANT: Use the conversation history ONLY if the user's question refers to it (e.g., "what about...", "and the...", "you mentioned..."). 
If the question is independent, answer based solely on the Grid Code context above.

INSTRUCTIONS:
1. Answer based ONLY on the provided context
2. Cite specific Article/Section numbers if applicable. If not DO NOT make them up.
3. Make critical values BOLD (frequency, voltage, time limits)
4. If the context doesn't contain the answer, say so clearly
5. Use proper technical formatting with units
6. Be direct. You don't need to give lengthy explanations.
7. Answer in the language of the question
8. If the question is related with tables, mention you may not see them fully because of PDF extraction limitations.
"""
        
        prompt += f"""
User Question: {question}

Provide a detailed answer citing specific Article/Section numbers. Bold all critical numerical values (voltages, frequencies, time limits, etc.)."""
        
        # Get LLM response
        response = self.llm.invoke(prompt)
        
        return {
            "answer": response.content,
            "sources": sources
        }
    
    def get_document_info(self) -> dict:
        return {
            "loaded": self.document_loaded,
            "name": self.document_name,
            "chunks": self.chunk_count
        }
    
    def cleanup(self):
        if os.path.exists(self.chroma_path):
            try:
                shutil.rmtree(self.chroma_path)
            except:
                pass
