"""
src/embeddings.py
==================
Generates dense vector embeddings using Sentence Transformers (all-MiniLM-L6-v2)
and persists them into ChromaDB for the JNTUK R23 Smart Library System.
Reproducible, safe to re-run, and preserves book_id and source_row_id links.
"""
import os
import sys
import sqlite3
import argparse
from pathlib import Path
from collections import defaultdict
from sentence_transformers import SentenceTransformer

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection
from src.chroma_compat import load_chromadb

chromadb = load_chromadb()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION_NAME = "jntuk_books"
MODEL_NAME = "all-MiniLM-L6-v2"

def build_searchable_text(book: dict, course_mappings: list) -> str:
    """
    Constructs a rich, grounded semantic text representation from verified metadata.
    Does NOT invent summaries, descriptions, or non-existent authors.
    """
    title = book["title"]
    author = book["author"] if book["author"] else "Author not specified"
    publisher = f"Publisher: {book['publisher']}. " if book["publisher"] else ""
    edition = f"Edition: {book['catalog_edition']}. " if book["catalog_edition"] else ""
    year = f"Year: {book['catalog_year']}. " if book["catalog_year"] else ""
    isbn = f"ISBN: {book['isbn']}. " if book["isbn"] else ""

    # Aggregate course mappings
    courses_details = []
    course_titles = set()
    branches = set()
    semesters = set()
    roles = set()

    for m in course_mappings:
        c_title = m["course_title"]
        course_titles.add(c_title)
        branches.add(m["branch_codes"])
        semesters.add(m["semester"])
        role_label = "Textbook" if m["book_role"] == "textbook" else "Reference Book"
        roles.add(role_label)
        courses_details.append(f"{role_label} for {c_title} (Semester {m['semester']}, Branch: {m['branch_codes']})")

    courses_summary = "; ".join(courses_details[:6]) # compact top mappings
    roles_str = " & ".join(sorted(roles)) if roles else "Prescribed Curriculum Book"

    text = (
        f"Book Title: {title}. "
        f"Author: {author}. "
        f"{publisher}"
        f"{edition}"
        f"{year}"
        f"{isbn}"
        f"Curriculum Role: {roles_str}. "
        f"Prescribed Courses: {', '.join(sorted(course_titles))}. "
        f"Syllabus Recommendations: {courses_summary}. "
        f"Academic Context: JNTUK R23 Engineering Regulations."
    )
    return " ".join(text.split())

def create_embeddings(rebuild: bool = False, db_path: Path = DB_PATH, chroma_dir: Path = CHROMA_DIR):
    print("=" * 70)
    print("PHASE 2: CHROMADB VECTOR INDEXING WITH all-MiniLM-L6-v2")
    print("=" * 70)

    if not db_path.exists():
        raise FileNotFoundError(f"Database not found at: {db_path}. Run Phase 1 first.")

    chroma_dir.mkdir(parents=True, exist_ok=True)
    chroma_client = chromadb.PersistentClient(path=str(chroma_dir))

    if rebuild:
        try:
            chroma_client.delete_collection(COLLECTION_NAME)
            print(f"Deleted existing ChromaDB collection '{COLLECTION_NAME}' for rebuild.")
        except Exception:
            pass

    collection = chroma_client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine", "model": MODEL_NAME}
    )

    current_count = collection.count()
    if current_count > 0 and not rebuild:
        print(f"Collection '{COLLECTION_NAME}' already contains {current_count} documents. Skipping re-embedding.")
        return collection

    # Step 1: Read all books and their curriculum mappings from SQLite
    conn = get_connection(db_path)
    cur = conn.cursor()

    books_rows = cur.execute("SELECT * FROM books ORDER BY book_id ASC;").fetchall()
    total_books = len(books_rows)
    print(f"Loaded {total_books} distinct catalog books from SQLite.")

    # Read all curriculum recommendations to associate course context per book
    recs_rows = cur.execute("""
        SELECT cr.book_id, cr.source_row_id, cr.book_role, cr.source_url, cr.source_status,
               c.course_title, c.semester, c.academic_year, c.branch_codes, c.branch_aliases
        FROM curriculum_recommendations cr
        JOIN courses c ON cr.course_id = c.course_id
        ORDER BY cr.source_row_id ASC;
    """).fetchall()
    conn.close()

    book_to_recs = defaultdict(list)
    for r in recs_rows:
        book_to_recs[r["book_id"]].append(dict(r))

    # Step 2: Prepare documents, IDs, and metadatas
    documents = []
    ids = []
    metadatas = []

    for b in books_rows:
        b_id = b["book_id"]
        recs = book_to_recs.get(b_id, [])
        doc_text = build_searchable_text(dict(b), recs)

        source_ids_str = ",".join(str(m["source_row_id"]) for m in recs)
        courses_str = "; ".join(sorted(set(m["course_title"] for m in recs)))
        branches_str = "; ".join(sorted(set(m["branch_codes"] for m in recs)))
        semesters_str = ", ".join(sorted(set(m["semester"] for m in recs)))
        roles_str = ", ".join(sorted(set(m["book_role"] for m in recs)))

        meta = {
            "book_id": b_id,
            "system_book_id": b["system_book_id"],
            "title": b["title"][:200], # truncated for metadata safety
            "author": (b["author"] or "")[:200],
            "publisher": (b["publisher"] or "")[:150],
            "isbn": b["isbn"] or "",
            "source_row_ids": source_ids_str,
            "courses_count": len(recs),
            "course_titles": courses_str[:500],
            "primary_branches": branches_str[:300],
            "primary_semesters": semesters_str[:100],
            "book_roles": roles_str,
            "is_syllabus_recommendation": True,
            "is_simulated_location": True
        }

        ids.append(f"book_{b_id}")
        documents.append(doc_text)
        metadatas.append(meta)

    # Step 3: Compute Embeddings using Sentence Transformers
    print(f"Loading SentenceTransformer model '{MODEL_NAME}'...")
    model = SentenceTransformer(MODEL_NAME)

    batch_size = 64
    print(f"Encoding {len(documents)} searchable book texts in batches of {batch_size}...")
    embeddings = model.encode(
        documents,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    ).tolist()

    # Step 4: Upsert into ChromaDB
    print(f"Upserting {len(ids)} vectors into ChromaDB collection '{COLLECTION_NAME}'...")
    # ChromaDB accepts batches of up to 500 records
    chroma_batch_size = 200
    for i in range(0, len(ids), chroma_batch_size):
        end = i + chroma_batch_size
        collection.upsert(
            ids=ids[i:end],
            embeddings=embeddings[i:end],
            documents=documents[i:end],
            metadatas=metadatas[i:end]
        )

    indexed_count = collection.count()
    print(f"[SUCCESS] ChromaDB index complete: {indexed_count} books indexed at: {chroma_dir}")
    return collection

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate and index JNTUK R23 book embeddings into ChromaDB.")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the vector index from scratch.")
    args = parser.parse_args()
    create_embeddings(rebuild=args.rebuild)
