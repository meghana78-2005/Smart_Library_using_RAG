# AI-Powered Smart Library Management System with RAG-Based Conversational Assistant

Final Year Engineering Project based on JNTUK R23 Curriculum Syllabus Recommendations.

---

## 1. System Architecture

- **Frontend:** React.js (Single Page Application)
- **Backend:** FastAPI (Python REST API with Pydantic validation)
- **Structured Database:** SQLite (`data/library.db` with normalized 3NF schema)
- **Vector Database:** ChromaDB (`data/chroma_db/`)
- **Embedding Model:** Sentence Transformers (`all-MiniLM-L6-v2`, 384 dimensions)
- **Conversational RAG:** Gemini 1.5 Flash API (grounded context retrieval)
- **Communication:** RESTful JSON APIs with CORS enabled

---

## 2. Project Directory Structure

```
final_year_lib_pro/
├── data/
│   ├── jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv  # Unmodified source CSV
│   ├── library.db                                                              # SQLite normalized database
│   └── chroma_db/                                                              # ChromaDB vector collection
├── frontend/             # React.js SPA (Vite + modern responsive CSS)
│   ├── src/
│   │   ├── components/   # Navbar, SearchPage, CourseExplorer, ChatAssistant, BookDetailModal
│   │   ├── services/     # api.js REST API client
│   │   ├── App.jsx       # Main application layout and tab navigation
│   │   └── index.css     # Clean academic design system
│   ├── package.json
│   └── vite.config.js    # Reverse proxy to FastAPI backend (:8000)
├── src/
│   ├── database.py       # SQLite connection manager, DDL schema, and views
│   ├── ingest_data.py    # Conflict-safe dataset ingestion script
│   ├── validate_data.py  # 20,332-cell automated verification suite
│   ├── embeddings.py     # Sentence Transformers + ChromaDB indexing pipeline
│   ├── semantic_search.py# SemanticSearchEngine with hybrid filtering & SQLite enrichment
│   ├── test_search.py    # Semantic search retrieval test suite
│   ├── rag_pipeline.py   # Grounded RAG engine using Gemini API with prompt injection defense
│   ├── test_rag.py       # RAG assistant automated test suite
│   ├── main.py           # FastAPI application and REST endpoints
│   └── test_api.py       # FastAPI TestClient integration test suite
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules (.env, node_modules, dist, __pycache__)
└── README.md             # Project documentation and run commands
```

---

## 3. Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js & npm (for React.js frontend in Phase 5/6)

### Python Dependencies
Install required backend packages:
```bash
pip install fastapi uvicorn pydantic sentence-transformers chromadb pandas requests python-dotenv httpx
```

---

## 4. Execution & Pipeline Commands

### Phase 1: Ingestion & 20,332-Cell Validation
To ingest the dataset and verify zero data loss across all 884 rows:
```bash
python src/ingest_data.py
python src/validate_data.py
```

### Phase 2: ChromaDB Embeddings & Vector Search Tests
To generate vector embeddings for all 725 catalog books and test semantic search:
```bash
python src/embeddings.py
python src/test_search.py
```

### Phase 3: FastAPI Backend Tests & Local Server
To run the automated backend test suite:
```bash
python src/test_api.py
```

### Phase 4: Gemini-Powered Conversational RAG Tests
To run the automated RAG assistant test suite:
```bash
python src/test_rag.py
```

### Phase 5: React.js Frontend Setup & Launch
1. Install frontend dependencies:
```bash
cd frontend
npm install
```
2. Build for production verification:
```bash
npm run build
```
3. Start the Vite React development server:
```bash
npm run dev
```
The React frontend web application will be accessible at:
- **Web UI:** `http://localhost:5173`

---

## 5. Running the Complete Full-Stack Application

In two separate terminal windows:

**Terminal 1 (Backend):**
```bash
uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 (Frontend):**
```bash
npm --prefix frontend run dev
```

Interactive API documentation:
- **Swagger Docs:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## 6. Gemini API Configuration (Secure Setup)

1. Create a local `.env` file from the provided `.env.example`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and set your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   GEMINI_MODEL=gemini-1.5-flash
   ```
3. **Security Invariant**: `.env` is listed in `.gitignore` and is never committed or exposed in API responses.
4. **Offline Fallback**: If `GEMINI_API_KEY` is not configured, the system automatically falls back to deterministic grounded synthesis based directly on retrieved syllabus records without crashing.

---

## 7. API Endpoints Reference

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | System health check (SQLite book counts and ChromaDB vector counts). |
| `POST` | `/api/search/semantic` | Natural language semantic search with optional branch, semester, and role filters. |
| `GET` | `/api/search/semantic` | GET query wrapper for semantic search. |
| `GET` | `/api/books/{book_id}` | Retrieves full book metadata, curriculum mappings, and simulated locations. |
| `GET` | `/api/courses` | Lists and filters academic courses (by branch, semester, year, or keyword). |
| `GET` | `/api/courses/{course_id}/books` | Retrieves all prescribed textbooks and reference books for a selected course. |
| `GET` | `/api/metadata/filters` | Enumerates distinct branches, semesters, and years for UI dropdowns. |
| `POST` | `/api/chat` | Conversational RAG assistant answering user questions grounded in syllabus evidence. |

---

## 8. Academic Data Integrity & Disclaimer Notice

1. **Syllabus Recommendation vs. Physical Holdings**:
   - The books in this catalog are derived from JNTUK R23 engineering syllabus recommendations.
   - Inclusion indicates an academic curriculum reference, **not** confirmed holding or availability at a specific physical college library.
2. **Simulated Physical Locations**:
   - Rack and shelf identifiers (e.g. `SYN-RACK-CSE-04`, `SYN-SHELF-09`) are synthetic/simulated labels for demonstration and campus navigation prototyping.
3. **Inventory Copy Quantities**:
   - Physical copy counts are **not tracked** in the JNTUK syllabus dataset and are returned as `"Not available"`. No synthetic copy counts are fabricated.
