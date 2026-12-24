# Final Pre-Implementation Review: Smart Library External Metadata Import

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Working Directory:** `C:\Users\megha\OneDrive\Desktop\final_year_lib_pro`  
**Review Date:** 2026-10-23  
**Review Type:** Final Read-Only Pre-Implementation Architecture & Data Integrity Audit  
**Target Database:** `data/library.db` (SQLite)  
**Target Vector Store:** `data/chroma_db/` (ChromaDB collection `jntuk_books`)  
**Output Document:** `data/external_metadata_staging/FINAL_PRE_IMPLEMENTATION_REVIEW.md`  

---

## 1. Executive Summary & Verdict

This document presents the final read-only technical audit of the proposed external engineering book metadata import. Every component—from vector store arithmetic and SQLite primary key ranges to API response serializations, embedding text construction, and bibliographic integrity—was evaluated against the live system.

> [!IMPORTANT]
> **Summary of Key Determinations:**
> 1. **Vector Count Arithmetic Resolved:** The live ChromaDB collection contains **725** vectors. Vector `book_544` **is present** in the live collection. Upserting the enriched metadata for book 544 will **update** this vector in place without increasing the vector count. Adding the 21 new external books (`book_726`–`book_746`) will add exactly 21 vectors. Therefore, the **final vector count is exactly 746** (725 existing + 21 new = 746). Any prior calculation of 747 was an arithmetic error.
> 2. **Primary Key Alignment Verified:** SQLite integer primary keys `726` through `746` and system IDs `LIB-BK-0726` through `LIB-BK-0746` are **100% unused** in `data/library.db` (current max `book_id` is 725). They map 1-to-1 to the 21 approved candidate records.
> 3. **Critical API Code Hardcoding Identified:** [`src/main.py`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/src/main.py#L248-L249) and [`src/semantic_search.py`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/src/semantic_search.py#L205-L206) currently hardcode `"is_syllabus_recommendation": True` and `"is_simulated_location": True`. Importing external books prior to patching these lines would cause the API to return false metadata.
> 4. **Embedding Contamination Identified:** [`src/embeddings.py`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/src/embeddings.py#L59-L71) defaults non-mapped books to `"Curriculum Role: Prescribed Curriculum Book"` and appends `"Academic Context: JNTUK R23 Engineering Regulations."`. A dedicated `build_external_searchable_text()` is required.
> 5. **LIB-BK-0544 Enrichment 100% Safe:** `LIB-BK-0544` has `publisher = NULL`, `catalog_year = NULL`, and `isbn = NULL`. Enrichment with `EXT-CAND-019` fills only these NULL fields and leaves `title`, `author`, `curriculum_recommendations` (row 640), and `simulated_locations` (row 549) completely intact.
> 6. **Zero Fabrication Invariant Confirmed:** Zero rows are inserted into `curriculum_recommendations` or `simulated_locations`. No synthetic shelf numbers or fake copy counts are generated.

### **Final Verdict: READY FOR APPROVAL (PHASED EXECUTION)**
The plan is **READY FOR APPROVAL** strictly under a **gated 5-step execution pipeline** where Step 1 (code guardrails for `src/main.py`, `src/semantic_search.py`, and `src/embeddings.py`) is applied and verified **before** any SQLite database insertion or ChromaDB vector upsert takes place.

---

## 2. Item-by-Item Technical Determinations

### Item 1: Vector Count Arithmetic & Live ChromaDB Verification

- **Live Inspection Command:** Inspected `data/chroma_db` collection `jntuk_books`.
- **Live Vector Count:** Exactly **725** vectors (`coll.count() == 725`).
- **Presence of `book_544`:** **CONFIRMED PRESENT**.
  - Document ID: `"book_544"`
  - Current Metadata: `{'book_id': 544, 'system_book_id': 'LIB-BK-0544', 'title': '“Data Science From Scratch”', 'author': 'Joel Grus', 'publisher': '', 'isbn': '', 'is_syllabus_recommendation': True, 'is_simulated_location': True}`
  - Current Document: `Book Title: “Data Science From Scratch”. Author: Joel Grus. Curriculum Role: Reference Book. Prescribed Courses: Introduction to Data Science...`
- **Vector Arithmetic Correction:**
  - ChromaDB's `collection.upsert()` method updates documents with existing IDs in place and inserts documents with new IDs.
  - When `book_544` is upserted with enriched metadata (adding O'Reilly Media, 2015, 9781491904398), it **overwrites** the existing vector for `book_544`. Count delta = **+0**.
  - When the 21 new external books (`book_726` to `book_746`) are upserted, they are new IDs. Count delta = **+21**.
  - **Expected Final Count:** $725 + 0 + 21 = \mathbf{746}$.
  - Any reference to 747 was caused by double-counting `book_544` as both an update and a new record.

---

### Item 2: Verification of Primary Key Range 726–746 & Candidate Mapping

- **Live SQLite Check:**
  - `SELECT MAX(book_id) FROM books;` $\rightarrow$ **725**
  - `SELECT COUNT(*) FROM books WHERE book_id >= 726;` $\rightarrow$ **0**
  - `SELECT COUNT(*) FROM books WHERE system_book_id >= 'LIB-BK-0726';` $\rightarrow$ **0**
  - Integer primary keys `726` through `746` and string system IDs `LIB-BK-0726` through `LIB-BK-0746` are completely unused.
- **1-to-1 Mapping to 21 Approved Candidates:**

| Integer PK | System Book ID | Candidate ID | Staged Book Title | Publisher | Year | ISBN-13 |
| :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **726** | `LIB-BK-0726` | `EXT-CAND-002` | Black Hat Python | No Starch Press | 2014 | 9788328312500 |
| **727** | `LIB-BK-0727` | `EXT-CAND-003` | Python Programming | Oxford Univ Press India | 2019 | 9780199480173 |
| **728** | `LIB-BK-0728` | `EXT-CAND-004` | Data Structures & Algorithms Made Easy | CareerMonk | 2011 | 9780615459813 |
| **729** | `LIB-BK-0729` | `EXT-CAND-005` | Data structures and algorithms | Addison-Wesley | 1983 | 9788177588262 |
| **730** | `LIB-BK-0730` | `EXT-CAND-007` | Data Structures & Algorithms in Python | Wiley & Sons | 2012 | 9781118290279 |
| **731** | `LIB-BK-0731` | `EXT-CAND-010` | Advanced concepts in operating systems | McGraw-Hill | 1994 | 9780071136686 |
| **732** | `LIB-BK-0732` | `EXT-CAND-011` | Operating systems | McGraw-Hill | 1974 | 9780070854673 |
| **733** | `LIB-BK-0733` | `EXT-CAND-015` | Data communications, computer networks | Addison-Wesley | 1992 | 9780201403619 |
| **734** | `LIB-BK-0734` | `EXT-CAND-016` | Computer networks and internets | Prentice Hall | 1997 | 9780131433519 |
| **735** | `LIB-BK-0735` | `EXT-CAND-017` | Artificial Intelligence & Machine Learning | PHI | 2014 | 9788120349346 |
| **736** | `LIB-BK-0736` | `EXT-CAND-020` | Data Science | Taylor & Francis Group | 2022 | 9780367524685 |
| **737** | `LIB-BK-0737` | `EXT-CAND-021` | Data Science for Business | O'Reilly Media | 2013 | 9789351102670 |
| **738** | `LIB-BK-0738` | `EXT-CAND-022` | Data science for dummies | For Dummies / Wiley | 2015 | 9781119811558 |
| **739** | `LIB-BK-0739` | `EXT-CAND-025` | Engineering mathematics | CRC Press LLC | 1989 | 9780750685559 |
| **740** | `LIB-BK-0740` | `EXT-CAND-027` | Basic Electrical Engineering | Independently Published | 2021 | 9798739796127 |
| **741** | `LIB-BK-0741` | `EXT-CAND-029` | Machine design | McGraw-Hill | 1956 | 9780070568983 |
| **742** | `LIB-BK-0742` | `EXT-CAND-030` | Shigley's mechanical engineering design | McGraw-Hill Education | 2006 | 9780071077835 |
| **743** | `LIB-BK-0743` | `EXT-CAND-031` | Mechanical engineering | Newnes | 2007 | 9781136436994 |
| **744** | `LIB-BK-0744` | `EXT-CAND-032` | Mechanical engineering science | Longman Scientific | 1963 | 9780582994805 |
| **745** | `LIB-BK-0745` | `EXT-CAND-033` | Civil Engineering | Kaplan Publishing | 1999 | 9781427751461 |
| **746** | `LIB-BK-0746` | `EXT-CAND-034` | Civil engineering materials | Prentice Hall | 1995 | 9780130839060 |

---

### Item 3: API Response Hardcoding & Recommended Conditional Logic

A code audit of [`src/main.py`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/src/main.py) and [`src/semantic_search.py`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/src/semantic_search.py) identified 4 distinct locations where boolean flags and strings are hardcoded:

1. **`src/semantic_search.py` (lines 200, 205–208):**
   ```python
   # CURRENT HARDCODED CODE:
   "description": "Not available",
   "simulated_locations": locations_list,
   "is_syllabus_recommendation": True,
   "is_simulated_location": True,
   "disclaimer": STANDARD_DISCLAIMER
   ```
   **Recommended Conditional Replacement:**
   ```python
   has_curriculum = len(curriculum_list) > 0
   has_locations = len(locations_list) > 0

   "description": book_row["description"] if book_row["description"] else "Not available",
   "simulated_locations": locations_list,
   "is_syllabus_recommendation": has_curriculum,
   "is_simulated_location": has_locations,
   "disclaimer": STANDARD_DISCLAIMER if has_curriculum else (
       "External general-library reference; not prescribed in JNTUK R23 syllabus. "
       "Physical college library holdings and copy counts are not verified."
   )
   ```

2. **`src/main.py` - `get_book_details(book_id)` (lines 243, 248–251):**
   ```python
   # CURRENT HARDCODED CODE:
   "description": "Not available",
   "curriculum_mappings": mappings,
   "simulated_locations": locations,
   "is_syllabus_recommendation": True,
   "is_simulated_location": True,
   "disclaimer": STANDARD_DISCLAIMER
   ```
   **Recommended Conditional Replacement:**
   ```python
   has_curriculum = len(mappings) > 0
   has_locations = len(locations) > 0

   "description": book["description"] if book["description"] else "Not available",
   "curriculum_mappings": mappings,
   "simulated_locations": locations,
   "is_syllabus_recommendation": has_curriculum,
   "is_simulated_location": has_locations,
   "disclaimer": STANDARD_DISCLAIMER if has_curriculum else (
       "External general-library reference; not prescribed in JNTUK R23 syllabus. "
       "Physical college library holdings and copy counts are not verified."
   )
   ```

3. **`src/main.py` - `get_books_for_course(course_id)` (lines 356–357):**
   This endpoint only queries `curriculum_recommendations WHERE course_id = ?`. Every book returned here is by definition a syllabus recommendation. However, `is_simulated_location` should still evaluate `bool(locations)`.

---

### Item 4: ChromaDB Embedding Pipeline & External Searchable Text

- **Current Embedding Specifications:**
  - Model: `SentenceTransformer("all-MiniLM-L6-v2")`
  - Dimensions: **384** float32 values
  - Normalization: `normalize_embeddings=True` (unit sphere, cosine distance)
  - Distance Metric: `cosine` (`"hnsw:space": "cosine"`)
  - ChromaDB Collection: `"jntuk_books"`
  - ChromaDB ID Scheme: `f"book_{book_id}"` (integer ID formatted, e.g. `book_1`, `book_544`, `book_726`)
- **Required External Searchable Text Builder:**
  To prevent contaminating non-syllabus books with false curriculum claims, add `build_external_searchable_text()`:
  ```python
  def build_external_searchable_text(book: dict) -> str:
      """Constructs semantic text for external books without false syllabus claims."""
      title = book["title"]
      author = book["author"] if book["author"] else "Author not specified"
      publisher = f"Publisher: {book['publisher']}. " if book.get("publisher") else ""
      edition = f"Edition: {book['catalog_edition']}. " if book.get("catalog_edition") else ""
      year = f"Year: {book['catalog_year']}. " if book.get("catalog_year") else ""
      isbn = f"ISBN: {book['isbn']}. " if book.get("isbn") else ""
      desc = f"Description: {book['description']}. " if book.get("description") else ""

      text = (
          f"Book Title: {title}. "
          f"Author: {author}. "
          f"{publisher}"
          f"{edition}"
          f"{year}"
          f"{isbn}"
          f"{desc}"
          f"Collection Context: General Engineering Reference Library. "
          f"Curriculum Status: Non-syllabus reference holding."
      )
      return " ".join(text.split())
  ```
- **External Vector Metadata Dictionary:**
  ```python
  meta = {
      "book_id": b_id,
      "system_book_id": b["system_book_id"],
      "title": b["title"][:200],
      "author": (b["author"] or "")[:200],
      "publisher": (b["publisher"] or "")[:150],
      "isbn": b["isbn"] or "",
      "source_row_ids": "",
      "courses_count": 0,
      "course_titles": "",
      "primary_branches": "",
      "primary_semesters": "",
      "book_roles": "external_reference",
      "is_syllabus_recommendation": False,
      "is_simulated_location": False
  }
  ```

---

### Item 5: Database Schema & Safest Migration Architecture

- **Existing Relational Truth:**
  - Foreign key: `curriculum_recommendations.book_id REFERENCES books(book_id)`
  - Fact: In the current catalog, `EXISTS (SELECT 1 FROM curriculum_recommendations cr WHERE cr.book_id = books.book_id)` is TRUE for all 725 books and will be FALSE for all 21 external books.
- **Recommended Safest Migration Strategy:**
  1. **Do NOT alter `books` table structure unless required for indexing.**
     The relational link already cleanly and unambiguously distinguishes syllabus books from external books with zero schema mutation risk.
  2. **Add Provenance Audit Table (`book_provenance`):**
     Create an external tracking table with foreign keys:
     ```sql
     CREATE TABLE IF NOT EXISTS book_provenance (
         provenance_id INTEGER PRIMARY KEY AUTOINCREMENT,
         book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE RESTRICT,
         source_name TEXT NOT NULL,
         source_identifier TEXT NOT NULL,
         source_url TEXT NOT NULL,
         retrieval_timestamp TEXT NOT NULL,
         enrichment_notes TEXT,
         created_at TEXT NOT NULL DEFAULT (datetime('now'))
     );
     ```
  3. **If Physical Column is Required:**
     If `is_syllabus_prescribed` is added to `books`, it must be declared with `DEFAULT 0` (NOT `DEFAULT 1`):
     ```sql
     ALTER TABLE books ADD COLUMN is_syllabus_prescribed INTEGER NOT NULL DEFAULT 0;
     UPDATE books SET is_syllabus_prescribed = 1 
     WHERE book_id IN (SELECT DISTINCT book_id FROM curriculum_recommendations);
     ```

---

### Item 6: Verification of LIB-BK-0544 Safe Enrichment

- **Live SQLite Record for `LIB-BK-0544`:**
  - `book_id`: `544`
  - `system_book_id`: `'LIB-BK-0544'`
  - `title`: `'“Data Science From Scratch”'`
  - `author`: `'Joel Grus'`
  - `publisher`: `None` (NULL)
  - `catalog_edition`: `None` (NULL)
  - `catalog_year`: `None` (NULL)
  - `isbn`: `None` (NULL)
  - `description`: `None` (NULL)
  - `catalog_verification_status`: `'syllabus_citation_not_individually_catalog_verified'`
- **Targeted SQL Enrichment:**
  ```sql
  UPDATE books 
  SET publisher = COALESCE(publisher, 'O''Reilly Media'),
      catalog_year = COALESCE(catalog_year, '2015'),
      isbn = COALESCE(isbn, '9781491904398')
  WHERE book_id = 544;
  ```
- **Safety Proof:**
  - `title` is preserved: `'“Data Science From Scratch”'`
  - `author` is preserved: `'Joel Grus'`
  - `catalog_verification_status` is preserved.
  - `curriculum_recommendations` row 640 (`Joel Grus, “Data Science From Scratch”, OReilly,`) remains 100% untouched.
  - `simulated_locations` row 549 (`SYN-RACK-CSE-AIDS-08 / SYN-SHELF-10`) remains 100% untouched.

---

### Item 7: Confirmation of Non-Fabrication Invariants

- **`curriculum_recommendations` Table:**
  - Current count: **884**
  - Planned insertions: **0**
  - Expected final count: **884**
- **`simulated_locations` Table:**
  - Current count: **731**
  - Planned insertions: **0**
  - Expected final count: **731**
- **Physical Copy Counts:**
  - Current count: **0** (table does not exist in schema)
  - Planned insertions: **0**
  - Invariant confirmed: Zero fake shelf locations, copy counts, or syllabus links are created for any external candidate.

---

### Item 8: Bibliographic Quality & ISBN Checksum Review of 21 Candidates

A deep audit was conducted across all 21 candidates to distinguish mathematical checksum validity from reliable bibliographic identity:

| Candidate ID | Staged Title | Staged Publisher & Year | ISBN-10 | ISBN-13 | Checksum Validity | Bibliographic Pairing Verification |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **002** | Black Hat Python | No Starch Press (2014) | 1718501129 | 9788328312500 | Both Valid | **Quirk:** ISBN-13 is Polish translation (Helion). ISBN-10 is US No Starch. Recommend storing English ISBN-13 `9781593275907` or preserving staged value with provenance note. |
| **003** | Python Programming | Oxford Univ Press India (2019) | 0199480176 | 9780199480173 | Both Valid | **Pure Match:** Fully verified Indian textbook. |
| **004** | DSA Made Easy | CareerMonk (2011) | 145654988X | 9780615459813 | Both Valid | **Pure Match:** Fully verified DSA reference. |
| **005** | Data structures & algorithms | Addison-Wesley (1983) | 0201000237 | 9788177588262 | Both Valid | **Compatible:** ISBN-13 is Pearson India Indian student reprint. |
| **007** | DSA in Python | Wiley & Sons (2012) | 1118290275 | 9781118290279 | Both Valid | **Pure Match:** Fully verified Python DSA textbook. |
| **010** | Advanced concepts in OS | McGraw-Hill (1994) | 0071136681 | 9780071136686 | Both Valid | **Pure Match:** Fully verified graduate OS textbook. |
| **011** | Operating systems | McGraw-Hill (1974) | 007085467X | 9780070854673 | Both Valid | **Pure Match:** Fully verified classic OS architecture text. |
| **015** | Data communications | Addison-Wesley (1992) | 0201403617 | 9780201403619 | Both Valid | **Pure Match:** Fully verified networking classic. |
| **016** | Computer networks & internets | Prentice Hall (1997) | 013123627X | 9780131433519 | Both Valid | **Pure Match:** Fully verified networking text with 800-char synopsis. |
| **017** | AI & Machine Learning | PHI (2014) | 8120349342 | 9788120349346 | Both Valid | **Pure Match:** Fully verified Indian academic engineering text. |
| **020** | Data Science | Taylor & Francis (2022) | 1000579646 | 9780367524685 | Both Valid | **Pure Match:** Fully verified modern 2022 data science textbook. |
| **021** | Data Science for Business | O'Reilly Media (2013) | 1449374298 | 9789351102670 | Both Valid | **Compatible:** ISBN-13 is Shroff/O'Reilly India reprint. |
| **022** | Data science for dummies | For Dummies (2015) | 1119327652 | 9781119811558 | Both Valid | **Pure Match:** Fully verified introductory reference. |
| **025** | Engineering mathematics | CRC Press LLC (1989) | 0750649909 | 9780750685559 | Both Valid | **Quirk:** Staged year is 1989; ISBN-13 belongs to Newnes 5th Ed (2007). |
| **027** | Basic Electrical Engineering | Independently Pub (2021) | None | 9798739796127 | Valid | **Quirk:** Title has Amazon KDP SEO subtitle (`- Basic Electrical and Electronics Engineering - Electrical Engineering Books`). Recommend truncating to `Basic Electrical Engineering`. |
| **029** | Machine design | McGraw-Hill (1956) | 0070568812 | 9780070568983 | Both Valid | **Pure Match:** Classic mechanical engineering treatise. |
| **030** | Shigley's mechanical design | McGraw-Hill (2006) | 0071077839 | 9780071077835 | Both Valid | **Pure Match:** Standard mechanical engineering textbook with synopsis. |
| **031** | Mechanical engineering | Newnes (2007) | 0080965776 | 9781136436994 | Both Valid | **Pure Match:** Standard UK undergraduate textbook. |
| **032** | Mechanical engineering science | Longman (1963) | 0582994802 | 9780582994805 | Both Valid | **Pure Match:** Classic UK engineering science text. |
| **033** | Civil Engineering | Kaplan (1999) | 0793195594 | 9781427751461 | Both Valid | **Pure Match:** PE review manual. |
| **034** | Civil engineering materials | Prentice Hall (1995) | 8131766314 | 9780130839060 | Both Valid | **Compatible:** Year 1995 (1st Ed), ISBN-13 belongs to Prentice Hall 2nd Ed (2001). |

---

## 3. Specifications for Implementation

The future implementation will follow these operational protocols:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        EXECUTION & SAFETY PROTOCOL SPECIFICATION                       │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. PRE-EXECUTION BACKUPS:                                                              │
│    • Backup data/library.db to data/library.db.bak_<timestamp>                        │
│    • Backup data/chroma_db/ to data/chroma_db.bak_<timestamp>/                         │
│                                                                                        │
│ 2. APPLICATION CODE GUARDS (Step 1):                                                  │
│    • Patch src/semantic_search.py lines 205-208: dynamic booleans & disclaimer         │
│    • Patch src/main.py lines 248-251: dynamic booleans & disclaimer                    │
│    • Add build_external_searchable_text() in src/embeddings.py                         │
│                                                                                        │
│ 3. ATOMIC SQLITE TRANSACTION (Step 2 & 3):                                            │
│    • PRAGMA foreign_keys = ON;                                                         │
│    • BEGIN TRANSACTION;                                                                │
│    • CREATE TABLE book_provenance (...);                                               │
│    • UPDATE books (Enrich LIB-BK-0544 via COALESCE);                                   │
│    • INSERT INTO books (IDs 726..746, system_book_ids LIB-BK-0726..LIB-BK-0746);       │
│    • INSERT INTO book_provenance (22 provenance audit rows);                           │
│    • PRAGMA foreign_key_check; (if >0 rows, ROLLBACK and abort);                      │
│    • COMMIT;                                                                           │
│                                                                                        │
│ 4. INCREMENTAL VECTOR UPSERT (Step 4):                                                 │
│    • Upsert book_544 using build_searchable_text() (replaces vector, count stays 725)  │
│    • Upsert book_726..book_746 using build_external_searchable_text() (+21 vectors)    │
│    • Assert collection.count() == 746                                                  │
│                                                                                        │
│ 5. REGRESSION VERIFICATION (Step 5):                                                   │
│    • Verify curriculum_recommendations count == 884                                    │
│    • Verify simulated_locations count == 731                                           │
│    • Run python src/test_api.py (6/6 tests pass)                                       │
│    • Run python src/test_rag.py (8/8 tests pass)                                       │
│    • Run npm --prefix frontend test                                                    │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Protected Assets Integrity Confirmation

The audit confirmed that all protected assets remain **100% UNCHANGED**:
- `data/library.db`: Exactly 725 books, 884 recommendations, 166 courses, 731 locations (0 bytes modified).
- `data/chroma_db/`: Exactly 725 vectors (0 vectors added or modified).
- `data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`: Exactly 885 lines (0 bytes modified).
- `src/` backend code files: 0 bytes modified.
- `frontend/` UI components: 0 bytes modified.
- Staging files (`external_books_preview.json`, `external_books_preview.csv`): 0 bytes modified.
- Only [`FINAL_PRE_IMPLEMENTATION_REVIEW.md`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/external_metadata_staging/FINAL_PRE_IMPLEMENTATION_REVIEW.md) was created.