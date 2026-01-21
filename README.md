# ⚡ Grid Code Coach!

**You can try with this sample PDF:** [Irena Sample Open Source Grid Code](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2022/Apr/IRENA_Grid_Codes_Renewable_Systems_2022.pdf?rev=986f108cbe5e47b98d17fca93eee6c86)

**AI-powered Technical Regulations Assistant for the Energy Sector**

Grid Code Coach is a specialized RAG (Retrieval Augmented Generation) application that helps navigate complex grid code regulations.

Upload your Grid Code PDF and ask questions in natural language - get precise answers with specific article citations.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.2+-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **PDF Document Loading** - Upload any Grid Code or technical regulation document
- **Semantic Search** - Find relevant sections using natural language queries
- **Article Citations** - Every answer includes specific references
- **Interactive Chat** - Ask follow-up questions in conversation style

## Known Limitations

This is my early-stage project that needs some known improvement:

### Table Extraction
- **Current:** Tables are extracted as plain text, which may lose formatting
- **Impact:** Complex tables with checkmarks/symbols might not be perfectly interpreted
- **Workaround:** The LLM can still understand most table content from plain text
- **Future:** Consider adding OCR or specialized table extraction libraries

### Multi-Document Support
- **Current:** Only one PDF can be loaded at a time
- **Future:** Support multiple Grid Codes for comparative analysis

### LLM answer accuracy
- **Current:** The model may sometimes provide incomplete answers if the context is insufficient
- **Future:** Implement feedback loops or human-in-the-loop verification for critical responses

## How to Start

### Prerequisites

- Python 3.9 or higher
- Any OpenAI API key

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/grid-code-coach.git
cd grid-code-coach
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
streamlit run app.py
```

5. **Open in browser**
```
http://localhost:8501
```

## Usage

1. **Enter API Key** - Paste your OpenAI API key in the sidebar
2. **Upload PDF** - Upload your Grid Code document (PDF format)
3. **Ask Questions** - Type your technical questions in natural language
4. **Get Answers** - Receive precise answers with article citations


## 🏗️ Project Structure

```
grid-code-coach/
├── app.py              # Streamlit web interface
├── grid_analyzer.py    # RAG engine (PDF loading, embeddings, retrieval)
├── prompts.py          # System prompts and templates
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Technical Details

### Main Components

| Component         | Technology                     | Purpose                          |
|-------------------|--------------------------------|----------------------------------|
| Document Loader   | pdfplumber                     | Extract text from Grid Code PDFs |
| Text Splitter     | RecursiveCharacterTextSplitter | Chunk documents for embedding    |
| Embeddings        | OpenAI text-embedding-ada-002  | Convert text to vectors          |
| Vector Store      | ChromaDB                       | Store and search embeddings      |
| LLM               | GPT-4o-mini (may change)       | Generate answers with citations  |
| UI                | Streamlit                      | Web interface                    |

### Prompt Engineering

The system uses a carefully crafted prompt that:
- Enforces **article/section citations** in every response
- **Bolds critical safety values** (voltage, frequency, time limits)
- Uses **structured formatting** (tables, bullet points)
- Prevents hallucination by requiring document-based answers

## Configuration

### Environment Variables

Create a `.env` file (optional):
```env
OPENAI_API_KEY=your-api-key-here
```

### Customization

You can modify `prompts.py` to:
- Change the AI persona
- Add domain-specific terminology
- Adjust response formatting
- Add new quick questions


## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LangChain](https://langchain.com/) - LLM application framework
- [OpenAI](https://openai.com/) - GPT models and embeddings
- [Streamlit](https://streamlit.io/) - Web application framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
