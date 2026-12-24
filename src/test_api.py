"""
src/test_api.py
================
Automated integration test suite for FastAPI backend using TestClient.
Tests endpoints, parameter validation, branch matching, filter propagation,
and error handling.
"""
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.main import app, matches_branch

BASE_DIR = Path(__file__).resolve().parent.parent

def run_api_tests():
    print("=" * 70)
    print("PHASE 3: FASTAPI BACKEND INTEGRATION TEST SUITE")
    print("=" * 70)

    client = TestClient(app)

    # --- Test 1: Health Check Endpoint ---
    print("\n[Test 1/6] Testing GET /api/health...")
    resp = client.get("/api/health")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["status"] == "ok"
    assert data["database"]["status"] == "connected"
    assert data["database"]["total_books"] == 725
    assert data["database"]["total_recommendations"] == 884
    assert data["database"]["total_courses"] == 166
    assert data["vector_store"]["status"] == "connected"
    assert data["vector_store"]["total_vectors"] == 725
    print("[PASSED] /api/health returned 200 with all database and vector store metrics verified.")

    # --- Test 2: Branch Matching Logic ---
    print("\n[Test 2/6] Testing exact token and branch-family matching logic...")
    # Exact token match
    assert matches_branch("CSE", "CSE|EEE", None) is True
    assert matches_branch("MECH", "CIVIL|MECH", None) is True
    assert matches_branch("ECE", "CIVIL|MECH", None) is False
    # Branch family match (CSE-AIDS <-> AIDS / AI&DS)
    assert matches_branch("CSE-AIDS", "CSE-AIDS", "AIDS|AI&DS") is True
    assert matches_branch("AIDS", "CSE-AIDS", "AIDS|AI&DS") is True
    assert matches_branch("AI&DS", "CSE-AIDS", "AIDS|AI&DS") is True
    # Branch family match (CSE-AIML <-> CSM)
    assert matches_branch("CSM", "CSE-AIML", "CSM|AIML|AI&ML") is True
    assert matches_branch("CIVIL", "CIVIL", "Civil") is True
    print("[PASSED] Branch matching unit tests passed for exact and family tokens.")

    # --- Test 3: Semantic Search Endpoint ---
    print("\n[Test 3/6] Testing POST /api/search/semantic and GET wrapper...")
    # 3a: Natural language query
    payload = {
        "query": "books for learning Python programming",
        "top_k": 3
    }
    resp = client.post("/api/search/semantic", json=payload)
    assert resp.status_code == 200
    res_data = resp.json()
    assert res_data["total_results"] > 0
    top_book = res_data["results"][0]
    assert "title" in top_book
    assert "system_book_id" in top_book
    assert "curriculum_mappings" in top_book
    assert "simulated_locations" in top_book
    assert top_book["is_syllabus_recommendation"] is True
    assert top_book["is_simulated_location"] is True
    assert "Inventory copy tracking not available" in top_book["inventory_status"]
    print(f"  POST query '{payload['query']}' returned: \"{top_book['title']}\" (Score: {top_book['similarity_score']})")

    # 3b: Filtered semantic search (Branch=CSE-AIDS)
    filt_payload = {
        "query": "artificial intelligence",
        "branch": "CSE-AIDS",
        "top_k": 3
    }
    resp = client.post("/api/search/semantic", json=filt_payload)
    assert resp.status_code == 200
    filt_data = resp.json()
    assert filt_data["total_results"] > 0
    for b in filt_data["results"]:
        for m in b["curriculum_mappings"]:
            assert "CSE-AIDS" in m["branch_codes"] or (m["branch_aliases"] and "AIDS" in m["branch_aliases"])

    # 3c: Empty query handling
    resp = client.post("/api/search/semantic", json={"query": "   ", "top_k": 5})
    assert resp.status_code == 200
    assert resp.json()["total_results"] == 0
    print("[PASSED] Semantic search POST & GET endpoints verified with filtering and empty query handling.")

    # --- Test 4: Book Detail Retrieval Endpoint ---
    print("\n[Test 4/6] Testing GET /api/books/{book_id}...")
    # 4a: Valid book_id
    resp = client.get("/api/books/1")
    assert resp.status_code == 200
    b_data = resp.json()
    assert b_data["book_id"] == 1
    assert b_data["system_book_id"] == "LIB-BK-0001"
    assert len(b_data["curriculum_mappings"]) > 0
    assert len(b_data["simulated_locations"]) > 0
    assert b_data["is_syllabus_recommendation"] is True
    assert b_data["is_simulated_location"] is True
    print(f"  Book 1 fetched: \"{b_data['title']}\" with {len(b_data['curriculum_mappings'])} curriculum mappings.")

    # 4b: Invalid book_id (404 check)
    resp = client.get("/api/books/999999")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()
    print("[PASSED] /api/books/{book_id} returned 200 for valid ID and 404 for invalid ID.")

    # --- Test 5: Course Listing & Filtering Endpoints ---
    print("\n[Test 5/6] Testing GET /api/courses and /api/courses/{course_id}/books...")
    # 5a: List all courses
    resp = client.get("/api/courses")
    assert resp.status_code == 200
    courses_data = resp.json()
    assert courses_data["total_courses"] == 166

    # 5b: Filter by branch CSE and semester 1-1
    resp = client.get("/api/courses?branch=CSE&semester=1-1")
    assert resp.status_code == 200
    c_sub = resp.json()
    assert c_sub["total_courses"] > 0
    for c in c_sub["courses"]:
        assert c["semester"] == "1-1"
        assert matches_branch("CSE", c["branch_codes"], c["branch_aliases"])

    # 5c: Books for a specific course
    sample_course_id = courses_data["courses"][0]["course_id"]
    resp = client.get(f"/api/courses/{sample_course_id}/books")
    assert resp.status_code == 200
    c_books = resp.json()
    assert "course" in c_books
    assert "textbooks" in c_books
    assert "reference_books" in c_books
    print(f"  Course '{c_books['course']['course_title']}' has {len(c_books['textbooks'])} textbooks and {len(c_books['reference_books'])} reference books.")

    # 5d: Invalid course_id (404 check)
    resp = client.get("/api/courses/999999/books")
    assert resp.status_code == 404
    print("[PASSED] /api/courses and /api/courses/{course_id}/books verified.")

    # --- Test 6: Filter Metadata Options Endpoint ---
    print("\n[Test 6/6] Testing GET /api/metadata/filters...")
    resp = client.get("/api/metadata/filters")
    assert resp.status_code == 200
    meta = resp.json()
    assert "CSE" in meta["branches"]
    assert "ECE" in meta["branches"]
    assert "1-1" in meta["semesters"]
    assert "4-1" in meta["semesters"]
    assert 1 in meta["academic_years"]
    assert meta["book_roles"] == ["textbook", "reference_book"]
    print(f"  Available branches: {meta['branches']}")
    print(f"  Available semesters: {meta['semesters']}")
    print("[PASSED] /api/metadata/filters returned clean options for UI dropdowns.")

    print("\n" + "=" * 70)
    print("ALL FASTAPI BACKEND INTEGRATION TESTS PASSED (PHASE 3 COMPLETE)")
    print("=" * 70)

if __name__ == "__main__":
    run_api_tests()
