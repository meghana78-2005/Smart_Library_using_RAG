# External Engineering Book Metadata: Audit & Ingestion Blueprint

**AI-Powered Smart Library Management System with RAG-Based Conversational Assistant**  
*Audited & Planned: 2026-10-22 | Phase: Planning & Audit (Non-destructive)*

---

## 1. Verified Facts: Existing Database Schema & Topology

Direct audit of `data/library.db` confirmed the normalized 3NF schema, constraint topology, and table relationships:

```
┌──────────────────────────────────────────────┐
│                    COURSES                   │
│ (166 records, academic hierarchy)            │
│ PK: course_id                                │
│ Unique: (course_title, regulation, semester, │
│          branch_codes, branch_aliases)       │
└──────────────────────┬───────────────────────┘
                       │ 1
                       │
                       │ N (RESTRICT)
┌──────────────────────▼───────────────────────┐         ┌─────────────────────────────────────┐
│          CURRICULUM_RECOMMENDATIONS          │         │                BOOKS                │
│ (884 records, 100% lossless row provenance)  │   N   1 │ (725 records, distinct catalog)     │
│ PK: recommendation_id                        ├─────────► PK: book_id                           │
│ Unique: source_row_id (1..884)               │(RESTRICT)│ Unique: system_book_id (LIB-BK-XXXX)│
│ FK: course_id -> courses.course_id           │         │ Attributes: title, author, isbn...  │
│ FK: book_id -> books.book_id                 │         └──────────────────┬──────────────────┘
└──────────────────────────────────────────────┘                            │ 1
                                                                            │ N (RESTRICT)
                                                         ┌──────────────────▼──────────────────┐
                                                         │         SIMULATED_LOCATIONS         │
                                                         │ (731 records, composite unique)     │
                                                         │ PK: location_id                     │
                                                         │ Unique: (book_id, rack_no, shelf_no)│
                                                         └─────────────────────────────────────┘
```

### Verified Table Constraints & Foreign Keys
1. **`books` Table (725 Records):**
   - `book_id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
   - `system_book_id`: `TEXT UNIQUE NOT NULL` (`LIB-BK-0001` through `LIB-BK-0725`)
   - `title`: `TEXT NOT NULL`
   - Nullable fields: `author`, `publisher`, `catalog_edition`, `catalog_year`, `isbn`, `description`, `catalog_verification_status`, `verification_url`
   - Foreign Key References: Referenced by `curriculum_recommendations.book_id` (`ON DELETE RESTRICT`) and `simulated_locations.book_id` (`ON DELETE RESTRICT`).

2. **`curriculum_recommendations` Table (884 Records):**
   - `recommendation_id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
   - `source_row_id`: `INTEGER NOT NULL UNIQUE` (Direct 1-to-1 index matching rows 1 to 884 of the original JNTUK CSV).
   - Foreign Keys: `course_id REFERENCES courses(course_id) ON DELETE RESTRICT`, `book_id REFERENCES books(book_id) ON DELETE RESTRICT`.
   - Exact Row Metadata: Preserves `syllabus_book_title`, `syllabus_author`, `syllabus_publisher`, `syllabus_edition`, `syllabus_year`, `syllabus_isbn`, `source_page`, `source_url`, `source_status`, `bibliographic_citation`, `source_notes`, `simulated_rack`, `simulated_shelf`.

3. **`courses` Table (166 Records):**
   - `course_id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
   - Unique Composite Index: `(course_title, regulation, semester, branch_codes, IFNULL(branch_aliases, ''))`.

4. **`simulated_locations` Table (731 Records):**
   - Composite Unique: `UNIQUE (book_id, rack_no, shelf_no)`.
   - Preserves all 731 distinct book-rack-shelf assignments across 725 books. 6 books have 2 distinct simulated locations because they are prescribed across multiple departments/curriculum contexts (Book IDs 64, 67, 157, 336, 347, 568).

5. **`curriculum_book_view` Compatibility View:**
   - Joins `curriculum_recommendations`, `books`, and `courses`. Exposes both catalog-level deduplicated attributes and syllabus-row-level attributes with backward-compatible column aliases (`authors`, `publisher`, `edition`, `publication_year`, `library_location_rack`, etc.).

---

## 2. Verified Facts: Existing Metadata Completeness Audit

Analysis of the 725 catalog books and 884 curriculum rows reveals exact field presence and gaps:

| Field Name | `books` Table NULL Count | `books` Completeness | `curriculum_recommendations` NULL Count | Status / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **`title`** | 0 / 725 (0.0%) | **100.0%** | 0 / 884 (0.0%) | Fully populated |
| **`author`** | 113 / 725 (15.6%) | **84.4%** | 113 / 884 (12.8%) | 113 books lack author in syllabus |
| **`publisher`** | 213 / 725 (29.4%) | **70.6%** | 258 / 884 (29.2%) | 213 books lack publisher |
| **`catalog_edition`** | 406 / 725 (56.0%) | **44.0%** | 494 / 884 (55.9%) | Over half lack edition |
| **`catalog_year`** | 473 / 725 (65.2%) | **34.8%** | 578 / 884 (65.4%) | Nearly two-thirds lack year |
| **`isbn`** | 717 / 725 (98.9%) | **1.1%** | 875 / 884 (99.0%) | Only 8 books in catalog have ISBN |
| **`description`** | 725 / 725 (100.0%) | **0.0%** | N/A (Not in CSV) | **Completely empty across entire database** |
| **`source_url`** | N/A | N/A | 0 / 884 (0.0%) | 100% preserved PDF syllabus links |
| **`simulated_locations`** | N/A | N/A | 0 / 884 (0.0%) | 100% preserved (731 distinct pairs) |

### Key Takeaway for External Ingestion
The highest-value metadata additions from public bibliographic sources (e.g. Open Library, Crossref, Google Books) will be:
1. **Book Descriptions / Summaries:** Currently 0% present; adding verified book synopses will substantially boost semantic search retrieval accuracy.
2. **Standard ISBNs (ISBN-10 / ISBN-13):** Currently 98.9% missing; adding verified ISBNs will enable deterministic identification.
3. **Missing Publication Years & Publishers:** Fills known gaps for 473 and 213 books respectively.

---

## 3. Verified Facts: Current Vector Indexing Architecture

Audit of `src/embeddings.py` and `data/chroma_db/`:
- **Model:** `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional dense vectors, normalized).
- **Vector Database:** ChromaDB `v0.6.3+` persistent store in `data/chroma_db/`.
- **Collection Name:** `jntuk_books` with `hnsw:space: "cosine"`.
- **Total Vectors:** Exactly 725 vectors corresponding 1-to-1 with `books.book_id` (`book_1` to `book_725`).
- **Embedding Input Composition (`build_searchable_text`):**
  ```
  Book Title: {title}. Author: {author}. Publisher: {publisher}. Edition: {edition}.
  Year: {year}. ISBN: {isbn}. Curriculum Role: {roles_str}.
  Prescribed Courses: {course_titles}. Syllabus Recommendations: {courses_summary}.
  Academic Context: JNTUK R23 Engineering Regulations.
  ```
- **Metadata attached to each ChromaDB vector:**
  `book_id`, `system_book_id`, `title`, `author`, `publisher`, `isbn`, `source_row_ids`, `courses_count`, `course_titles`, `primary_branches`, `primary_semesters`, `book_roles`, `is_syllabus_recommendation: True`, `is_simulated_location: True`.

---

## 4. Proposed Architecture: Safe External Metadata Addition

We propose a **two-tier architecture** that allows both enriching existing catalog books and importing new engineering titles without modifying or corrupting existing records:

### Tier 1: Dedicated Provenance Table (`book_provenance`)
Rather than overwriting or conflating external metadata with syllabus data, create a dedicated provenance table to track all external imports:

```sql
CREATE TABLE IF NOT EXISTS book_provenance (
    provenance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
    source_name TEXT NOT NULL,          -- e.g. 'OpenLibrary', 'Crossref', 'GoogleBooks', 'ManualCurated'
    external_id TEXT,                   -- e.g. OpenLibrary Work ID 'OL12345W', Google Books ID 'abc123XYZ', DOI
    source_url TEXT,                    -- API or landing page URL
    retrieved_at TEXT NOT NULL,         -- ISO 8601 UTC timestamp
    verification_status TEXT NOT NULL,  -- 'unverified', 'api_retrieved', 'curator_verified'
    match_method TEXT NOT NULL,         -- 'exact_isbn', 'normalized_title_author', 'manual_pairing'
    match_confidence REAL NOT NULL,     -- 0.0 to 1.0 confidence score
    raw_payload TEXT,                   -- Full JSON response stored for auditability
    UNIQUE (book_id, source_name, external_id)
);
CREATE INDEX IF NOT EXISTS idx_prov_book ON book_provenance(book_id);
CREATE INDEX IF NOT EXISTS idx_prov_source ON book_provenance(source_name);
```

### Tier 2: Two Operational Ingestion Modes
1. **Mode A — Existing Book Enrichment:**
   - Enriches `description`, `isbn`, `publisher`, or `catalog_year` in `books` **ONLY when the field is currently NULL**.
   - If an existing field is already populated (e.g., existing author or publisher), it is **NEVER silently overwritten**.
   - If an external record conflicts with an existing field, the conflicting external detail is logged in `book_provenance.raw_payload` and flagged as `conflicted_unmerged`.
2. **Mode B — Standalone Engineering Book Ingestion:**
   - For new books not present in the JNTUK syllabus:
     - Assigned a new sequential `system_book_id` (e.g. `LIB-BK-0726`, `LIB-BK-0727`, ...).
     - Inserted into `books`.
     - Zero records inserted into `curriculum_recommendations` (preserves the exact 884 JNTUK row count).
     - `simulated_locations` left empty (or assigned explicit non-synthetic status).
     - Tagged with `is_syllabus_recommendation = False`.

---

## 5. Duplicate Detection & Matching Rules

To avoid false merges, candidate records from external sources must pass a multi-level deterministic matcher:

```
                          ┌───────────────────────────┐
                          │ External Candidate Record │
                          └─────────────┬─────────────┘
                                        │
                                        ▼
                            Has clean ISBN-10/13?
                                   /     \
                            Yes   /       \   No
                                 /         \
                                ▼           ▼
                   Match against books.isbn   Normalize Title & Author
                         /      \                       /      \
                   Match?        No Match          Match?        No Match
                   /    \            \             /    \            \
                 Yes     No           \          Yes     No           \
                 /        \            \         /        \            \
                ▼          ▼            ▼       ▼          ▼            ▼
           [ENRICH]  [DISCORDANT]   [CHECK  [CHECK      [NEW BOOK]  [NEW BOOK]
          Safe merge  Flag conflict  TITLE]  EDITION]    Distinct    Distinct
                                            /       \
                                        Conflict?  No Conflict
                                          /           \
                                         ▼             ▼
                                   [NEW BOOK]      [ENRICH]
                                  Keep separate   Safe merge
```

### Explicit Duplicate Rules
1. **Rule 1 — ISBN Matching (Highest Precedence):**
   - Clean ISBN by stripping hyphens, spaces, and converting ISBN-10 to ISBN-13 where applicable.
   - If candidate ISBN matches an existing `books.isbn`, match is confirmed.
   - If candidate has an ISBN that *conflicts* with the existing book's ISBN, **DO NOT MERGE** (different edition/printing).
2. **Rule 2 — Normalized Title + Author Matching (Conservative Precedence):**
   - String normalization: lowercase, strip punctuation (commas, quotes, colons), trim whitespace, remove common leading noise ("A", "An", "The").
   - Author normalization: extract primary surname and initial.
   - If title and author match:
     - Compare Edition & Year:
       - If both have editions and they differ (e.g. "3rd Edition" vs "8th Edition"): **DO NOT MERGE**.
       - If both have publication years and $|year_1 - year_2| > 2$: **DO NOT MERGE**.
       - If editions/years are compatible or missing: **Candidate Match**.
3. **Rule 3 — Missing Author Fallback (Zero Hallucination Guard):**
   - If either the candidate or catalog record lacks an author: **NEVER merge automatically based on title alone**.
   - Generic titles (*"Data Structures"*, *"Engineering Mathematics"*, *"Thermodynamics"*) must remain separate unless manually confirmed.

---

## 6. Search & Filtering Decoupling Strategy

How general semantic search and syllabus-specific search remain completely decoupled:

1. **General Natural-Language Search (`branch=None`, `semester=None`):**
   - ChromaDB queries the unified vector store.
   - Returns both JNTUK syllabus books and newly ingested engineering catalog books.
   - Books without curriculum mappings are displayed with a clean badge: `General Engineering Catalog` (not `JNTUK Prescribed`).
2. **Syllabus-Filtered Search (`branch="CSE"`, `semester="2-1"`):**
   - Handled directly in `src/semantic_search.py` line 145:
     ```python
     if not mapping_rows and (branch or semester or book_role):
         continue  # Excluded from syllabus filtered views
     ```
   - Any external book without a `curriculum_recommendations` link has `mapping_rows == []`.
   - When a branch or semester filter is applied, `mapping_rows` is empty, so the book is **automatically excluded**!
   - Result: 100% syllabus purity is preserved for academic course views.

---

## 7. Incremental Vector Indexing Strategy (Zero Full Rebuilds)

Currently, `src/embeddings.py` only supports full rebuilds (`rebuild=True`), which drops the entire collection and re-computes all 725 embeddings from scratch.

### Recommended Incremental Workflow
Use ChromaDB's native `.upsert()` method to index only new or updated books:

```python
def update_embeddings_incremental(db_path=DB_PATH, chroma_dir=CHROMA_DIR):
    """
    Identifies books in SQLite that are not yet in ChromaDB (or have updated text),
    computes embeddings only for the delta, and upserts them.
    Existing 725 embeddings are preserved without re-computation.
    """
    collection = chroma_client.get_collection("jntuk_books")
    
    # 1. Fetch all existing IDs in ChromaDB
    existing_ids = set(collection.get(include=[])["ids"])
    
    # 2. Identify missing book IDs in SQLite
    books = fetch_books_from_sqlite()
    delta_books = [b for b in books if f"book_{b['book_id']}" not in existing_ids]
    
    if not delta_books:
        print("ChromaDB is up to date. Zero embeddings to compute.")
        return
        
    # 3. Encode only delta books
    delta_docs = [build_searchable_text(b, get_recs(b['book_id'])) for b in delta_books]
    delta_metas = [build_metadata(b, get_recs(b['book_id'])) for b in delta_books]
    delta_ids = [f"book_{b['book_id']}" for b in delta_books]
    
    delta_vectors = model.encode(delta_docs, batch_size=64, normalize_embeddings=True).tolist()
    
    # 4. Upsert delta batch
    collection.upsert(
        ids=delta_ids,
        embeddings=delta_vectors,
        metadatas=delta_metas,
        documents=delta_docs
    )
    print(f"Incrementally added {len(delta_ids)} new book vectors to ChromaDB.")
```
**Benefits:**
- Time complexity drops from $O(N)$ full re-index to $O(\Delta)$ delta index.
- Preserves existing vector embeddings without floating-point drift.
- Safe to run as part of CI/CD or nightly batch updates.

---

## 8. Proposed External Field Mapping

When importing from standard bibliographic APIs (e.g. Open Library JSON, Google Books Volume API):

| External Source Field (e.g. Open Library) | Target Database Field | Ingestion Action | Missing Value Policy |
| :--- | :--- | :--- | :--- |
| `title` | `books.title` | Match or insert | Mandatory; reject record if empty |
| `authors[].name` | `books.author` | Match or insert | If empty, preserve as `NULL` |
| `publishers[0]` | `books.publisher` | Enrich if NULL | If empty, preserve as `NULL` |
| `publish_date` / `year` | `books.catalog_year` | Enrich if NULL | If empty, preserve as `NULL` |
| `edition_name` | `books.catalog_edition`| Enrich if NULL | If empty, preserve as `NULL` |
| `isbn_13[0]` or `isbn_10[0]` | `books.isbn` | Clean & enrich | If empty, preserve as `NULL` |
| `description.value` / `overview` | `books.description` | **Enrich** (High Value)| If empty, preserve as `NULL` |
| `key` / `work_id` | `book_provenance.external_id` | Store in provenance | Always recorded |
| `url` | `book_provenance.source_url` | Store in provenance | Always recorded |
| *Synthetic Rack/Shelf* | `simulated_locations` | **DO NOT INSERT** | Zero synthetic locations for external books |
| *Physical Copy Count* | `physical_copies` | **DO NOT INSERT** | Never invent copy availability |

---

## 9. Comprehensive Validation Checklist

Before any future ingestion script is executed, it must pass these verification gates:

- [ ] **Gate 1 — Immutability of Phase 1 Data:**
  - `SELECT COUNT(*) FROM curriculum_recommendations;` must remain exactly **884**.
  - `PRAGMA foreign_key_check;` must return **0 violations**.
  - All original 884 rows must match the original CSV cell-for-cell.
- [ ] **Gate 2 — No Duplicate Title-Author Collision:**
  - Newly inserted books must not duplicate an existing `(norm(title), norm(author), edition)` tuple.
- [ ] **Gate 3 — Provenance Auditability:**
  - Every enriched field or newly inserted book must have a matching record in `book_provenance` with source URL and timestamp.
- [ ] **Gate 4 — Non-Fabrication Compliance:**
  - Confirm zero placeholder strings (e.g. `"N/A"`, `"Unknown"`, `"Placeholder"`).
  - Confirm newly added books have `simulated_locations` count = 0 (no fake locations generated).
- [ ] **Gate 5 — Incremental Vector Parity:**
  - `collection.count()` in ChromaDB must equal `SELECT COUNT(*) FROM books;`.
  - All existing 725 IDs (`book_1` to `book_725`) must remain present in ChromaDB.
- [ ] **Gate 6 — Test Suite Regression:**
  - `python src/test_api.py` must pass 6/6 test suites.
  - `python src/test_rag.py` must pass 8/8 test suites.
  - `npm --prefix frontend test` must pass 11/11 tests.

---

*This blueprint establishes the audited baseline. No schema modifications, downloads, or embedding changes were made during this planning phase.*
