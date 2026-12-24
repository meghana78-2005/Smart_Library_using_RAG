"""
src/semantic_search.py
=======================
Semantic search engine for the JNTUK R23 Smart Library System.
Uses Sentence Transformers (all-MiniLM-L6-v2) and ChromaDB with SQLite enrichment.
Preserves book_id and source_row_id traceability, distinguishes syllabus recommendations
from confirmed physical holdings, and labels rack/shelf locations as simulated.
"""
import os
import sys
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection
from src.chroma_compat import load_chromadb

chromadb = load_chromadb()

# Branch family matching helper (avoids substring bugs like "CSE" matching "CSE-AIDS")
BRANCH_FAMILY_MAP = {
    "CSE-AIDS": {"CSE-AIDS", "AIDS", "AI&DS"},
    "AIDS": {"CSE-AIDS", "AIDS", "AI&DS"},
    "AI&DS": {"CSE-AIDS", "AIDS", "AI&DS"},
    "CSE-AIML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
    "AIML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
    "AI&ML": {"CSE-AIML", "AIML", "AI&ML", "CSM"},
    "CIVIL": {"CIVIL", "CIVIL ENGINEERING"},
    "MECH": {"MECH", "MECHANICAL", "MECHANICAL ENGINEERING"},
}


def matches_branch(target_branch: str, branch_codes: str, branch_aliases: Optional[str]) -> bool:
    if not target_branch:
        return True
    target = target_branch.strip().upper()
    codes = [c.strip().upper() for c in (branch_codes or "").split("|") if c.strip()]
    aliases = [a.strip().upper() for a in (branch_aliases or "").split("|") if a.strip()] if branch_aliases else []
    all_tokens = set(codes + aliases)

    if target in all_tokens:
        return True

    target_family = BRANCH_FAMILY_MAP.get(target, {target})
    return bool(target_family.intersection(all_tokens))

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION_NAME = "jntuk_books"
MODEL_NAME = "all-MiniLM-L6-v2"

STANDARD_DISCLAIMER = (
    "Syllabus recommendation only; physical library availability at a specific college library "
    "is not confirmed. Rack and shelf locations are synthetic demonstration simulations."
)

class SemanticSearchEngine:
    def __init__(self, db_path: Path = DB_PATH, chroma_dir: Path = CHROMA_DIR):
        self.db_path = db_path
        self.chroma_dir = chroma_dir

        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found at {self.db_path}")
        if not self.chroma_dir.exists():
            raise FileNotFoundError(f"ChromaDB store not found at {self.chroma_dir}. Run embeddings.py first.")

        # Initialize ChromaDB client and collection
        self.chroma_client = chromadb.PersistentClient(path=str(self.chroma_dir))
        self.collection = self.chroma_client.get_collection(COLLECTION_NAME)

        # Initialize SentenceTransformer
        self.model = SentenceTransformer(MODEL_NAME)

    def search(
        self,
        query: str,
        top_k: int = 5,
        branch: Optional[str] = None,
        semester: Optional[str] = None,
        book_role: Optional[str] = None,
        min_similarity: float = 0.0
    ) -> Dict[str, Any]:
        """
        Executes semantic search over book embeddings and enriches results with SQLite metadata.
        Returns ranked books, full curriculum contexts, and explicit simulation disclaimers.
        """
        cleaned_query = " ".join(query.strip().split()) if query else ""
        if not cleaned_query:
            return {
                "query": query,
                "total_results": 0,
                "results": [],
                "message": "Query was empty. Please provide search terms."
            }

        # Encode query to vector
        query_embedding = self.model.encode(
            [cleaned_query],
            normalize_embeddings=True
        ).tolist()

        # Query ChromaDB (when academic filters are active, scan full small catalog so
        # smaller branches like EEE/MECH are not dropped before post-filtering)
        has_filters = bool(branch or semester or book_role)
        total_vectors = self.collection.count()
        fetch_k = total_vectors if has_filters else min(top_k * 4, total_vectors)
        chroma_res = self.collection.query(
            query_embeddings=query_embedding,
            n_results=fetch_k,
            include=["metadatas", "distances", "documents"]
        )

        if not chroma_res["ids"] or not chroma_res["ids"][0]:
            return {
                "query": cleaned_query,
                "total_results": 0,
                "results": [],
                "message": "No matching books found."
            }

        candidate_ids = chroma_res["ids"][0]
        distances = chroma_res["distances"][0]
        metadatas = chroma_res["metadatas"][0]

        # Connect to SQLite to enrich candidates with exact curriculum mappings
        conn = get_connection(self.db_path)
        cur = conn.cursor()

        results = []
        for doc_id, dist, meta in zip(candidate_ids, distances, metadatas):
            book_id = int(meta["book_id"])
            similarity_score = round(max(0.0, 1.0 - dist), 4)

            if similarity_score < min_similarity:
                continue

            # Fetch canonical book record
            book_row = cur.execute(
                "SELECT * FROM books WHERE book_id = ?;", (book_id,)
            ).fetchone()
            if not book_row:
                continue

            # Fetch all curriculum mappings for this book
            mappings_query = """
                SELECT cr.source_row_id, cr.book_role, cr.syllabus_author, cr.syllabus_publisher,
                       cr.syllabus_edition, cr.syllabus_year, cr.syllabus_isbn, cr.source_page,
                       cr.source_url, cr.source_status, cr.bibliographic_citation,
                       cr.catalog_verification_status, cr.verification_url, cr.source_notes,
                       cr.simulated_rack, cr.simulated_shelf,
                       c.course_title, c.semester, c.academic_year, c.branch_codes, c.branch_aliases
                FROM curriculum_recommendations cr
                JOIN courses c ON cr.course_id = c.course_id
                WHERE cr.book_id = ?
                ORDER BY cr.source_row_id ASC;
            """
            mapping_rows = cur.execute(mappings_query, (book_id,)).fetchall()

            # Apply optional academic filters (exact token + branch-family matching)
            if branch:
                mapping_rows = [
                    m for m in mapping_rows
                    if matches_branch(branch, m["branch_codes"], m["branch_aliases"])
                ]
            if semester:
                norm_s = semester.strip().lower()
                mapping_rows = [m for m in mapping_rows if m["semester"].lower() == norm_s]
            if book_role:
                norm_r = book_role.strip().lower()
                mapping_rows = [m for m in mapping_rows if m["book_role"].lower() == norm_r]

            if not mapping_rows and (branch or semester or book_role):
                # Candidate eliminated by explicit academic filters
                continue

            # Fetch distinct simulated locations for this book
            locations_rows = cur.execute(
                "SELECT rack_no, shelf_no, location_label FROM simulated_locations WHERE book_id = ?;",
                (book_id,)
            ).fetchall()

            # Build enriched curriculum mappings list
            curriculum_list = []
            for m in mapping_rows:
                curriculum_list.append({
                    "source_row_id": m["source_row_id"],
                    "course_title": m["course_title"],
                    "semester": m["semester"],
                    "academic_year": m["academic_year"],
                    "branch_codes": m["branch_codes"],
                    "branch_aliases": m["branch_aliases"],
                    "book_role": m["book_role"],
                    "syllabus_author": m["syllabus_author"],
                    "syllabus_publisher": m["syllabus_publisher"],
                    "syllabus_edition": m["syllabus_edition"],
                    "syllabus_year": m["syllabus_year"],
                    "source_page": m["source_page"],
                    "source_url": m["source_url"],
                    "source_status": m["source_status"],
                    "catalog_verification_status": m["catalog_verification_status"],
                    "bibliographic_citation": m["bibliographic_citation"],
                    "source_notes": m["source_notes"],
                    "simulated_rack": m["simulated_rack"],
                    "simulated_shelf": m["simulated_shelf"],
                    "location_label": f"Simulated Location: {m['simulated_rack']} / {m['simulated_shelf']}"
                })

            locations_list = [
                {
                    "rack_no": loc["rack_no"],
                    "shelf_no": loc["shelf_no"],
                    "location_label": loc["location_label"],
                    "is_simulated": True
                }
                for loc in locations_rows
            ]

            results.append({
                "book_id": book_id,
                "system_book_id": book_row["system_book_id"],
                "title": book_row["title"],
                "author": book_row["author"] if book_row["author"] else "Not available",
                "publisher": book_row["publisher"] if book_row["publisher"] else "Not available",
                "catalog_edition": book_row["catalog_edition"] if book_row["catalog_edition"] else "Not available",
                "catalog_year": book_row["catalog_year"] if book_row["catalog_year"] else "Not available",
                "isbn": book_row["isbn"] if book_row["isbn"] else "Not available",
                "description": book_row["description"] if book_row["description"] else "Not available",
                "similarity_score": similarity_score,
                "cosine_distance": round(dist, 4),
                "curriculum_mappings": curriculum_list,
                "simulated_locations": locations_list,
                "is_syllabus_recommendation": bool(curriculum_list),
                "is_simulated_location": bool(locations_list),
                "inventory_status": "Inventory copy tracking not available in current dataset",
                "disclaimer": STANDARD_DISCLAIMER
            })

            if len(results) >= top_k:
                break

        conn.close()

        return {
            "query": cleaned_query,
            "total_results": len(results),
            "results": results
        }

if __name__ == "__main__":
    engine = SemanticSearchEngine()
    test_q = "books for learning Python programming"
    print(f"Testing search for: '{test_q}'")
    out = engine.search(test_q, top_k=3)
    print(f"Found {out['total_results']} results:")
    for r in out["results"]:
        print(f"\n[{r['similarity_score']}] {r['title']} by {r['author']}")
        print(f"  System ID: {r['system_book_id']} (Book ID: {r['book_id']})")
        print(f"  Curriculum Courses: {[c['course_title'] for c in r['curriculum_mappings']]}")
        print(f"  Locations: {[loc['location_label'] for loc in r['simulated_locations']]}")
