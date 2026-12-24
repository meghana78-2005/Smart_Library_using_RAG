"""
src/validate_data.py
=====================
Exhaustive verification script for Phase 1.
Tests all 884 rows across all 23 original CSV columns (20,332 data points),
verifying NULL preservation, data integrity, and strict traceability.
"""
import csv
import sys
import sqlite3
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv"

def is_empty_or_null(val):
    """Determines whether a value represents an empty / missing value."""
    if val is None:
        return True
    s = str(val).strip()
    return not s or s.lower() in ("nan", "none", "null")

def values_match(csv_val, db_val):
    """Accurately compares CSV string values against database values handling NULLs and formats."""
    csv_null = is_empty_or_null(csv_val)
    db_null = is_empty_or_null(db_val)

    if csv_null and db_null:
        return True
    if csv_null != db_null:
        return False

    c_str = " ".join(str(csv_val).strip().split())
    d_str = " ".join(str(db_val).strip().split())

    if c_str == d_str:
        return True

    # Numeric comparison fallback (e.g. "1" vs 1 or "2018" vs 2018)
    try:
        if float(c_str) == float(d_str):
            return True
    except (ValueError, TypeError):
        pass

    return False

def run_validation(csv_path: Path = CSV_PATH, db_path: Path = DB_PATH):
    print("=" * 70)
    print("PHASE 1: AUTOMATED DATABASE & DATASET VALIDATION")
    print("=" * 70)

    if not csv_path.exists():
        raise FileNotFoundError(f"Source CSV not found: {csv_path}")
    if not db_path.exists():
        raise FileNotFoundError(f"SQLite DB not found: {db_path}")

    # Read raw CSV rows as string dicts
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        raw_rows = list(reader)

    total_rows = len(raw_rows)
    print(f"Loaded {total_rows} rows from raw CSV.")
    assert total_rows == 884, f"Expected 884 rows, got {total_rows}"

    conn = get_connection(db_path)
    cur = conn.cursor()

    # --- Check 1: Foreign Key Referential Integrity ---
    print("\n[Check 1/7] Testing foreign key referential integrity...")
    fk_errors = cur.execute("PRAGMA foreign_key_check;").fetchall()
    assert len(fk_errors) == 0, f"Foreign key errors detected: {fk_errors}"
    print("[PASSED] PRAGMA foreign_key_check (0 violations).")

    # --- Check 2: Total Curriculum Mappings Count ---
    print("\n[Check 2/7] Testing curriculum recommendations row count...")
    recs_count = cur.execute("SELECT COUNT(*) FROM curriculum_recommendations;").fetchone()[0]
    assert recs_count == 884, f"Expected 884 recommendations, got {recs_count}"
    print(f"[PASSED] Exact 884 rows confirmed in 'curriculum_recommendations' (count = {recs_count}).")

    # --- Check 3: Line-by-Line Traceability ---
    print("\n[Check 3/7] Testing source_row_id distinct line traceability...")
    distinct_source_ids = cur.execute("SELECT COUNT(DISTINCT source_row_id) FROM curriculum_recommendations;").fetchone()[0]
    assert distinct_source_ids == 884, f"Traceability violated: {distinct_source_ids} != 884"
    min_id, max_id = cur.execute("SELECT MIN(source_row_id), MAX(source_row_id) FROM curriculum_recommendations;").fetchone()
    assert min_id == 1 and max_id == 884, f"Source row IDs range violation: {min_id} to {max_id}"
    print(f"[PASSED] All source_row_ids span perfectly from 1 to 884 without gaps or duplicates.")

    # --- Check 4: Exhaustive 20,332-Cell Validation Across All 23 CSV Columns ---
    print("\n[Check 4/7] Testing all 884 rows across all 23 source columns cell-by-cell...")
    mismatches = []
    
    # Pre-fetch all view rows mapped by source_row_id for fast in-memory comparison
    view_rows = cur.execute("SELECT * FROM curriculum_book_view ORDER BY source_row_id ASC;").fetchall()
    assert len(view_rows) == 884, f"View row count mismatch: {len(view_rows)} != 884"

    columns_to_validate = [
        ("university", "university"),
        ("regulation", "regulation"),
        ("branch_codes", "branch_codes"),
        ("branch_aliases", "branch_aliases"),
        ("academic_year", "academic_year"),
        ("semester", "semester"),
        ("course_title", "course_title"),
        ("book_role", "book_role"),
        ("book_title", "book_title"),
        ("authors", "syllabus_author"),
        ("publisher", "syllabus_publisher"),
        ("edition", "syllabus_edition"),
        ("publication_year", "syllabus_year"),
        ("isbn", "syllabus_isbn"),
        ("source_page", "source_page"),
        ("source_url", "source_url"),
        ("source_status", "source_status"),
        ("notes", "source_notes"),
        ("bibliographic_citation", "bibliographic_citation"),
        ("catalog_verification_status", "catalog_verification_status"),
        ("verification_url", "verification_url"),
        ("library_location_rack", "simulated_rack"),
        ("library_location_shelf", "simulated_shelf"),
    ]

    for idx, csv_row in enumerate(raw_rows):
        source_id = idx + 1
        db_row = view_rows[idx]
        assert db_row["source_row_id"] == source_id, f"Row ID ordering mismatch at {source_id}"

        for csv_col, db_col in columns_to_validate:
            c_val = csv_row[csv_col]
            d_val = db_row[db_col]
            if not values_match(c_val, d_val):
                mismatches.append({
                    "row": source_id,
                    "column": csv_col,
                    "csv_value": repr(c_val),
                    "db_value": repr(d_val)
                })

    if mismatches:
        print(f"FAILED: Found {len(mismatches)} cell mismatches. First 5 mismatches:")
        for m in mismatches[:5]:
            print(f"  Row {m['row']}, Col {m['column']}: CSV={m['csv_value']} vs DB={m['db_value']}")
        raise AssertionError(f"Cell-by-cell validation failed with {len(mismatches)} discrepancies!")
    
    total_cells = 884 * 23
    print(f"[PASSED] All 20,332 data points (884 rows x 23 columns) matched with 100% fidelity.")

    # --- Check 5: ISBN Preservation & Deduplication ---
    print("\n[Check 5/7] Testing ISBN preservation and conflict-safe counts...")
    raw_isbn_count = sum(1 for r in raw_rows if not is_empty_or_null(r["isbn"]))
    rec_isbn_count = cur.execute("SELECT COUNT(*) FROM curriculum_recommendations WHERE syllabus_isbn IS NOT NULL;").fetchone()[0]
    assert rec_isbn_count == raw_isbn_count == 9, f"ISBN count mismatch: recs={rec_isbn_count}, raw={raw_isbn_count}"

    raw_distinct_isbns = len(set(r["isbn"].strip() for r in raw_rows if not is_empty_or_null(r["isbn"])))
    catalog_distinct_isbns = cur.execute("SELECT COUNT(DISTINCT isbn) FROM books WHERE isbn IS NOT NULL;").fetchone()[0]
    assert raw_distinct_isbns == catalog_distinct_isbns == 8, f"Catalog distinct ISBN mismatch: {catalog_distinct_isbns} != {raw_distinct_isbns}"
    print(f"[PASSED] ISBN preservation confirmed: exactly 9 recommendations have ISBNs, representing 8 distinct ISBNs in catalog.")

    # --- Check 6: Multi-Location Preservation in simulated_locations ---
    print("\n[Check 6/7] Testing simulated_locations count and multi-location preservation...")
    expected_locations = cur.execute("""
        SELECT COUNT(DISTINCT book_id || '_' || simulated_rack || '_' || simulated_shelf)
        FROM curriculum_recommendations;
    """).fetchone()[0]
    actual_locations = cur.execute("SELECT COUNT(*) FROM simulated_locations;").fetchone()[0]
    assert actual_locations == expected_locations, f"Location mismatch: {actual_locations} != {expected_locations}"
    print(f"[PASSED] All {actual_locations} distinct (book, rack, shelf) locations preserved in 'simulated_locations'.")

    # --- Check 7: Non-Fabrication Check ---
    print("\n[Check 7/7] Testing non-fabrication of metadata...")
    fake_authors = cur.execute("SELECT COUNT(*) FROM books WHERE author IN ('Unknown', 'N/A', 'Not available', 'None');").fetchone()[0]
    assert fake_authors == 0, f"Detected fabricated placeholder authors: {fake_authors}"

    fake_isbns = cur.execute("SELECT COUNT(*) FROM books WHERE isbn IN ('Unknown', 'N/A', 'None', '0');").fetchone()[0]
    assert fake_isbns == 0, f"Detected fabricated placeholder ISBNs: {fake_isbns}"

    # Confirm nulls preserved in books
    null_authors = cur.execute("SELECT COUNT(*) FROM books WHERE author IS NULL;").fetchone()[0]
    null_isbns = cur.execute("SELECT COUNT(*) FROM books WHERE isbn IS NULL;").fetchone()[0]
    print(f"[PASSED] Confirmed no placeholder strings injected. NULLs preserved: {null_authors} books with NULL author, {null_isbns} books with NULL ISBN.")

    conn.close()
    print("\n" + "=" * 70)
    print("ALL 7 VALIDATION SUITES PASSED (PHASE 1 COMPLETE)")
    print("=" * 70)

if __name__ == "__main__":
    run_validation()
