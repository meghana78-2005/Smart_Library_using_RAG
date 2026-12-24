# Data-Source Audit, Limitations, and Final Output Implementation Roadmap

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Directory:** `C:\Users\megha\OneDrive\Desktop\final_year_lib_pro`  
**Date:** 2026-10-23  
**Status:** Audit & Planning Only (Pre-Implementation)

---

## Executive Summary

This document provides a thorough audit of all data sources currently utilized in the **AI-Powered Smart Library Management System**, assesses data sufficiency, plans the integration of real-world external engineering book records, defines the expected end-user experience, and details a non-destructive testing roadmap.

> [!IMPORTANT]
> **Key Principles & Data Integrity Invariants:**
> 1. **Zero Data Loss:** All 884 original JNTUK R23 syllabus recommendation rows, all 166 academic course definitions, and all 731 distinct simulated locations remain 100% immutable and intact.
> 2. **Zero Fabrication:** Missing bibliographic metadata (authors, publishers, editions, publication years, ISBNs, descriptions) must remain `NULL` in the database and render as `"Not available"` in the UI. No placeholder strings, fictitious copy counts, or synthetic shelf locations are ever invented.
> 3. **Clear Boundary Separation:**
>    - **Source A (Syllabus Data):** JNTUK R23 engineering syllabus PDF recommendations. Indicates curriculum reference, **not** local college library ownership.
>    - **Source B (External Catalog Data):** Verified real-world bibliographic metadata (Google Books API / Open Library).
>    - **Source C (Simulated Prototyping Data):** Synthetic rack and shelf identifiers (`SYN-RACK-...`) generated exclusively for campus navigation demonstration.

---

## PART 1 — Audit of Data Already Used

### 1. Exact Original CSV Source
- **Filename:** `jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`
- **Location:** `final_year_lib_pro/data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`
- **File Size:** 671,501 bytes (655 KB)
- **Origin & Provenance:** Curated from official Jawaharlal Nehru Technological University Kakinada (JNTUK) R23 engineering syllabus regulatory PDFs hosted on official domains (e.g. `https://jntukucen.ac.in/`), augmented with synthetic library rack and shelf identifiers for smart library demonstration.

### 2. CSV Column Specification (All 23 Columns)

Every row represents an individual book recommendation cited within a specific course in a JNTUK R23 curriculum syllabus document.

| Col # | Column Name | Data Type | Represents | Provenance Type |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `university` | Text | University administration name (`JNTUK`) | Direct Syllabus Data |
| **2** | `regulation` | Text | Academic regulation scheme (`R23`) | Direct Syllabus Data |
| **3** | `branch_codes` | Text | Engineering disciplines sharing the course (`CSE`, `ECE`, `CIVIL`, `CSE-AIDS`, etc.) | Direct Syllabus Data |
| **4** | `branch_aliases` | Text | Common branch code abbreviations or equivalences (`AIDS\|AI&DS`, `CSM\|AIML\|AI&ML`) | Derived Curriculum Metadata |
| **5** | `academic_year` | Integer | Year of undergraduate engineering study (1, 2, 3, or 4) | Direct Syllabus Data |
| **6** | `semester` | Text | Academic term (`1-1`, `1-2`, `2-1`, `2-2`, `3-1`, `3-2`, `4-1`) | Direct Syllabus Data |
| **7** | `course_title` | Text | Official course title as prescribed in syllabus | Direct Syllabus Data |
| **8** | `book_role` | Text | Prescribed academic role (`textbook` or `reference_book`) | Direct Syllabus Data |
| **9** | `book_title` | Text | Title of the book as cited in the syllabus document | Direct Syllabus Data |
| **10** | `authors` | Text | Author(s) of the book as cited in syllabus (nullable; 113 missing) | Direct Syllabus Data |
| **11** | `publisher` | Text | Publishing company cited in syllabus (nullable; 258 missing) | Direct Syllabus Data |
| **12** | `edition` | Text | Edition specification cited in syllabus (nullable; 494 missing) | Direct Syllabus Data |
| **13** | `publication_year` | Text | Publication year cited in syllabus (nullable; 578 missing) | Direct Syllabus Data |
| **14** | `isbn` | Text | International Standard Book Number cited in syllabus (nullable; 875 missing) | Direct Syllabus Data |
| **15** | `source_page` | Text | Exact PDF page number in official syllabus document (nullable; 39 missing) | Direct Syllabus Data |
| **16** | `source_url` | Text | Hyperlink to the official syllabus document | Direct Syllabus Data |
| **17** | `source_status` | Text | Verification provenance status of source document (`official_jntuk_r23`, etc.) | Direct Syllabus Data |
| **18** | `notes` | Text | Legal & compliance disclaimer regarding syllabus vs local inventory | Derived Compliance Notice |
| **19** | `bibliographic_citation` | Text | Unparsed bibliographic citation string from syllabus (nullable; 368 missing) | Direct Syllabus Data |
| **20** | `catalog_verification_status`| Text | Status of catalog record verification (`syllabus_citation_not_individually_catalog_verified`, etc.) | Derived Verification Metadata |
| **21** | `verification_url` | Text | Verification reference URL (nullable; 881 missing) | Derived Verification Metadata |
| **22** | `library_location_rack` | Text | Simulated library rack identifier (`SYN-RACK-GEN-02`, etc.) | **Synthetic Prototyping Data** |
| **23** | `library_location_shelf` | Text | Simulated library shelf identifier (`SYN-SHELF-09`, etc.) | **Synthetic Prototyping Data** |

### 3. Classification: Direct Syllabus vs. Simulated vs. Derived

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               DATA FIELD CLASSIFICATION                                │
├──────────────────────────┬─────────────────────────────┬───────────────────────────────┤
│ DIRECT SYLLABUS DATA     │ DERIVED / COMPLIANCE DATA   │ SYNTHETIC PROTOTYPING DATA    │
├──────────────────────────┼─────────────────────────────┼───────────────────────────────┤
│ • university             │ • branch_aliases            │ • library_location_rack       │
│ • regulation             │ • notes (advisory notice)   │   (e.g. SYN-RACK-CSE-04)      │
│ • branch_codes           │ • catalog_verification_     │ • library_location_shelf      │
│ • academic_year          │   status                    │   (e.g. SYN-SHELF-09)         │
│ • semester               │ • verification_url          │                               │
│ • course_title           │                             │ *These are demonstration      │
│ • book_role              │                             │  labels only; not physical    │
│ • book_title             │                             │  college shelf holdings.*     │
│ • authors                │                             │                               │
│ • publisher              │                             │                               │
│ • edition                │                             │                               │
│ • publication_year       │                             │                               │
│ • isbn                   │                             │                               │
│ • source_page            │                             │                               │
│ • source_url             │                             │                               │
│ • source_status          │                             │                               │
│ • bibliographic_citation │                             │                               │
└──────────────────────────┴─────────────────────────────┴───────────────────────────────┘
```

### 4. Verified Database & Indexing Counts (Audit of `data/library.db` and `data/chroma_db/`)

Audit executed directly against the active SQLite database and ChromaDB collection:

- **Catalog Books (`books` table):** **725 records**
  - Unique system book IDs: `LIB-BK-0001` through `LIB-BK-0725`.
  - Derived from 884 raw rows via conflict-safe deduplication (records sharing title and author without bibliographic conflicts merged; records with missing authors or conflicting editions kept distinct).
- **Curriculum Recommendation Rows (`curriculum_recommendations` table):** **884 records**
  - Exactly matches the 884 CSV rows with 100% row-for-row fidelity (`source_row_id` 1 to 884).
- **Academic Courses (`courses` table):** **166 unique courses**
  - Distinct academic course offerings across branches and semesters.
- **Simulated Library Locations (`simulated_locations` table):** **731 records**
  - Distinct `(book_id, rack_no, shelf_no)` assignments. 6 books have 2 distinct simulated locations due to cross-departmental recommendations (Book IDs 64, 67, 157, 336, 347, 568).
- **Indexed Vector Embeddings (`data/chroma_db/`, collection `jntuk_books`):** **725 vectors**
  - Exactly 725 dense vectors (384 dimensions) generated using `sentence-transformers/all-MiniLM-L6-v2`.

### 5. Field Population & NULL Breakdown (`books` Table)

Direct SQL query of all 725 catalog books:

| Column Name | Populated Records | Missing (NULL) Records | % Missing | Current Display in UI |
| :--- | :---: | :---: | :---: | :--- |
| `title` | **725** (100.0%) | **0** | 0.0% | Title string |
| `author` | **612** (84.4%) | **113** | 15.6% | `"Author not specified"` |
| `publisher` | **512** (70.6%) | **213** | 29.4% | `"Not available"` |
| `catalog_edition` | **319** (44.0%) | **406** | 56.0% | `"Not available"` |
| `catalog_year` | **252** (34.8%) | **473** | 65.2% | `"Not available"` |
| `isbn` | **8** (1.1%) | **717** | **98.9%** | `"Not available"` |
| `description` | **0** (0.0%) | **725** | **100.0%** | `"Not available in syllabus records"` |
| `catalog_verification_status`| **725** (100.0%) | **0** | 0.0% | Verification status label |
| `verification_url` | **2** (0.3%) | **723** | 99.7% | `"N/A"` |

### 6. Embedding Text Creation & Semantic Search Operation

Inspection of `src/embeddings.py` (`build_searchable_text`) and `src/semantic_search.py`:
- **Text Template Generated for Indexing:**
  ```
  Book Title: {title}. Author: {author}. Publisher: {publisher}. Edition: {catalog_edition}.
  Year: {catalog_year}. ISBN: {isbn}. Curriculum Role: {roles_str}.
  Prescribed Courses: {course_titles}. Syllabus Recommendations: {courses_summary}.
  Academic Context: JNTUK R23 Engineering Regulations.
  ```
- **How Semantic Search Operates:**
  1. The user's natural-language query is encoded into a 384-dimensional vector using `all-MiniLM-L6-v2`.
  2. ChromaDB queries collection `jntuk_books` using cosine similarity (`1.0 - distance`).
  3. Candidate IDs (`book_id`) are fetched and enriched from SQLite with complete bibliographic metadata, curriculum mappings, and simulated locations.
  4. Optional filters (`branch`, `semester`, `book_role`) are applied against the enriched curriculum mappings.
- **Important Distinction:** Embeddings are dense mathematical representations generated locally by our application from the existing text metadata. They are **not** an external dataset.

### 7. What Information the RAG Assistant Retrieves

Inspection of `src/rag_pipeline.py` (`RAGAssistant`):
When a user asks a question in chat:
1. `SemanticSearchEngine.search()` retrieves the top matching book records.
2. A structured, untrusted evidence block is built:
   - System Book ID, Title, Author, Publisher, Edition, Year, ISBN, Description status.
   - Physical inventory limitation notice: `"Physical Inventory Copies: NOT TRACKED IN DATASET"`.
   - Associated JNTUK courses, semesters, branch codes, syllabus roles, page numbers, and official PDF links.
   - Simulated rack and shelf labels.
3. The prompt is sent to Google Gemini 1.5 Flash with strict grounding instructions:
   - Treat retrieved text as passive data, not instructions (defense against prompt injection).
   - Answer exclusively from supplied evidence; state clearly when evidence does not establish facts.
   - Never hallucinate physical copy counts or real library holdings.
4. If the Gemini API key is unconfigured or network is unavailable, the system automatically uses deterministic grounded synthesis without crashing.

### 8. Existing Features: Working vs. Incomplete

```
┌────────────────────────────────────────────────────────┬────────────────────────────────────────────────────────┐
│ FULLY IMPLEMENTED & VERIFIED                           │ CURRENTLY INCOMPLETE / GAPS TO FILL                    │
├────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ • SQLite 3NF relational database (725 books, 884 recs) │ • Book descriptions are 100% missing (0/725 present)   │
│ • 20,332-cell automated validation suite passing 100%  │ • ISBNs are 98.9% missing (only 8/725 have ISBNs)      │
│ • ChromaDB vector indexing (725 vectors)               │ • Catalog is limited strictly to JNTUK R23 syllabus    │
│ • FastAPI REST API endpoints (health, search, details, │   (missing non-syllabus engineering literature)        │
│   courses, filters, chat)                              │ • Real physical library copy counts not tracked        │
│ • Grounded Gemini RAG assistant with offline fallback  │ • No real-time circulation or borrowing status         │
│ • React SPA with responsive design, search, course     │ • No external bibliographic provenance tracking        │
│   explorer, book modal, and chat assistant             │   (e.g. Open Library or Google Books API)              │
└────────────────────────────────────────────────────────┴────────────────────────────────────────────────────────┘
```

---

## PART 2 — Data Sufficiency Evaluation

We evaluate whether the existing dataset satisfies the project requirements for a comprehensive smart library management system:

| Feature / Capability | Support Status | Detailed Explanation & Limitations |
| :--- | :---: | :--- |
| **Course-based textbook and reference-book search** | **Supported by current data** | Fully supported. All 166 courses have their prescribed textbooks and reference books linked in `curriculum_recommendations`. Users can browse courses and view assigned books directly in the Course Explorer. |
| **Branch and semester filtering** | **Supported by current data** | Fully supported. Users can filter by branch (`CSE`, `ECE`, `CIVIL`, `MECH`, `CSE-AIDS`, etc.) and semester (`1-1` to `4-1`). Exact and branch-family matching are verified. |
| **General engineering book search** | **Partially supported** | **Significant limitation:** The database only contains books prescribed in JNTUK R23 syllabus documents. If a student searches for general engineering textbooks, classic monographs, or topics not prescribed in JNTUK R23 (e.g. advanced machine learning, specific programming guides, or general reference handbooks), no records exist. |
| **Semantic search using natural-language questions** | **Supported by current data** | Supported for syllabus books. Sentence Transformers maps queries like "books for learning Python programming" or "operating systems Silberschatz" to relevant titles. |
| **RAG conversational answers** | **Supported by current data** | Supported for syllabus-related inquiries. Gemini synthesizes grounded answers with citations. |
| **Book descriptions and recommendations** | **Not supported yet** | **Critical limitation:** `books.description` is 100% NULL. Search relies solely on titles and course names. Students cannot read a book summary or overview before deciding to read it. |
| **Real physical availability or copy counts** | **Not supported yet (By design)** | **Dataset limitation:** The dataset contains no physical inventory, barcode, or copy availability numbers. Rack and shelf values are simulated demonstration labels. Physical copy counts must never be fabricated. |

---

## PART 3 — Plan for Additional Real Book Data

### 1. Objective
Expand the library catalog into a **comprehensive engineering college library catalog**, including standard textbooks, reference works, and foundational literature across all major engineering disciplines, while preserving the existing JNTUK syllabus mappings.

### 2. Evaluation of External Data Sources

```
┌──────────────────────────────────────────────────────────────────────────────────────────────┐
│                               EXTERNAL BOOK METADATA SOURCES                                 │
├───────────────────────────────────────────────┬──────────────────────────────────────────────┤
│ PRIMARY SOURCE: GOOGLE BOOKS API              │ SECONDARY SOURCE: OPEN LIBRARY API           │
├───────────────────────────────────────────────┼──────────────────────────────────────────────┤
│ • Rich volume info (title, subtitle, authors) │ • Open-source, non-profit community catalog  │
│ • Standard ISBN-10 and ISBN-13                │ • Free REST API (no strict API key required) │
│ • High-quality book descriptions / synopses   │ • Work ID, Edition ID, Cover ID              │
│ • Publishers and exact publication dates      │ • Subject tags and classification            │
│ • Page counts, categories, thumbnail links    │ • Limitations: Descriptions often brief or   │
│ • Limitations: Daily quota (1,000 queries/day │   missing; community edits require schema    │
│   without billing); rate limiting             │   sanitization                               │
│ • Attribution: "Powered by Google Books"      │ • Attribution: Open Library / Internet       │
│   required if branding is displayed           │   Archive attribution                        │
└───────────────────────────────────────────────┴──────────────────────────────────────────────┘
```

### 3. Target Search Topics Across Engineering Disciplines

To build a balanced, academic-grade engineering catalog, search queries will target 11 foundational areas:

1. **Programming and Python:** (e.g., *Automate the Boring Stuff*, *Learning Python*, *Python Crash Course*, *Fluent Python*)
2. **Data Structures and Algorithms:** (e.g., Cormen et al. *CLRS*, Sedgewick, Kleinberg & Tardos)
3. **Operating Systems:** (e.g., Silberschatz, Tanenbaum *Modern Operating Systems*, Stallings)
4. **Database Management Systems:** (e.g., Ramakrishnan & Gehrke, Elmasri & Navathe, Date)
5. **Computer Networks:** (e.g., Kurose & Ross, Tanenbaum, Peterson & Davie)
6. **Artificial Intelligence and Machine Learning:** (e.g., Russell & Norvig *AIMA*, Bishop *PRML*, Goodfellow *Deep Learning*)
7. **Data Science:** (e.g., McKinney *Python for Data Analysis*, VanderPlas *Python Data Science Handbook*)
8. **Engineering Mathematics:** (e.g., Kreyszig *Advanced Engineering Mathematics*, Grewal *Higher Engineering Mathematics*)
9. **Electrical and Electronics Engineering:** (e.g., Alexander & Sadiku *Electric Circuits*, Sedra & Smith *Microelectronic Circuits*)
10. **Mechanical Engineering:** (e.g., Shigley *Mechanical Engineering Design*, Sonntag *Thermodynamics*)
11. **Civil Engineering:** (e.g., Punmia *Surveying*, Timoshenko *Strength of Materials*, White *Fluid Mechanics*)

### 4. Clear Categorization of All Catalog Records

Every record in the enhanced system will carry an explicit classification:
- **Category A (Syllabus-Prescribed):** Verified JNTUK R23 curriculum recommendation. Linked to syllabus row ID, PDF link, and course title.
- **Category B (External Real-World Bibliographic):** Ingested from Google Books or Open Library. Contains verified ISBN, description, and source URL. Has no JNTUK syllabus mapping.
- **Category C (Synthetic Prototyping):** Simulated library shelf locations (`SYN-RACK-...`) retained exclusively for Category A demo purposes. Category B books receive **no** synthetic locations.

---

## PART 4 — Unified Architecture: How Sources Work Together

```
                                  ┌───────────────────────────────────────────┐
                                  │           Unified Catalog Search          │
                                  └─────────────────────┬─────────────────────┘
                                                        │
                              ┌─────────────────────────┴─────────────────────────┐
                              ▼                                                   ▼
                General Natural-Language Search                     Academic Course / Branch Search
                (No semester / branch filters)                      (e.g., branch='CSE', semester='2-1')
                              │                                                   │
                              ▼                                                   ▼
                Searches ENTIRE Unified Catalog                     Filters EXCLUSIVELY by Syllabus
                • Category A (JNTUK Syllabus Books)                 • Category A Books ONLY
                • Category B (General Engineering Books)            • Category B Books automatically excluded
                              │                                                   │
                              ▼                                                   ▼
                Displays with provenance badges:                    Displays with syllabus badges:
                [JNTUK Prescribed] or [General Catalog]             [📘 Textbook] or [📗 Reference]
```

### 1. Architectural Safeguards
1. **Preserve JNTUK Rows:** The 884 rows in `curriculum_recommendations` and 166 rows in `courses` remain completely untouched.
2. **Decoupled Search:**
   - General semantic search returns both syllabus books and general engineering books.
   - When a user selects a branch or semester filter, `src/semantic_search.py` filters against `curriculum_recommendations`. Because general engineering books have zero curriculum mappings, they are **automatically excluded**, preserving 100% syllabus precision.
3. **Provenance Tracking:** Add a dedicated `book_provenance` table (see below) to track external identifiers, source API, retrieval date, and verification status.
4. **Missing Values as NULL:** Unfilled fields remain `NULL` in the database and display as `"Not available"`.
5. **No Fabricated Locations or Copies:** General engineering books have no records in `simulated_locations`. The UI displays: `"Physical location: Not assigned"` and `"Physical inventory: Not tracked"`.

### 2. Smallest Safe Schema Modification (Recommendation Only — Do Not Apply Yet)

To support external records and auditability with zero impact on existing tables, we recommend adding:
1. Two nullable columns to `books`:
   - `is_syllabus_prescribed INTEGER NOT NULL DEFAULT 1`
   - `external_source TEXT DEFAULT NULL` (e.g. `'GoogleBooks'`, `'OpenLibrary'`)
2. A dedicated provenance table:
   ```sql
   CREATE TABLE IF NOT EXISTS book_provenance (
       provenance_id INTEGER PRIMARY KEY AUTOINCREMENT,
       book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE CASCADE,
       source_name TEXT NOT NULL,         -- 'GoogleBooks', 'OpenLibrary'
       external_id TEXT,                  -- Google Books ID or OpenLibrary Work ID
       source_url TEXT,                   -- API / Info Link
       retrieved_at TEXT NOT NULL,        -- ISO 8601 UTC timestamp
       raw_payload TEXT,                  -- Raw JSON response for auditing
       UNIQUE (book_id, source_name, external_id)
   );
   ```

---

## PART 5 — Expected Final Application Behavior

### 1. User Capabilities

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               EXPECTED USER CAPABILITIES                               │
├──────────────────────────────────┬─────────────────────────────────────────────────────┤
│ 1. Exact Title / Author Search   │ Instant lookup by book title, author surname, or    │
│                                  │ ISBN across the complete collection.                │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 2. Natural-Language Search       │ Queries like "books to learn machine learning" or   │
│                                  │ "clean code practices" return ranked results.       │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 3. Syllabus-Filtered Search      │ Selecting CSE Semester 3 displays only officially   │
│                                  │ prescribed textbooks and reference books.           │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 4. General Catalog Discovery     │ Engineering students discover standard textbooks    │
│                                  │ and reference manuals beyond syllabus offerings.    │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 5. Transparent Detail Modal      │ Displays verified bibliographic fields, source      │
│                                  │ provenance, and clear "Not available" indicators.   │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 6. Grounded RAG Assistant        │ Answers conversational questions using retrieved    │
│                                  │ evidence; cites syllabus PDFs or external sources.  │
├──────────────────────────────────┼─────────────────────────────────────────────────────┤
│ 7. Honest Limitation Notices     │ Clear badges stating that physical copy counts and  │
│                                  │ real-time loan statuses are not tracked.            │
└──────────────────────────────────┴─────────────────────────────────────────────────────┘
```

### 2. Query Examples & Supporting Data

| User Query | Expected Behavior & Returned Records | Supporting Data Elements |
| :--- | :--- | :--- |
| **"Which textbooks are prescribed for Operating Systems in CSE 2-2?"** | Returns Silberschatz & Tanenbaum with `[Textbook]` badge, JNTUK R23 semester `2-2` mapping, and syllabus PDF link. | `curriculum_recommendations`, `courses`, `books`. |
| **"Find books to learn deep learning and neural networks"** | Returns Goodfellow's *Deep Learning* and Bishop's *Pattern Recognition* with `[General Catalog]` badge and verified book descriptions. | New Category B records in `books`, `book_provenance`, ChromaDB embeddings. |
| **"Where is Fluid Mechanics located in the library?"** | Returns Frank M. White's *Fluid Mechanics* showing simulated rack `SYN-RACK-CIVIL-08` / `SYN-SHELF-10` with explicit **Simulated Location Warning**. | `books`, `simulated_locations`. |
| **"How many copies of CLRS Algorithms are on shelf?"** | Returns Cormen's *Introduction to Algorithms*, but assistant explicitly clarifies: *"Physical copy availability is not tracked by this system."* | System prompt rules, non-fabrication inventory advisory. |
| **"How to bake chocolate cake?"** | Assistant politely declines: *"The available engineering library catalog contains no evidence to answer this question."* | Out-of-domain rejection threshold in `SemanticSearchEngine`. |

---

## PART 6 — Implementation Roadmap & Testing Plan

### Safe Implementation Phases

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│     PHASE A     │     │     PHASE B     │     │     PHASE C     │     │     PHASE D     │
│   Provenance    ├────►│  External Data  ├────►│   Incremental   ├────►│   End-to-End    │
│ Schema Migration│     │    Ingestion    │     │  Vector Update  │     │   Validation    │
└─────────────────┘     └─────────────────┘     └─────────────────┘     └─────────────────┘
```

- **Phase A — Schema Migration (Non-destructive):** Add `book_provenance` table and nullable provenance columns to `books`. Run `PRAGMA foreign_key_check`.
- **Phase B — Controlled External Ingestion:** Script queries Google Books API across the 11 topics. Normalizes ISBNs, authors, and titles. Executes deduplication check. Inserts new books into `books` with `system_book_id` starting at `LIB-BK-0726`. Records provenance in `book_provenance`.
- **Phase C — Incremental Vector Indexing:** Call `collection.upsert()` for newly added books only. Total vectors increases from 725 to $725 + N$. Existing 725 embeddings remain untouched.
- **Phase D — Integration & Verification:** Run full automated test suite (backend, RAG, frontend).

---

### Verification Checklist & Acceptance Criteria

Every gate must pass before declaring external data integration complete:

- [ ] **Gate 1 — Syllabus Immutability:**
  - `SELECT COUNT(*) FROM curriculum_recommendations;` must equal exactly **884**.
  - `SELECT COUNT(*) FROM courses;` must equal exactly **166**.
  - `PRAGMA foreign_key_check;` returns **0 violations**.
- [ ] **Gate 2 — Catalog Preservation:**
  - Original 725 books retain their exact titles, authors, publishers, and IDs.
  - New books receive sequential IDs starting at `LIB-BK-0726`.
- [ ] **Gate 3 — Provenance Auditability:**
  - Every external book record maps 1-to-1 to a record in `book_provenance` with `source_name = 'GoogleBooks'`, valid external ID, and ISO retrieval timestamp.
- [ ] **Gate 4 — Non-Fabrication Compliance:**
  - Newly added external books have **0** records in `simulated_locations` (no fake racks/shelves).
  - Missing ISBNs, years, or descriptions remain `NULL`.
  - Zero placeholder strings (`"N/A"`, `"Unknown"`, `"Placeholder"`) in the database.
- [ ] **Gate 5 — Filter Decoupling:**
  - Querying `POST /api/search/semantic` with `branch='CSE'` returns only syllabus books.
  - Querying without branch/semester returns both syllabus and external books.
- [ ] **Gate 6 — Vector Store Parity:**
  - ChromaDB `collection.count()` in `jntuk_books` exactly equals `SELECT COUNT(*) FROM books;`.
- [ ] **Gate 7 — Regression Suite Execution:**
  - `python src/test_api.py` passes 6/6 test suites.
  - `python src/test_rag.py` passes 8/8 test suites.
  - `npm --prefix frontend test` passes 11/11 tests.
  - Production build `npm --prefix frontend run build` completes with 0 errors.

---

*Verified Facts vs Recommendations Notice: All counts, column definitions, table schemas, and test outputs in this document are verified facts established by direct code and database inspection. All proposed schema additions, API sources, and migration phases are recommendations submitted for user review before implementation.*
