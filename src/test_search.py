"""
src/test_search.py
===================
Test suite for Phase 2 semantic retrieval.
Evaluates multiple queries (technical, academic, out-of-domain, empty),
verifies that returned IDs map to valid SQLite records, and checks disclaimer compliance.
"""
import sys
import sqlite3
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection
from src.semantic_search import SemanticSearchEngine, STANDARD_DISCLAIMER

BASE_DIR = Path(__file__).resolve().parent.parent

def run_tests():
    print("=" * 70)
    print("PHASE 2: SEMANTIC RETRIEVAL TEST SUITE")
    print("=" * 70)

    engine = SemanticSearchEngine()
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    test_cases = [
        {
            "name": "Natural Language Programming Query",
            "query": "books for learning Python programming",
            "top_k": 3,
            "filters": {}
        },
        {
            "name": "Branch & Semester Specific Query",
            "query": "machine learning textbooks for CSE second year",
            "top_k": 3,
            "filters": {}
        },
        {
            "name": "Filtered Search (Branch=CSE, Role=textbook)",
            "query": "data structures and algorithms",
            "top_k": 3,
            "filters": {"branch": "CSE", "book_role": "textbook"}
        },
        {
            "name": "Civil Engineering Subject Query",
            "query": "fluid mechanics and hydraulics",
            "top_k": 3,
            "filters": {"branch": "CIVIL"}
        },
        {
            "name": "Author & Subject Specific Query",
            "query": "operating systems Silberschatz Galvin",
            "top_k": 3,
            "filters": {}
        },
        {
            "name": "Out-of-Domain / Negative Query (Should have distinctly low similarity)",
            "query": "recipe for baking chocolate chip cookies",
            "top_k": 3,
            "filters": {}
        },
        {
            "name": "Empty Query Handling",
            "query": "   ",
            "top_k": 3,
            "filters": {}
        }
    ]

    for idx, tc in enumerate(test_cases, 1):
        print(f"\n[{idx}/{len(test_cases)}] Running Test: {tc['name']}")
        print(f"Query: \"{tc['query']}\" | Filters: {tc['filters']}")

        res = engine.search(
            query=tc["query"],
            top_k=tc["top_k"],
            branch=tc["filters"].get("branch"),
            semester=tc["filters"].get("semester"),
            book_role=tc["filters"].get("book_role")
        )

        # Handle empty query case
        if not tc["query"].strip():
            assert res["total_results"] == 0, "Empty query must return 0 results"
            print("[PASSED] Handled empty query safely without errors.")
            continue

        print(f"Returned {res['total_results']} ranked results:")
        for r_idx, r in enumerate(res["results"], 1):
            print(f"  {r_idx}. [{r['similarity_score']:.4f}] \"{r['title']}\" by {r['author']}")
            print(f"     System ID: {r['system_book_id']} (Book ID: {r['book_id']})")
            print(f"     Prescribed Courses ({len(r['curriculum_mappings'])}): {[c['course_title'] for c in r['curriculum_mappings']]}")
            print(f"     Locations ({len(r['simulated_locations'])}): {[loc['location_label'] for loc in r['simulated_locations']]}")

            # Verification 1: Confirm book_id exists in SQLite
            db_book = cur.execute("SELECT * FROM books WHERE book_id = ?;", (r["book_id"],)).fetchone()
            assert db_book is not None, f"book_id {r['book_id']} not found in SQLite books table!"
            assert db_book["title"] == r["title"], "Book title mismatch between ChromaDB and SQLite!"

            # Verification 2: Confirm all source_row_ids exist in curriculum_recommendations
            for m in r["curriculum_mappings"]:
                s_id = m["source_row_id"]
                db_rec = cur.execute("SELECT * FROM curriculum_recommendations WHERE source_row_id = ?;", (s_id,)).fetchone()
                assert db_rec is not None, f"source_row_id {s_id} not found in SQLite curriculum_recommendations!"
                assert db_rec["book_id"] == r["book_id"], f"source_row_id {s_id} references a different book_id!"

            # Verification 3: Confirm disclaimers and simulated location flags
            assert r["is_syllabus_recommendation"] is True, "Missing is_syllabus_recommendation flag!"
            assert r["is_simulated_location"] is True, "Missing is_simulated_location flag!"
            assert r["disclaimer"] == STANDARD_DISCLAIMER, "Missing standard disclaimer!"
            assert r["inventory_status"] == "Inventory copy tracking not available in current dataset"

    # Specific negative test verification
    negative_res = engine.search("recipe for baking chocolate chip cookies", top_k=1)
    if negative_res["results"]:
        top_neg_score = negative_res["results"][0]["similarity_score"]
        print(f"\n[Negative Query Calibration] Out-of-domain query top score: {top_neg_score:.4f}")
        # Contrast with relevant query
        pos_res = engine.search("books for learning Python programming", top_k=1)
        top_pos_score = pos_res["results"][0]["similarity_score"]
        print(f"[Positive Query Calibration] Relevant programming query top score: {top_pos_score:.4f}")
        assert top_pos_score > top_neg_score + 0.15, (
            f"Expected positive score ({top_pos_score}) to be significantly higher than negative ({top_neg_score})"
        )
        print("[PASSED] High score divergence confirmed between relevant and irrelevant queries.")

    conn.close()
    print("\n" + "=" * 70)
    print("ALL RETRIEVAL & INTEGRITY TESTS PASSED (PHASE 2 COMPLETE)")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
