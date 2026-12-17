# 📚 Document Q&A Assistant

An AI-powered multi-document question-answering application built using **FastAPI, Streamlit, LangChain, ChromaDB, and Google Gemini**.

The application allows users to upload multiple PDF documents and ask questions in natural language. It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from all uploaded documents and generate context-aware answers with source filenames and page references.

## ✨ Features

- **Multiple PDF Uploads:** Upload and manage multiple PDF documents.
- **PDF Text Extraction:** Extract text from PDF files using PyMuPDF.
- **Intelligent Text Chunking:** Split extracted text into smaller chunks with configurable overlap.
- **Semantic Search:** Find relevant content based on meaning rather than exact keyword matching.
- **Global Document Search:** Search across all available uploaded documents.
- **AI-Powered Answers:** Generate contextual answers using Google Gemini.
- **Source References:** Display source filenames and page numbers alongside answers.
- **Document Management:** List, retrieve, and delete uploaded documents.
- **Persistent Storage:** Store original PDFs locally, document metadata in SQLite, and vector embeddings in ChromaDB.
- **Interactive Chat Interface:** Ask questions through a Streamlit frontend.

## 🏗️ Architecture

The application follows a layered backend architecture with separate frontend and backend components.

```text
                  USER
                   |
                   v
          STREAMLIT FRONTEND
                   |
                   | HTTP Requests
                   v
             FASTAPI BACKEND
                   |
          +--------+---------+
          |                  |
          v                  v
    DOCUMENT MODULE       CHAT MODULE
          |                  |
          v                  v
   PDF PROCESSING       CHAT SERVICE
          |                  |
          v                  v
    TEXT EXTRACTION     CHROMADB SEARCH
          |                  |
          v                  v
      CHUNKING          RETRIEVED CONTEXT
          |                  |
          v                  v
    EMBEDDINGS          GOOGLE GEMINI
          |                  |
          v                  v
      CHROMADB          GENERATED ANSWER
                             |
                             v
                    ANSWER + SOURCES
```

### Document Ingestion Pipeline

1. User uploads PDF documents.
2. FastAPI receives and validates the uploaded files.
3. PyMuPDF extracts text from each PDF page.
4. LangChain's `RecursiveCharacterTextSplitter` divides the text into smaller chunks.
5. HuggingFace Sentence Transformers generates embeddings.
6. ChromaDB stores the embeddings along with document metadata.
7. Original PDF files are saved locally, and document metadata is stored in SQLite.

### Question Answering Pipeline (RAG)

1. User submits a natural-language question.
2. The question is converted into an embedding using the same embedding model.
3. ChromaDB performs semantic similarity search across all uploaded documents.
4. The most relevant text chunks are retrieved.
5. Retrieved content is combined into a context.
6. The context and question are passed to Google Gemini through LangChain.
7. Gemini generates an answer grounded in the retrieved context.
8. The application returns the answer with source filenames and page numbers.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend REST API |
| Streamlit | Frontend interface |
| LangChain | RAG pipeline and LLM integration |
| Google Gemini | Large Language Model |
| ChromaDB | Vector database |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| PyMuPDF | PDF text extraction |
| SQLite | Document metadata storage |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| Requests | Frontend-backend communication |

## 📁 Project Structure

```text
document-qa-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── document_routes.py
│   │   │       └── chat_routes.py
│   │   │
│   │   ├── core/
│   │   │   └── config.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── document_schema.py
│   │   │   └── chat_schema.py
│   │   │
│   │   ├── interfaces/
│   │   │   ├── document_processor.py
│   │   │   ├── vector_store.py
│   │   │   └── llm_provider.py
│   │   │
│   │   ├── services/
│   │   │   ├── document_service.py
│   │   │   └── chat_service.py
│   │   │
│   │   ├── repositories/
│   │   │   └── document_repository.py
│   │   │
│   │   ├── infrastructure/
│   │   │   ├── pdf_processor.py
│   │   │   ├── chroma_store.py
│   │   │   └── gemini_provider.py
│   │   │
│   │   └── main.py
│   │
│   ├── storage/
│   │   └── uploads/
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── app.py
│   └── requirements.txt
│
├── chroma_db/
│
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or higher
- pip
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd document-qa-assistant
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the environment:

**Linux/macOS:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install Backend Dependencies

```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
```

### 4. Install Frontend Dependencies

```bash
pip install -r frontend/requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

Replace `your_gemini_api_key` with your own Google Gemini API key.

**Important:** Never commit your `.env` file or expose your API key publicly.

### 6. Run the Backend

From the project root:

```bash
uvicorn app.main:app --reload --app-dir backend
```

Backend URL:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Run the Frontend

Open another terminal, activate the virtual environment, and execute:

```bash
streamlit run frontend/app.py
```

Frontend URL:

```text
http://localhost:8501
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents/upload` | Upload and process a PDF |
| GET | `/api/v1/documents` | Retrieve all uploaded documents |
| GET | `/api/v1/documents/{document_id}` | Retrieve document details |
| DELETE | `/api/v1/documents/{document_id}` | Delete a document |
| POST | `/api/v1/chat/ask` | Ask questions across all documents |
| GET | `/health` | Check backend health |

### Example: Ask a Question

**Request:**

```http
POST /api/v1/chat/ask
Content-Type: application/json
```

```json
{
    "question": "What are the eligibility criteria for a personal loan?"
}
```

**Example Response:**

```json
{
    "question": "What are the eligibility criteria for a personal loan?",
    "answer": "Applicants must be at least 21 years old...",
    "sources": [
        {
            "filename": "loan_policy.pdf",
            "page": 1
        }
    ]
}
```

## 💾 Storage Architecture

The application currently uses local persistent storage.

| Storage Component | Stored Information |
|---|---|
| `backend/storage/uploads/` | Original uploaded PDF files |
| `backend/storage/documents.db` | Document metadata |
| `chroma_db/` | Text chunks, embeddings and associated metadata |

## 🔧 Configuration

The application supports configurable RAG parameters through `backend/app/core/config.py`.

| Parameter | Default Value |
|---|---|
| Chunk Size | 1000 |
| Chunk Overlap | 200 |
| Retrieval Count (Top-K) | 4 |
| ChromaDB Collection | `document_qa` |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Gemini Model | `gemini-3.5-flash-lite` |

## 🚀 Future Improvements

- Integrate typo and spelling correction using SymSpell.
- Add OCR support for scanned PDF documents.
- Improve answer quality and retrieval accuracy.
- Add persistent chat history.
- Implement user authentication and document ownership.
- Introduce background processing for large PDF uploads.
- Add automated testing and improved error handling.
- Support cloud-based document storage and deployment.

## 🔒 Current Limitations

- Supports text-based PDF documents; scanned PDFs require OCR.
- Uses local filesystem storage, SQLite and persistent ChromaDB.
- Does not currently include user authentication or multi-user access control.
- Spelling correction has not yet been integrated into this version.

## 👨‍💻 Author

**Debjit Singha Roy**

Python Developer | AI & Generative AI Enthusiast

GitHub: https://github.com/debjitroy-sfspl/RAG_Project.git

---

⭐ If you find this project interesting, consider giving the repository a star!