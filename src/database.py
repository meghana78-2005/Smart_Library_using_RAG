"""
src/database.py
================
Database connection management and schema definition for the JNTUK R23 Smart Library System.
Uses SQLite with foreign key enforcement and RESTRICT constraints to prevent data loss.
"""
import os
import sqlite3
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "library.db"

def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Returns an SQLite connection configured with Row factory and foreign keys enabled."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def create_tables(conn: sqlite3.Connection):
    """Creates the normalized tables, indexes, and compatibility view."""
    cursor = conn.cursor()

    # Drop existing view and tables in reverse dependency order if recreating
    cursor.execute("DROP VIEW IF EXISTS curriculum_book_view;")
    cursor.execute("DROP TABLE IF EXISTS simulated_locations;")
    cursor.execute("DROP TABLE IF EXISTS curriculum_recommendations;")
    cursor.execute("DROP TABLE IF EXISTS books;")
    cursor.execute("DROP TABLE IF EXISTS courses;")

    # 1. COURSES: Academic syllabus hierarchy
    cursor.execute("""
    CREATE TABLE courses (
        course_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_title TEXT NOT NULL,
        university TEXT NOT NULL DEFAULT 'JNTUK',
        regulation TEXT NOT NULL DEFAULT 'R23',
        branch_codes TEXT NOT NULL,
        branch_aliases TEXT,
        academic_year INTEGER NOT NULL,
        semester TEXT NOT NULL
    );
    """)

    # Index for fast course lookups and distinct integrity
    cursor.execute("""
    CREATE UNIQUE INDEX idx_courses_unique 
    ON courses (course_title, regulation, semester, branch_codes, IFNULL(branch_aliases, ''));
    """)

    # 2. BOOKS: Deduplicated catalog of distinct works (conflict-safe)
    cursor.execute("""
    CREATE TABLE books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        system_book_id TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        author TEXT,
        publisher TEXT,
        catalog_edition TEXT,
        catalog_year TEXT,
        isbn TEXT,
        description TEXT,
        catalog_verification_status TEXT,
        verification_url TEXT
    );
    """)

    # 3. CURRICULUM_RECOMMENDATIONS: Preserves all 884 rows losslessly with line-by-line traceability
    cursor.execute("""
    CREATE TABLE curriculum_recommendations (
        recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_row_id INTEGER NOT NULL UNIQUE,
        course_id INTEGER NOT NULL REFERENCES courses(course_id) ON DELETE RESTRICT,
        book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE RESTRICT,
        book_role TEXT NOT NULL CHECK (book_role IN ('textbook', 'reference_book')),
        syllabus_book_title TEXT NOT NULL,
        syllabus_author TEXT,
        syllabus_publisher TEXT,
        syllabus_edition TEXT,
        syllabus_year TEXT,
        syllabus_isbn TEXT,
        source_page TEXT,
        source_url TEXT NOT NULL,
        source_status TEXT NOT NULL,
        bibliographic_citation TEXT,
        catalog_verification_status TEXT NOT NULL,
        verification_url TEXT,
        source_notes TEXT NOT NULL,
        simulated_rack TEXT NOT NULL,
        simulated_shelf TEXT NOT NULL
    );
    """)

    # 4. SIMULATED_LOCATIONS: Holds all distinct (book, rack, shelf) combinations without arbitrary pruning
    cursor.execute("""
    CREATE TABLE simulated_locations (
        location_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE RESTRICT,
        rack_no TEXT NOT NULL,
        shelf_no TEXT NOT NULL,
        location_label TEXT NOT NULL,
        is_simulated INTEGER NOT NULL DEFAULT 1,
        UNIQUE (book_id, rack_no, shelf_no)
    );
    """)

    # Indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_courses_branch ON courses(branch_codes);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_courses_semester ON courses(semester);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cr_course ON curriculum_recommendations(course_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cr_book ON curriculum_recommendations(book_id);")

    # 5. COMPATIBILITY VIEW: Mapping both catalog and syllabus fields, plus exact CSV column aliases
    cursor.execute("""
    CREATE VIEW curriculum_book_view AS
    SELECT 
        cr.source_row_id,
        b.book_id,
        b.system_book_id,
        b.title AS catalog_title,
        cr.syllabus_book_title AS title,
        cr.syllabus_book_title AS book_title,
        b.author AS catalog_author,
        cr.syllabus_author,
        cr.syllabus_author AS authors,
        b.publisher AS catalog_publisher,
        cr.syllabus_publisher,
        cr.syllabus_publisher AS publisher,
        b.catalog_edition AS edition,
        cr.syllabus_edition,
        b.catalog_year AS publication_year,
        cr.syllabus_year,
        b.isbn,
        cr.syllabus_isbn,
        b.description,
        c.university,
        c.regulation,
        c.course_title,
        c.semester,
        c.academic_year,
        c.branch_codes,
        c.branch_aliases,
        cr.book_role,
        cr.source_page,
        cr.source_url,
        cr.source_status,
        cr.source_notes,
        cr.source_notes AS notes,
        cr.bibliographic_citation,
        cr.catalog_verification_status,
        cr.verification_url,
        cr.simulated_rack,
        cr.simulated_rack AS library_location_rack,
        cr.simulated_rack AS rack_number,
        cr.simulated_shelf,
        cr.simulated_shelf AS library_location_shelf,
        cr.simulated_shelf AS shelf_number,
        ('Simulated Location: ' || cr.simulated_rack || ' / ' || cr.simulated_shelf) AS location_label
    FROM curriculum_recommendations cr
    JOIN books b ON cr.book_id = b.book_id
    JOIN courses c ON cr.course_id = c.course_id;
    """)

    conn.commit()

if __name__ == "__main__":
    conn = get_connection()
    create_tables(conn)
    print("Database tables and view created successfully at:", DB_PATH)
    conn.close()
