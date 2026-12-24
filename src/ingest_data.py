"""
src/ingest_data.py
===================
Reproducible, conflict-safe dataset ingestion script for JNTUK R23 Smart Library System.
Loads data from the original CSV into SQLite without fabricating data or dropping rows.
"""
import csv
import sys
from pathlib import Path
import sqlite3

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DB_PATH, get_connection, create_tables

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv"

def clean_str(val):
    """Trims whitespace and treats empty strings / null markers as Python None (SQL NULL)."""
    if val is None:
        return None
    s = " ".join(str(val).strip().split())
    if not s or s.lower() in ("nan", "none", "null"):
        return None
    return s

def norm(val):
    """Normalizes string for comparison (case-insensitive, whitespace collapsed)."""
    s = clean_str(val)
    return s.lower() if s is not None else None

def ingest_dataset(csv_path: Path = CSV_PATH, db_path: Path = DB_PATH):
    if not csv_path.exists():
        raise FileNotFoundError(f"Source CSV not found at: {csv_path}")

    print(f"Reading dataset from: {csv_path}")
    conn = get_connection(db_path)
    create_tables(conn)
    cursor = conn.cursor()

    # Step 1: Read all raw rows as strings using csv.DictReader to avoid any type coercion
    raw_rows = []
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        raw_rows = list(reader)

    total_rows = len(raw_rows)
    print(f"Total rows read from CSV: {total_rows}")
    if total_rows != 884:
        raise ValueError(f"Expected 884 rows, found {total_rows}!")

    # Step 2: Ingest Courses (Unique by course_title, regulation, semester, branch_codes, branch_aliases)
    courses_map = {} # (course_title, regulation, semester, branch_codes, branch_aliases) -> course_id
    for row in raw_rows:
        c_title = clean_str(row["course_title"])
        c_univ = clean_str(row["university"]) or "JNTUK"
        c_reg = clean_str(row["regulation"]) or "R23"
        c_branch = clean_str(row["branch_codes"])
        c_aliases = clean_str(row["branch_aliases"])
        c_year = int(clean_str(row["academic_year"]))
        c_sem = clean_str(row["semester"])

        course_key = (c_title, c_reg, c_sem, c_branch, c_aliases)
        if course_key not in courses_map:
            cursor.execute("""
            INSERT INTO courses (course_title, university, regulation, branch_codes, branch_aliases, academic_year, semester)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (c_title, c_univ, c_reg, c_branch, c_aliases, c_year, c_sem))
            courses_map[course_key] = cursor.lastrowid

    print(f"Ingested {len(courses_map)} unique courses into 'courses'.")

    # Step 3: Conflict-Safe Book Deduplication
    # A book is only merged if title & author match AND there are no bibliographic conflicts.
    # Rows with missing authors are NEVER merged with known authors.
    canonical_books = [] # list of dicts: book_id, system_book_id, title, author, publisher, etc.
    row_book_id_assignments = [] # 1-to-1 matching each raw row to an assigned book_id

    for idx, row in enumerate(raw_rows, start=1):
        r_title = clean_str(row["book_title"])
        r_author = clean_str(row["authors"])
        r_publisher = clean_str(row["publisher"])
        r_edition = clean_str(row["edition"])
        r_year = clean_str(row["publication_year"])
        r_isbn = clean_str(row["isbn"])
        r_verif_status = clean_str(row["catalog_verification_status"])
        r_verif_url = clean_str(row["verification_url"])

        matched_book_id = None

        # Only attempt merge if author is known
        if r_author is not None:
            norm_title = norm(r_title)
            norm_author = norm(r_author)

            for b in canonical_books:
                if norm(b["title"]) == norm_title and norm(b["author"]) == norm_author:
                    # Check for bibliographic conflicts
                    conflict = False
                    for field, r_val in [
                        ("publisher", r_publisher),
                        ("catalog_edition", r_edition),
                        ("catalog_year", r_year),
                        ("isbn", r_isbn),
                    ]:
                        b_val = b[field]
                        if b_val is not None and r_val is not None and norm(b_val) != norm(r_val):
                            conflict = True
                            break

                    if not conflict:
                        matched_book_id = b["book_id"]
                        # Enrich candidate if it lacked fields that this row provides
                        if b["publisher"] is None and r_publisher is not None:
                            b["publisher"] = r_publisher
                        if b["catalog_edition"] is None and r_edition is not None:
                            b["catalog_edition"] = r_edition
                        if b["catalog_year"] is None and r_year is not None:
                            b["catalog_year"] = r_year
                        if b["isbn"] is None and r_isbn is not None:
                            b["isbn"] = r_isbn
                        if b["verification_url"] is None and r_verif_url is not None:
                            b["verification_url"] = r_verif_url
                        break

        if matched_book_id is None:
            new_id = len(canonical_books) + 1
            canonical_books.append({
                "book_id": new_id,
                "system_book_id": f"LIB-BK-{new_id:04d}",
                "title": r_title,
                "author": r_author,
                "publisher": r_publisher,
                "catalog_edition": r_edition,
                "catalog_year": r_year,
                "isbn": r_isbn,
                "description": None,
                "catalog_verification_status": r_verif_status,
                "verification_url": r_verif_url
            })
            row_book_id_assignments.append(new_id)
        else:
            row_book_id_assignments.append(matched_book_id)

    # Insert all canonical books
    for b in canonical_books:
        cursor.execute("""
        INSERT INTO books (book_id, system_book_id, title, author, publisher, catalog_edition, catalog_year, isbn, description, catalog_verification_status, verification_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            b["book_id"],
            b["system_book_id"],
            b["title"],
            b["author"],
            b["publisher"],
            b["catalog_edition"],
            b["catalog_year"],
            b["isbn"],
            b["description"],
            b["catalog_verification_status"],
            b["verification_url"]
        ))

    print(f"Ingested {len(canonical_books)} distinct conflict-safe books into 'books'.")

    # Step 4: Ingest Curriculum Recommendations (Preserves 100% of all 884 rows)
    distinct_locations_set = set() # (book_id, rack, shelf)

    for idx, row in enumerate(raw_rows, start=1):
        c_title = clean_str(row["course_title"])
        c_reg = clean_str(row["regulation"]) or "R23"
        c_branch = clean_str(row["branch_codes"])
        c_aliases = clean_str(row["branch_aliases"])
        c_sem = clean_str(row["semester"])
        course_id = courses_map[(c_title, c_reg, c_sem, c_branch, c_aliases)]

        assigned_book_id = row_book_id_assignments[idx - 1]
        book_role = clean_str(row["book_role"])
        s_title = clean_str(row["book_title"]) # Exact row title
        s_author = clean_str(row["authors"])
        s_pub = clean_str(row["publisher"])
        s_ed = clean_str(row["edition"])
        s_yr = clean_str(row["publication_year"])
        s_isbn = clean_str(row["isbn"])
        s_page = clean_str(row["source_page"])
        s_url = clean_str(row["source_url"])
        s_status = clean_str(row["source_status"])
        s_citation = clean_str(row["bibliographic_citation"])
        s_verif_status = clean_str(row["catalog_verification_status"])
        s_verif_url = clean_str(row["verification_url"])
        s_notes = clean_str(row["notes"])
        s_rack = clean_str(row["library_location_rack"])
        s_shelf = clean_str(row["library_location_shelf"])

        cursor.execute("""
        INSERT INTO curriculum_recommendations (
            source_row_id, course_id, book_id, book_role,
            syllabus_book_title, syllabus_author, syllabus_publisher, syllabus_edition, syllabus_year, syllabus_isbn,
            source_page, source_url, source_status, bibliographic_citation,
            catalog_verification_status, verification_url, source_notes,
            simulated_rack, simulated_shelf
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            idx, course_id, assigned_book_id, book_role,
            s_title, s_author, s_pub, s_ed, s_yr, s_isbn,
            s_page, s_url, s_status, s_citation,
            s_verif_status, s_verif_url, s_notes,
            s_rack, s_shelf
        ))

        distinct_locations_set.add((assigned_book_id, s_rack, s_shelf))

    print(f"Ingested {total_rows} curriculum recommendations (100% rows preserved).")

    # Step 5: Ingest Simulated Locations (Composite key preserving all distinct locations)
    for b_id, rack, shelf in sorted(distinct_locations_set):
        label = f"Simulated Location: {rack} / {shelf}"
        cursor.execute("""
        INSERT INTO simulated_locations (book_id, rack_no, shelf_no, location_label, is_simulated)
        VALUES (?, ?, ?, ?, 1)
        """, (b_id, rack, shelf, label))

    print(f"Ingested {len(distinct_locations_set)} distinct simulated locations into 'simulated_locations'.")

    conn.commit()
    conn.close()
    print("Ingestion transaction committed successfully.")

if __name__ == "__main__":
    ingest_dataset()
