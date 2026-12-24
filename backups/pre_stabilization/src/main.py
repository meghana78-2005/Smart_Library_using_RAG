"""
src/main.py
============
FastAPI backend for the JNTUK R23 Smart Library System.
Provides RESTful JSON APIs for:
  - System health check
  - Semantic book search (powered by Sentence Transformers + ChromaDB)
  - Book detail retrieval (enriched from SQLite)
  - Course-based syllabus lookup & filtering
  - Filter metadata enumeration
"""
import os
import sys
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query, Path as FPath
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection
from src.semantic_search import SemanticSearchEngine, STANDARD_DISCLAIMER
from src.rag_pipeline import RAGAssistant

# Initialize FastAPI App
app = FastAPI(
    title="JNTUK R23 Smart Library API",
    description="Backend REST API for AI-Powered Smart Library Management System with Semantic Search and Curriculum Lookup.",
    version="1.0.0"
)

# Enable CORS for React.js frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
search_engine: Optional[SemanticSearchEngine] = None
rag_assistant: Optional[RAGAssistant] = None

def get_search_engine() -> SemanticSearchEngine:
    global search_engine
    if search_engine is None:
        search_engine = SemanticSearchEngine()
    return search_engine

def get_rag_assistant() -> RAGAssistant:
    global rag_assistant
    if rag_assistant is None:
        rag_assistant = RAGAssistant(search_engine=get_search_engine())
    return rag_assistant

# ---------------------------------------------------------------------------
# Branch Matching Helper (Supports exact token and branch-family matching)
# ---------------------------------------------------------------------------
def matches_branch(target_branch: str, branch_codes: str, branch_aliases: Optional[str]) -> bool:
    if not target_branch:
        return True
    target = target_branch.strip().upper()
    codes = [c.strip().upper() for c in (branch_codes or "").split("|")]
    aliases = [a.strip().upper() for a in (branch_aliases or "").split("|")] if branch_aliases else []
    all_tokens = set(codes + aliases)

    if target in all_tokens:
        return True

    # Branch family mappings
    family_map = {
        "CSE-AIDS": {"CSE-AIDS", "AIDS", "AI&DS"},
        "AIDS": {"CSE-AIDS", "AIDS", "AI&DS"},
        "AI&DS": {"CSE-AIDS", "AIDS", "AI&DS"},
        "CSE-AIML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
        "AIML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
        "AI&ML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
        "CIVIL": {"CIVIL", "CIVIL ENGINEERING"},
        "MECH": {"MECH", "MECHANICAL", "MECHANICAL ENGINEERING"}
    }
    target_family = family_map.get(target, {target})
    return bool(target_family.intersection(all_tokens))

# ---------------------------------------------------------------------------
# Pydantic Request & Response Models
# ---------------------------------------------------------------------------
class SemanticSearchRequest(BaseModel):
    query: str = Field(..., description="Natural language search query")
    top_k: int = Field(5, ge=1, le=50, description="Maximum number of books to return")
    branch: Optional[str] = Field(None, description="Branch filter (e.g., 'CSE', 'ECE', 'CSE-AIDS')")
    semester: Optional[str] = Field(None, description="Semester filter (e.g., '1-1', '2-2', '3-1')")
    book_role: Optional[str] = Field(None, description="Role filter: 'textbook' or 'reference_book'")
    min_similarity: float = Field(0.0, ge=0.0, le=1.0, description="Minimum similarity score")

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question about JNTUK courses or books")
    top_k: int = Field(4, ge=1, le=10, description="Max books to retrieve for grounding")
    branch: Optional[str] = Field(None, description="Optional branch filter (e.g. 'CSE')")
    semester: Optional[str] = Field(None, description="Optional semester filter (e.g. '2-1')")
    book_role: Optional[str] = Field(None, description="Optional role filter ('textbook' / 'reference_book')")

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    """Returns system status, SQLite integrity, and ChromaDB index metrics."""
    status = {"status": "ok", "database": "unknown", "vector_store": "unknown"}

    # Check SQLite
    try:
        conn = get_connection(DB_PATH)
        cur = conn.cursor()
        book_count = cur.execute("SELECT COUNT(*) FROM books;").fetchone()[0]
        recs_count = cur.execute("SELECT COUNT(*) FROM curriculum_recommendations;").fetchone()[0]
        course_count = cur.execute("SELECT COUNT(*) FROM courses;").fetchone()[0]
        conn.close()
        status["database"] = {
            "status": "connected",
            "total_books": book_count,
            "total_recommendations": recs_count,
            "total_courses": course_count
        }
    except Exception as e:
        status["database"] = {"status": "error", "error": str(e)}

    # Check ChromaDB
    try:
        engine = get_search_engine()
        count = engine.collection.count()
        status["vector_store"] = {
            "status": "connected",
            "collection": engine.collection.name,
            "total_vectors": count,
            "embedding_model": "all-MiniLM-L6-v2"
        }
    except Exception as e:
        status["vector_store"] = {"status": "error", "error": str(e)}

    return status

@app.post("/api/search/semantic", tags=["Search"])
def semantic_search_post(payload: SemanticSearchRequest) -> Dict[str, Any]:
    """Performs semantic search using Sentence Transformers and ChromaDB with SQLite enrichment."""
    engine = get_search_engine()
    results = engine.search(
        query=payload.query,
        top_k=payload.top_k,
        branch=payload.branch,
        semester=payload.semester,
        book_role=payload.book_role,
        min_similarity=payload.min_similarity
    )
    return results

@app.post("/api/chat", tags=["RAG Assistant"])
def chat_with_assistant(payload: ChatRequest) -> Dict[str, Any]:
    """
    Conversational RAG assistant endpoint.
    Retrieves grounded evidence from ChromaDB and SQLite, then generates a factual response.
    """
    assistant = get_rag_assistant()
    return assistant.ask(
        question=payload.question,
        top_k=payload.top_k,
        branch=payload.branch,
        semester=payload.semester,
        book_role=payload.book_role
    )

@app.get("/api/search/semantic", tags=["Search"])
def semantic_search_get(
    query: str = Query(..., description="Search query"),
    top_k: int = Query(5, ge=1, le=50),
    branch: Optional[str] = Query(None),
    semester: Optional[str] = Query(None),
    book_role: Optional[str] = Query(None),
    min_similarity: float = Query(0.0, ge=0.0, le=1.0)
) -> Dict[str, Any]:
    """GET convenience wrapper for semantic search."""
    engine = get_search_engine()
    return engine.search(
        query=query,
        top_k=top_k,
        branch=branch,
        semester=semester,
        book_role=book_role,
        min_similarity=min_similarity
    )

@app.get("/api/books/{book_id}", tags=["Books"])
def get_book_details(book_id: int = FPath(..., description="Unique integer book ID")) -> Dict[str, Any]:
    """Retrieves full details for a book, including its curriculum mappings and simulated locations."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    book = cur.execute("SELECT * FROM books WHERE book_id = ?;", (book_id,)).fetchone()
    if not book:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Book with ID {book_id} not found.")

    # Retrieve all curriculum recommendations for this book
    mappings_rows = cur.execute("""
        SELECT cr.source_row_id, cr.book_role, cr.syllabus_book_title, cr.syllabus_author,
               cr.syllabus_publisher, cr.syllabus_edition, cr.syllabus_year, cr.syllabus_isbn,
               cr.source_page, cr.source_url, cr.source_status, cr.bibliographic_citation,
               cr.catalog_verification_status, cr.verification_url, cr.source_notes,
               cr.simulated_rack, cr.simulated_shelf,
               c.course_id, c.course_title, c.semester, c.academic_year, c.branch_codes, c.branch_aliases
        FROM curriculum_recommendations cr
        JOIN courses c ON cr.course_id = c.course_id
        WHERE cr.book_id = ?
        ORDER BY cr.source_row_id ASC;
    """, (book_id,)).fetchall()

    # Retrieve distinct locations
    locations_rows = cur.execute("""
        SELECT rack_no, shelf_no, location_label, is_simulated
        FROM simulated_locations
        WHERE book_id = ?;
    """, (book_id,)).fetchall()
    conn.close()

    mappings = [dict(m) for m in mappings_rows]
    locations = [dict(l) for l in locations_rows]

    return {
        "book_id": book["book_id"],
        "system_book_id": book["system_book_id"],
        "title": book["title"],
        "author": book["author"] if book["author"] else "Not available",
        "publisher": book["publisher"] if book["publisher"] else "Not available",
        "catalog_edition": book["catalog_edition"] if book["catalog_edition"] else "Not available",
        "catalog_year": book["catalog_year"] if book["catalog_year"] else "Not available",
        "isbn": book["isbn"] if book["isbn"] else "Not available",
        "description": "Not available",
        "catalog_verification_status": book["catalog_verification_status"] or "Not verified",
        "verification_url": book["verification_url"],
        "curriculum_mappings": mappings,
        "simulated_locations": locations,
        "is_syllabus_recommendation": True,
        "is_simulated_location": True,
        "inventory_status": "Inventory copy tracking not available in current dataset",
        "disclaimer": STANDARD_DISCLAIMER
    }

@app.get("/api/courses", tags=["Courses"])
def list_courses(
    branch: Optional[str] = Query(None, description="Branch filter (e.g. 'CSE', 'ECE')"),
    semester: Optional[str] = Query(None, description="Semester filter (e.g. '1-1', '2-2')"),
    academic_year: Optional[int] = Query(None, ge=1, le=4, description="Year filter (1 to 4)"),
    search: Optional[str] = Query(None, description="Course title search keyword")
) -> Dict[str, Any]:
    """Lists academic courses with syllabus metadata and book counts."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    query = """
        SELECT c.course_id, c.course_title, c.university, c.regulation,
               c.branch_codes, c.branch_aliases, c.academic_year, c.semester,
               COUNT(cr.recommendation_id) AS total_books,
               SUM(CASE WHEN cr.book_role = 'textbook' THEN 1 ELSE 0 END) AS textbooks_count,
               SUM(CASE WHEN cr.book_role = 'reference_book' THEN 1 ELSE 0 END) AS reference_books_count
        FROM courses c
        LEFT JOIN curriculum_recommendations cr ON c.course_id = cr.course_id
        GROUP BY c.course_id
        ORDER BY c.academic_year ASC, c.semester ASC, c.course_title ASC;
    """
    rows = cur.execute(query).fetchall()
    conn.close()

    filtered_courses = []
    for r in rows:
        d = dict(r)
        # Apply semester filter
        if semester and d["semester"].lower() != semester.strip().lower():
            continue
        # Apply academic year filter
        if academic_year and d["academic_year"] != academic_year:
            continue
        # Apply title search
        if search and search.strip().lower() not in d["course_title"].lower():
            continue
        # Apply branch matching (supports exact and branch family)
        if branch and not matches_branch(branch, d["branch_codes"], d["branch_aliases"]):
            continue

        filtered_courses.append(d)

    return {
        "total_courses": len(filtered_courses),
        "courses": filtered_courses
    }

@app.get("/api/courses/{course_id}/books", tags=["Courses"])
def get_books_for_course(course_id: int = FPath(..., description="Course ID")) -> Dict[str, Any]:
    """Retrieves all prescribed textbooks and reference books for a specific course."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    course = cur.execute("SELECT * FROM courses WHERE course_id = ?;", (course_id,)).fetchone()
    if not course:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Course with ID {course_id} not found.")

    recs_query = """
        SELECT cr.source_row_id, cr.book_id, b.system_book_id, b.title, b.author, b.publisher,
               b.catalog_edition AS edition, b.catalog_year AS publication_year, b.isbn,
               cr.book_role, cr.syllabus_edition, cr.syllabus_year, cr.source_page,
               cr.source_url, cr.source_status, cr.bibliographic_citation,
               cr.catalog_verification_status, cr.verification_url, cr.source_notes,
               cr.simulated_rack, cr.simulated_shelf,
               ('Simulated Location: ' || cr.simulated_rack || ' / ' || cr.simulated_shelf) AS location_label
        FROM curriculum_recommendations cr
        JOIN books b ON cr.book_id = b.book_id
        WHERE cr.course_id = ?
        ORDER BY cr.book_role DESC, b.title ASC;
    """
    book_rows = cur.execute(recs_query, (course_id,)).fetchall()
    conn.close()

    textbooks = []
    reference_books = []

    for r in book_rows:
        item = {
            "source_row_id": r["source_row_id"],
            "book_id": r["book_id"],
            "system_book_id": r["system_book_id"],
            "title": r["title"],
            "author": r["author"] if r["author"] else "Not available",
            "publisher": r["publisher"] if r["publisher"] else "Not available",
            "edition": r["edition"] if r["edition"] else "Not available",
            "publication_year": r["publication_year"] if r["publication_year"] else "Not available",
            "syllabus_edition": r["syllabus_edition"],
            "syllabus_year": r["syllabus_year"],
            "isbn": r["isbn"] if r["isbn"] else "Not available",
            "book_role": r["book_role"],
            "source_page": r["source_page"],
            "source_url": r["source_url"],
            "source_status": r["source_status"],
            "catalog_verification_status": r["catalog_verification_status"],
            "verification_url": r["verification_url"],
            "bibliographic_citation": r["bibliographic_citation"],
            "source_notes": r["source_notes"],
            "simulated_rack": r["simulated_rack"],
            "simulated_shelf": r["simulated_shelf"],
            "location_label": r["location_label"],
            "is_syllabus_recommendation": True,
            "is_simulated_location": True,
            "inventory_status": "Inventory copy tracking not available in current dataset",
            "disclaimer": STANDARD_DISCLAIMER
        }
        if r["book_role"] == "textbook":
            textbooks.append(item)
        else:
            reference_books.append(item)

    return {
        "course": dict(course),
        "total_books": len(book_rows),
        "textbooks": textbooks,
        "reference_books": reference_books,
        "disclaimer": STANDARD_DISCLAIMER
    }

@app.get("/api/metadata/filters", tags=["Metadata"])
def get_filter_options() -> Dict[str, Any]:
    """Returns unique academic filter values to populate UI dropdowns."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    # Distinct branches
    codes_rows = cur.execute("SELECT DISTINCT branch_codes, branch_aliases FROM courses;").fetchall()
    branches = set()
    for r in codes_rows:
        for c in (r["branch_codes"] or "").split("|"):
            if c.strip():
                branches.add(c.strip())
        if r["branch_aliases"]:
            for a in r["branch_aliases"].split("|"):
                if a.strip():
                    branches.add(a.strip())

    # Distinct semesters
    sem_rows = cur.execute("SELECT DISTINCT semester FROM courses ORDER BY semester ASC;").fetchall()
    semesters = [r["semester"] for r in sem_rows]

    # Academic years
    year_rows = cur.execute("SELECT DISTINCT academic_year FROM courses ORDER BY academic_year ASC;").fetchall()
    years = [r["academic_year"] for r in year_rows]

    conn.close()

    return {
        "branches": sorted(list(branches)),
        "semesters": semesters,
        "academic_years": years,
        "book_roles": ["textbook", "reference_book"]
    }
