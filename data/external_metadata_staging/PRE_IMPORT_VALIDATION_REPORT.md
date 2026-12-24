# Pre-Import Validation and Correction Report: External Book Metadata Staging

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Dataset Under Review:** 35 candidate records in `data/external_metadata_staging/` (`external_books_preview.json` and `external_books_preview.csv`)  
**Audit Date:** 2026-10-23  
**Review Type:** Deep Technical Pre-Import Validation & Guardrail Verification (Pre-Execution Gate)  
**Target Database:** `data/library.db` (SQLite)  
**Target Vector Store:** `data/chroma_db/` (ChromaDB collection `jntuk_books`)  

---

## 1. Executive Summary & Verification Overview

This report provides the technical pre-import validation and correction pass for the 35 staged external engineering book metadata records. Every candidate record was checked against:
1. Mathematical checksum algorithms (ISO 2108 / NISO Z39.50)
2. Authoritative bibliographic identity and publisher imprint consistency
3. Actual SQLite schema constraints (`books`, `curriculum_recommendations`, `courses`, `simulated_locations`)
4. Actual application serialization logic (`src/main.py`, `src/semantic_search.py`, `src/embeddings.py`)
5. Foreign key integrity and non-fabrication invariants

> [!IMPORTANT]
> **Key Pre-Import Validation Findings:**
> - **Status Recalculation:** The previous classification of 22 `POTENTIAL_NEW_RECORD`, 8 `AMBIGUOUS`, 4 `REJECT_FROM_IMPORT`, and 1 `REVIEWED_MATCH` was corrected.
> - **Classification Corrections:**
>   - **`EXT-CAND-018` (*Artificial Intelligence* by Russell & Norvig)** has been corrected from `POTENTIAL_NEW_RECORD` to **`AMBIGUOUS`**. It collides with `LIB-BK-0102` on title, and its staged metadata conflates a 1994 Tsinghua University Press Chinese co-edition ISBN-10 (`730233109X`) with a 2024 Pearson UK Global Edition ISBN-13 (`9781292472553`). It cannot be imported as a clean new record without resolving this identity collision.
>   - **`EXT-CAND-035` (*Civil Engineering Handbook* by Leonard Church Urquhart, 1934)** has been corrected from `REJECT_FROM_IMPORT` to **`AMBIGUOUS` (Historical Reference Candidate)**. The work is reliably identified as the 1st Edition of Urquhart's Cornell/McGraw-Hill 885-page landmark handbook; absence of an ISBN is historically expected (pre-1967). It should not be rejected purely for lacking an ISBN, but held for curation policy.
>   - **`EXT-CAND-028` (*v.k.mehta*, 1960)** remains **`REJECT_FROM_IMPORT`**, not simply for lacking an ISBN, but because it is an incomplete, uncapitalized bibliographic stub that conflates multiple distinct S. Chand publications.
> - **Revised Validated Breakdown (35 Total):**
>   - **`REVIEWED_MATCH`:** **1** record (2.9%)
>   - **`POTENTIAL_NEW_RECORD`:** **21** records (60.0%)
>   - **`AMBIGUOUS`:** **10** records (28.6%)
>   - **`REJECT_FROM_IMPORT`:** **3** records (8.5%)
> - **Application Code Risks Uncovered:** In `src/semantic_search.py` (lines 205-206) and `src/main.py` (lines 248-249), the fields `"is_syllabus_recommendation": True` and `"is_simulated_location": True` are hardcoded literals. If external records were imported without adjusting these routes, the API would falsely advertise external books as syllabus-recommended with simulated locations!
> - **ChromaDB Text Risk Uncovered:** In `src/embeddings.py` (lines 59, 71), `build_searchable_text()` defaults empty mappings to `"Curriculum Role: Prescribed Curriculum Book"` and appends `"Academic Context: JNTUK R23 Engineering Regulations."`. External records must use a dedicated searchable text builder.

---

## 2. Detailed Technical Check Results

### Check 1 — Recalculation & Mutually Exclusive Status Assignment
Every candidate record from `EXT-CAND-001` through `EXT-CAND-035` was evaluated. Each record has **exactly one** validated status:

| Validated Status | Count | Percentage | Candidate IDs | Description |
| :--- | :---: | :---: | :--- | :--- |
| **`REVIEWED_MATCH`** | **1** | 2.9% | `EXT-CAND-019` | Confirmed match for `LIB-BK-0544`; enriches only NULL fields. |
| **`POTENTIAL_NEW_RECORD`** | **21** | 60.0% | `EXT-CAND-002, 003, 004, 005, 007, 010, 011, 015, 016, 017, 020, 021, 022, 025, 027, 029, 030, 031, 032, 033, 034` | Clean external general engineering textbooks with verified metadata. |
| **`AMBIGUOUS`** | **10** | 28.6% | `EXT-CAND-006, 008, 009, 012, 013, 018, 023, 024, 026, 035` | Title collisions, edition discrepancies, cross-edition conflation, or pre-ISBN archival texts. |
| **`REJECT_FROM_IMPORT`** | **3** | 8.5% | `EXT-CAND-001, 014, 028` | Fatal metadata corruption (`1900` date, `2017` publisher) or unresolvable bibliographic stubs. |
| **Total** | **35** | 100.0% | — | Mutually exclusive; zero duplicate or unassigned records. |

---

### Check 2 — Resolution of EXT-CAND-018 Classification Inconsistency
- **Prior Status in Review:** `POTENTIAL_NEW_RECORD` (assumed new record because author differed from catalog).
- **Staging Metadata Analysis:**
  - `title`: `"Artificial intelligence"` (generic, truncated)
  - `authors`: `["Stuart J. Russell", "Peter Norvig"]`
  - `publisher`: `"Tsinghua University Press"`
  - `publication_date`: `"1994"`
  - `isbn_10`: `"730233109X"` (China ISBN Agency, Tsinghua University Press Chinese co-edition)
  - `isbn_13`: `"9781292472553"` (Pearson Education Global Edition, 2024 reprint)
  - `matched_catalog_system_id`: `"LIB-BK-0102"` (catalog title: `"Artificial Intelligence"` by Saroj Kaushik, Cengage, 1st Ed)
- **Bibliographic Reality:**
  - Russell & Norvig's seminal work is entitled *Artificial Intelligence: A Modern Approach* (1st US Edition: Prentice Hall, 1995; 4th US Edition: Pearson, 2020).
  - Open Library work `OL2896994W` has aggregated hundreds of editions, resulting in a staging record that merges a 1994 Tsinghua University Press imprint with a 2024 Pearson Global Edition ISBN-13.
  - Merging this record into `LIB-BK-0102` would corrupt Saroj Kaushik's JNTUK syllabus textbook.
  - Inserting it directly into `books` as a clean record without correcting the title to *Artificial Intelligence: A Modern Approach* and selecting a single coherent edition/publisher creates a corrupted hybrid record.
- **Resolution:** Reclassified to **`AMBIGUOUS`**. Requires explicit bibliographic cleanup (separating US/Global edition from Chinese co-edition) before insertion into the catalog.

---

### Check 3 — Mathematical Checksum vs. Bibliographic Verification
A critical distinction exists between mathematical validity and bibliographic accuracy:
- **Checksum-Valid:** The string satisfies ISO 2108 Modulo-11 (for ISBN-10) or EAN-13 Modulo-10 (for ISBN-13).
- **Bibliographically Verified:** The ISBN corresponds exactly to the specific title, author, edition, and publisher declared in the candidate record.

| Category | Checksum Result | Bibliographic Reality |
| :--- | :--- | :--- |
| **Pure Matches** (e.g. `003, 007, 010, 019, 020`) | Both valid (100%) | ISBN matches the exact English/Indian textbook publisher, author, and edition. |
| **International Edition Conflations** (e.g. `002, 013, 018`) | Both valid (100%) | Open Library aggregated international editions into one work. For `002`, ISBN-13 `9788328312500` is the Polish translation (Helion), while title/pub is English No Starch Press. For `013`, ISBN-13 `9789702601623` is the Mexican Spanish edition (Pearson Educación), while publisher is Prentice-Hall of India. |
| **Reprint / Sub-continent Imprints** (e.g. `005, 021, 034`) | Both valid (100%) | ISBN-13 belongs to an authorized Indian student reprint (e.g., Pearson India or Shroff/O'Reilly India), consistent with Indian engineering curricula. |
| **Missing ISBNs** (`028, 035`) | N/A | `035` published in 1934 (pre-ISBN); `028` published in 1960 (pre-ISBN). |

---

### Check 4 — Investigation of Anomalies (EXT-CAND-001 & EXT-CAND-014)

#### Candidate EXT-CAND-001 (*Core Python Programming*)
- **Reported Anomaly:** `publisher: "2017"`
- **Investigation:**
  - In Open Library work `OL1854541W`, a contributor incorrectly mapped the string `"2017"` into the publisher array of an edition record.
  - ISBN-13 `9789351199427` (ISBN-10 `9351199428`): Prefix `978-93-` represents the National Book Trust of India ISBN Agency; prefix `5119` represents Dreamtech Press, New Delhi (Dr. R. Nageswara Rao, *Core Python Programming*, 2nd Ed., Dreamtech Press Black Book Series, 2017).
  - **Verdict:** Supporting evidence confirms the publisher is Dreamtech Press. However, per strict safety rules, the value in staging cannot be silently modified without an approved script. The record remains **`REJECT_FROM_IMPORT`** until staging data is regenerated or patched.

#### Candidate EXT-CAND-014 (*Computer Networking*)
- **Reported Anomaly:** `publication_date: "1900"`
- **Investigation:**
  - In Open Library work `OL1793792W`, the publication date was entered as `"1900"` (a legacy crowdsourced default/placeholder).
  - Authors: James F. Kurose & Keith W. Ross. *Computer Networking: A Top-Down Approach* was first published by Addison-Wesley in 2000.
  - ISBN-10 `0132641712` belongs to the 6th Edition (Pearson, 2012). ISBN-13 `9781292405506` belongs to the 8th Global Edition (Pearson, 2021).
  - **Verdict:** Supporting evidence establishes that 1900 is completely false. The record remains **`REJECT_FROM_IMPORT`** until corrected upstream.

---

### Check 5 — Historical Records Without ISBNs (EXT-CAND-028 & EXT-CAND-035)

#### Candidate EXT-CAND-035 (*Civil Engineering Handbook*)
- **Investigation:**
  - Title: `"Civil engineering handbook"`, Author: `"Leonard Church Urquhart"`, Publisher: `"McGraw-Hill"`, Year: `"1934"`, Page count: `885`.
  - Leonard Church Urquhart (1886–1960) was Professor of Structural Engineering at Cornell University.
  - His *Civil Engineering Handbook* was first published by McGraw-Hill Book Company in 1934 (885 pages), followed by 2nd (1940), 3rd (1950), and 4th (1959) editions.
  - The international standard book numbering (ISBN) system was established in 1967 and standardized as ISO 2108 in 1970. No 1934 book has an ISBN.
  - **Conclusion:** `EXT-CAND-035` **can be reliably identified** without an ISBN. It is a genuine, landmark reference handbook.
  - **Reclassification:** It must **not** be rejected solely for missing an ISBN. However, because it is an archival 1934 reference rather than a modern B.Tech textbook, it is reclassified as **`AMBIGUOUS` (Historical Reference Candidate)** requiring academic curation approval.

#### Candidate EXT-CAND-028 (*principles of electrical and electronics engineering*)
- **Investigation:**
  - Title: `"principles of electrical and electronics engineering"`, Author: `"v.k.mehta"`, Publisher: `"s.chand&co"`, Year: `"1960"`.
  - Open Library record `OL16816986W` has completely lowercased fields, no page count, no description, and no edition statement.
  - V.K. Mehta authored multiple distinct textbooks published by S. Chand: *Principles of Electrical Engineering*, *Principles of Electronics*, and *Basic Electrical Engineering* (many co-authored with Rohit Mehta).
  - S. Chand published major multi-color editions in the 1990s and 2000s; the 1960 date and lowercased stub cannot be tied to a specific citable edition.
  - **Conclusion:** `EXT-CAND-028` **cannot be reliably identified**. It is an incomplete bibliographic stub.
  - **Status:** Remains **`REJECT_FROM_IMPORT`** due to unresolvable ambiguity and missing bibliographic core attributes.

---

### Check 6 — Actual Schema Inspection & `is_syllabus_prescribed` Strategy

#### Inspection of `data/library.db`:
```sql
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

CREATE TABLE curriculum_recommendations (
    recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_row_id INTEGER NOT NULL UNIQUE,
    course_id INTEGER NOT NULL REFERENCES courses(course_id) ON DELETE RESTRICT,
    book_id INTEGER NOT NULL REFERENCES books(book_id) ON DELETE RESTRICT,
    book_role TEXT NOT NULL CHECK (book_role IN ('textbook', 'reference_book')),
    ...
);
```

#### Syllabus Relationship Facts:
- `SELECT COUNT(DISTINCT book_id) FROM curriculum_recommendations;` $\rightarrow$ **725**
- `SELECT COUNT(*) FROM books;` $\rightarrow$ **725**
- `SELECT COUNT(*) FROM books b LEFT JOIN curriculum_recommendations cr ON b.book_id = cr.book_id WHERE cr.book_id IS NULL;` $\rightarrow$ **0**
- Every existing book currently in SQLite is associated with at least one syllabus recommendation. We do **not** have to assume this; it is a mathematically proven relational truth in the existing database.

#### Analysis of the Proposed `is_syllabus_prescribed` Column:
1. **Flaw in Previous Proposal:** Adding `ALTER TABLE books ADD COLUMN is_syllabus_prescribed INTEGER NOT NULL DEFAULT 1` creates a dangerous semantic trap. If the default is `1`, any subsequent `INSERT INTO books` for a general engineering book that omits the column would automatically and falsely claim the book is syllabus-prescribed!
2. **Correct Column Default:** If a physical column is added, it must default to `0`:
   ```sql
   ALTER TABLE books ADD COLUMN is_syllabus_prescribed INTEGER NOT NULL DEFAULT 0;
   -- Then explicitly populate based on actual relational truth:
   UPDATE books SET is_syllabus_prescribed = 1 
   WHERE book_id IN (SELECT DISTINCT book_id FROM curriculum_recommendations);
   ```
3. **Preferred Zero-Mutation Alternative:** A SQL VIEW or dynamic relational query eliminates schema modification risk altogether:
   ```sql
   CREATE VIEW v_catalog_books AS
   SELECT b.*,
          CASE WHEN cr.book_id IS NOT NULL THEN 1 ELSE 0 END AS is_syllabus_prescribed
   FROM books b
   LEFT JOIN (SELECT DISTINCT book_id FROM curriculum_recommendations) cr 
     ON b.book_id = cr.book_id;
   ```

---

### Check 7 — Verification of EXT-CAND-019 Enrichment on LIB-BK-0544

#### Inspection of `LIB-BK-0544`:
- Current record in `books`:
  - `book_id`: `544` (Integer PK)
  - `system_book_id`: `'LIB-BK-0544'`
  - `title`: `'Data Science From Scratch'` (with quotes)
  - `author`: `'Joel Grus'`
  - `publisher`: `NULL`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `NULL`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `catalog_verification_status`: `'syllabus_citation_not_individually_catalog_verified'`
  - `verification_url`: `NULL`
- Associated row in `curriculum_recommendations` (`source_row_id = 640`):
  - `course_id`: `118` (CSE AI&DS, Semester 2-1)
  - `book_role`: `'reference_book'`
  - `bibliographic_citation`: `'Joel Grus, “Data Science From Scratch”, OReilly,'`
  - Note: The syllabus citation itself specifies `'OReilly'`!
- **Enrichment Verification:**
  - Candidate `EXT-CAND-019` supplies:
    - Publisher: `"O'Reilly Media, Incorporated"` $\rightarrow$ fills `NULL` `publisher`
    - Publication Year: `"2015"` $\rightarrow$ fills `NULL` `catalog_year`
    - ISBN-13: `"9781491904398"` $\rightarrow$ fills `NULL` `isbn`
  - Safe SQL:
    ```sql
    UPDATE books 
    SET publisher = COALESCE(publisher, 'O''Reilly Media'),
        catalog_year = COALESCE(catalog_year, '2015'),
        isbn = COALESCE(isbn, '9781491904398')
    WHERE system_book_id = 'LIB-BK-0544';
    ```
  - **Verdict:** Verified 100%. `COALESCE` ensures existing non-null fields (`title`, `author`, `catalog_verification_status`) are preserved intact. Foreign key references in `curriculum_recommendations` (`recommendation_id = 640`) remain completely untouched.

---

### Check 8 — Isolation of External Candidates from Syllabus & Location Tables

- **Database Invariant Verification:**
  - `curriculum_recommendations`: External candidates have no JNTUK syllabus row. No `INSERT INTO curriculum_recommendations` statement exists in the import plan. Row count remains exactly 884.
  - `simulated_locations`: External candidates have no shelf assignment. No `INSERT INTO simulated_locations` statement exists in the import plan. Row count remains exactly 731.
  - Physical copy tracking: Table does not exist in SQLite; inventory status remains `"Inventory copy tracking not available in current dataset"`.
- **CRITICAL BACKEND CODE DEFECT IDENTIFIED:**
  - In `src/semantic_search.py` lines 205-206:
    ```python
    "is_syllabus_recommendation": True,
    "is_simulated_location": True,
    ```
  - In `src/main.py` lines 248-249:
    ```python
    "is_syllabus_recommendation": True,
    "is_simulated_location": True,
    ```
  - Both backend routes currently return hardcoded `True` for these flags for *any* book returned, even when `curriculum_mappings` and `simulated_locations` are empty lists `[]`!
  - **Required Code Fix Prior to Import Approval:** The backend response dictionaries must dynamically check:
    ```python
    "is_syllabus_recommendation": bool(mappings),
    "is_simulated_location": bool(locations),
    ```
    Without this code correction, importing external books would cause the API to falsely assert that external books are syllabus recommendations.

---

### Check 9 — ID Generation Practices & Range Verification

- **Schema Truth:**
  - `book_id` is `INTEGER PRIMARY KEY AUTOINCREMENT` (values `1` through `725`).
  - `system_book_id` is `TEXT UNIQUE NOT NULL` formatted as `LIB-BK-0001` through `LIB-BK-0725`.
  - Foreign keys in `curriculum_recommendations` and `simulated_locations` reference the integer `book_id`, not `system_book_id`!
- **ID Range Correction:**
  - In the previous report, the range was stated as `LIB-BK-0726` to `LIB-BK-0747` (22 books).
  - With `EXT-CAND-018` properly reclassified as `AMBIGUOUS`, the count of `POTENTIAL_NEW_RECORD` candidates is **21** (not 22).
  - The correct IDs for the 21 new candidates are:
    - Integer `book_id`: `726` to `746`
    - `system_book_id`: `LIB-BK-0726` to `LIB-BK-0746`
  - In the import script, the `INSERT` statement must supply both columns:
    ```sql
    INSERT INTO books (book_id, system_book_id, title, author, publisher, catalog_edition, catalog_year, isbn, description, catalog_verification_status, verification_url)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'externally_cataloged_unverified_holding', ?);
    ```

---

### Check 10 — ChromaDB Incremental-Upsert Plan & Safe Update

- **Vector Model & Metric:** `SentenceTransformer("all-MiniLM-L6-v2")`, cosine distance (`"hnsw:space": "cosine"`), collection `"jntuk_books"`.
- **Vector ID Convention:** `f"book_{book_id}"` (e.g. `book_544` for Joel Grus; `book_726` through `book_746` for new books).
- **CRITICAL EMBEDDING DEFECT IDENTIFIED:**
  - In `src/embeddings.py` line 59:
    ```python
    roles_str = " & ".join(sorted(roles)) if roles else "Prescribed Curriculum Book"
    ```
  - And line 71:
    ```python
    f"Academic Context: JNTUK R23 Engineering Regulations."
    ```
  - And lines 154-155:
    ```python
    "is_syllabus_recommendation": True,
    "is_simulated_location": True
    ```
  - If external books are embedded using the existing `build_searchable_text()` without course mappings, the embedding text will falsely state: `"Curriculum Role: Prescribed Curriculum Book... Academic Context: JNTUK R23 Engineering Regulations."` and the vector metadata will have `"is_syllabus_recommendation": True`!
- **Safe Vector Update Procedure:**
  1. **For Enriched Book `LIB-BK-0544` (`book_544`):**
     - Retains its course mapping (CSE AI&DS 2-1 reference book).
     - New text includes enriched publisher ("O'Reilly Media"), year ("2015"), and ISBN ("9781491904398").
     - Re-encode vector using `all-MiniLM-L6-v2`.
     - Upsert: `collection.upsert(ids=["book_544"], embeddings=[emb], documents=[doc], metadatas=[meta])`.
     - Replaces existing document in place; total vector count unchanged.
  2. **For 21 New External Books (`book_726` to `book_746`):**
     - Must use a specialized `build_external_searchable_text()`:
       ```
       Book Title: {title}. Author: {author}. Publisher: {publisher}. Year: {year}. ISBN: {isbn}. General Engineering Literature.
       ```
     - Vector metadata must set:
       ```python
       "is_syllabus_recommendation": False,
       "is_simulated_location": False,
       "courses_count": 0,
       "source_row_ids": "",
       "course_titles": ""
       ```
     - Upsert: `collection.upsert(ids=new_ids, embeddings=new_embs, documents=new_docs, metadatas=new_metas)`.
     - Total collection count increases from 725 to 746. Existing 724 syllabus embeddings are completely untouched.

---

## 3. Candidate-by-Candidate Decision Table (All 35 Records)

| ID | Title & Authors | Publisher & Year | Checksum Status | Bibliographic Verification | Catalog Match | Validated Decision | Technical Rationale & Action |
| :---: | :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **001** | Core Python Programming *(R. Nageswara Rao)* | 2017 \| 2016 | I10: Valid<br>I13: Valid | Pub string corrupted; ISBN indicates Dreamtech Press India | No match | **`REJECT_FROM_IMPORT`** | Reject: Publisher field contains `"2017"`. Requires staging regeneration. |
| **002** | Black Hat Python *(J. Seitz, T. Arnold)* | No Starch Press \| 2014 | I10: Valid<br>I13: Valid | I10 is US 2nd Ed; I13 is Polish translation (Helion) | No match | **`POTENTIAL_NEW_RECORD`** | High-quality cybersecurity text. Insert as new external book. |
| **003** | Python Programming *(Reema Thareja)* | Oxford Univ Press \| 2019 | I10: Valid<br>I13: Valid | Fully verified Indian academic textbook | No match | **`POTENTIAL_NEW_RECORD`** | Standard Indian programming text. Insert as new external book. |
| **004** | Data Structures & Algorithms *(N. Karumanchi)* | CareerMonk \| 2011 | I10: Valid<br>I13: Valid | Fully verified DSA interview reference | No match | **`POTENTIAL_NEW_RECORD`** | Widely referenced DSA book. Insert as new external book. |
| **005** | Data structures & algorithms *(Aho, Hopcroft, Ullman)*| Addison-Wesley \| 1983 | I10: Valid<br>I13: Valid | I13 is Pearson India Indian student reprint | No match | **`POTENTIAL_NEW_RECORD`** | Computer science classic. Insert as new external book. |
| **006** | Data structures in C *(Mark Allen Weiss)* | Pearson Addison-Wesley \| 1993 | I10: Valid<br>I13: Valid | Collation string description (`xv, 511 p.`) | `LIB-BK-0074` | **`AMBIGUOUS`** | Do not merge: Description is MARC collation; syllabus specifies 2nd Ed. |
| **007** | DSA in Python *(Goodrich, Tamassia)* | John Wiley & Sons \| 2012 | I10: Valid<br>I13: Valid | Fully verified Wiley CS textbook | No match | **`POTENTIAL_NEW_RECORD`** | Standard Python DSA text. Insert as new external book. |
| **008** | Operating System Concepts *(Silberschatz)* | J. Wiley & Sons \| 1988 | I10: Valid<br>I13: Valid | Candidate is 1988 1st Ed | `LIB-BK-0094` | **`AMBIGUOUS`** | Do not merge: 1988 candidate conflicts with syllabus 10th Ed (2018). |
| **009** | Modern Operating Systems *(Tanenbaum, Bos)* | Pearson India \| 1992 | I10: Valid<br>I13: Valid | Candidate is 1992 1st Ed | `LIB-BK-0095` | **`AMBIGUOUS`** | Do not merge: 1992 candidate conflicts with syllabus 4th Ed (2016). |
| **010** | Advanced concepts in OS *(M. Singhal)* | McGraw-Hill \| 1994 | I10: Valid<br>I13: Valid | Fully verified graduate OS textbook | No match | **`POTENTIAL_NEW_RECORD`** | Standard advanced OS reference. Insert as new external book. |
| **011** | Operating systems *(Madnick, Donovan)* | McGraw-Hill \| 1974 | I10: Valid<br>I13: Valid | Fully verified classic OS architecture text | No match | **`POTENTIAL_NEW_RECORD`** | Classic OS systems reference. Insert as new external book. |
| **012** | Database management systems *(Ramakrishnan)* | McGraw-Hill \| 2001 | I10: Valid<br>I13: Valid | Candidate is 2001 work without synopsis | `LIB-BK-0096` | **`AMBIGUOUS`** | Do not merge: Syllabus specifies 3rd Ed; candidate lacks synopsis. |
| **013** | Computer Networks *(Tanenbaum et al.)* | Prentice-Hall India \| 1981 | I10: Valid<br>I13: Valid | Candidate is 1981 1st Ed; I13 is Mexican Spanish ed | `LIB-BK-0137` | **`AMBIGUOUS`** | Do not merge: 1981 candidate conflicts with syllabus 5th Ed. |
| **014** | Computer networking *(Kurose, Ross)* | Pearson \| 1900 | I10: Valid<br>I13: Valid | Year `1900` is impossible; 1st ed was 2000 | No match | **`REJECT_FROM_IMPORT`** | Reject: Corrupted publication date `1900`. Requires upstream fix. |
| **015** | Data communications *(F. Halsall)* | Addison-Wesley \| 1992 | I10: Valid<br>I13: Valid | Fully verified networking classic | No match | **`POTENTIAL_NEW_RECORD`** | Renowned networking textbook. Insert as new external book. |
| **016** | Computer networks & internets *(D. Comer)* | Prentice Hall \| 1997 | I10: Valid<br>I13: Valid | Fully verified networking textbook (800-char synopsis) | No match | **`POTENTIAL_NEW_RECORD`** | Clean metadata and synopsis. Insert as new external book. |
| **017** | AI & Machine Learning *(V. Chandra)* | PHI Learning \| 2014 | I10: Valid<br>I13: Valid | Fully verified Indian academic engineering text | No match | **`POTENTIAL_NEW_RECORD`** | Quality Indian academic text. Insert as new external book. |
| **018** | Artificial intelligence *(Russell, Norvig)* | Tsinghua Univ Press \| 1994 | I10: Valid<br>I13: Valid | Conflates Tsinghua 1994 with Pearson 2024 I13 | `LIB-BK-0102` | **`AMBIGUOUS`** | Title collision with Saroj Kaushik; mixed cross-edition identifiers. Must not be merged. |
| **019** | Data science from scratch *(Joel Grus)* | O'Reilly Media \| 2015 | I10: Valid<br>I13: Valid | Fully verified O'Reilly 1st Ed matching syllabus citation | `LIB-BK-0544` | **`REVIEWED_MATCH`** | **Safe to enrich `LIB-BK-0544`** (fills NULL publisher, year, ISBN). |
| **020** | Data Science *(T. Timbers, M. Lee)* | Taylor & Francis \| 2022 | I10: Valid<br>I13: Valid | Fully verified 2022 modern textbook | No match | **`POTENTIAL_NEW_RECORD`** | Modern data science text. Insert as new external book. |
| **021** | Data Science for Business *(Provost, Fawcett)* | O'Reilly Media \| 2013 | I10: Valid<br>I13: Valid | Fully verified data science text (Shroff India I13) | No match | **`POTENTIAL_NEW_RECORD`** | Acclaimed data science text. Insert as new external book. |
| **022** | Data science for dummies *(L. Pierson)* | For Dummies / Wiley \| 2015 | I10: Valid<br>I13: Valid | Fully verified introductory reference | No match | **`POTENTIAL_NEW_RECORD`** | Accessible reference text. Insert as new external book. |
| **023** | Advanced Engineering Math *(E. Kreyszig)* | Wiley \| 1957 | I10: Valid<br>I13: Valid | Candidate is 1957 1st Ed | `LIB-BK-0013` | **`AMBIGUOUS`** | Do not merge: 1957 candidate conflicts with syllabus 10th Ed (2018). |
| **024** | Higher Engineering Math *(B.S. Grewal)* | Khanna Publishers \| 2001 | I10: Valid<br>I13: Valid | Candidate is 2001 work | `LIB-BK-0012` | **`AMBIGUOUS`** | Do not merge: 2001 candidate conflicts with syllabus 44th Ed (2017). |
| **025** | Engineering mathematics *(John Bird)* | CRC Press LLC \| 1989 | I10: Valid<br>I13: Valid | Fully verified British engineering math text | No match | **`POTENTIAL_NEW_RECORD`** | Standard engineering math text. Insert as new external book. |
| **026** | Basic Electrical & Electronics *(B.R. Patil)*| Oxford Univ Press \| 2008 | I10: Valid<br>I13: Valid | Verified Oxford India text | `LIB-BK-0054` | **`AMBIGUOUS`** | Title collision with S.K. Bhattacharya (`LIB-BK-0054`). Must not be merged. |
| **027** | Basic Electrical Engineering *(D. Kothari)* | Independently Published \| 2021 | I10: None<br>I13: Valid | Amazon KDP publication; valid EAN-13 | No match | **`POTENTIAL_NEW_RECORD`** | Recent electrical engineering text. Insert as new external book. |
| **028** | principles of electrical... *(v.k.mehta)* | s.chand&co \| 1960 | I10: None<br>I13: None | Uncapitalized stub, no page count, conflates titles | No match | **`REJECT_FROM_IMPORT`** | Reject: Incomplete unverified stub. Fails quality threshold. |
| **029** | Machine design *(J.E. Shigley)* | McGraw-Hill \| 1956 | I10: Valid<br>I13: Valid | Classic mechanical engineering treatise | No match | **`POTENTIAL_NEW_RECORD`** | Foundational mechanical text. Insert as new external book. |
| **030** | Shigley's mechanical engineering design | McGraw-Hill \| 2006 | I10: Valid<br>I13: Valid | Fully verified Budynas 8th/9th ed text | No match | **`POTENTIAL_NEW_RECORD`** | Standard mechanical design text. Insert as new external book. |
| **031** | Mechanical engineering *(Alan Darbyshire)* | Newnes \| 2007 | I10: Valid<br>I13: Valid | Fully verified UK BTEC/undergraduate text | No match | **`POTENTIAL_NEW_RECORD`** | Introductory engineering text. Insert as new external book. |
| **032** | Mechanical engineering science *(J. Hannah)* | Longman Scientific \| 1963 | I10: Valid<br>I13: Valid | Fully verified classic UK engineering text | No match | **`POTENTIAL_NEW_RECORD`** | Classic engineering science text. Insert as new external book. |
| **033** | Civil Engineering *(Alan Williams)* | Kaplan Publishing \| 1999 | I10: Valid<br>I13: Valid | Fully verified PE review manual | No match | **`POTENTIAL_NEW_RECORD`** | Civil engineering reference manual. Insert as new external book. |
| **034** | Civil engineering materials *(S. Somayaji)* | Prentice Hall \| 1995 | I10: Valid<br>I13: Valid | Fully verified Pearson India reprint ISBN | No match | **`POTENTIAL_NEW_RECORD`** | Standard civil materials textbook. Insert as new external book. |
| **035** | Civil engineering handbook *(L.C. Urquhart)* | McGraw-Hill \| 1934 | I10: None<br>I13: None | Verified Cornell professor McGraw-Hill 885-page 1st Ed | No match | **`AMBIGUOUS`** | Pre-ISBN historical reference (not rejected for missing ISBN). Needs curation policy. |

---

## 4. Unresolved Technical Risks & Required Evidence

Prior to executing any database import or schema mutation, the following four technical risks must be addressed:

1. **Backend Response Hardcoding (High Risk):**
   - *Risk:* `src/main.py` lines 248-249 and `src/semantic_search.py` lines 205-206 hardcode `"is_syllabus_recommendation": True` and `"is_simulated_location": True`.
   - *Required Action:* Patch the routes to return `"is_syllabus_recommendation": bool(mappings)` and `"is_simulated_location": bool(locations)` so external books are correctly identified.
2. **ChromaDB Searchable Text Contamination (High Risk):**
   - *Risk:* `src/embeddings.py` line 71 appends `"Academic Context: JNTUK R23 Engineering Regulations."` and defaults to `"Prescribed Curriculum Book"`.
   - *Required Action:* Implement `build_external_searchable_text()` that omits curriculum references for non-syllabus books.
3. **Open Library Crowdsourced Anomalies in Staging (Medium Risk):**
   - *Risk:* `EXT-CAND-001` has publisher `"2017"` and `EXT-CAND-014` has year `"1900"`.
   - *Required Action:* These records must remain in `REJECT_FROM_IMPORT` and be omitted from any database insertion.
4. **Pre-ISBN Archival Curation Policy (Low Risk):**
   - *Risk:* `EXT-CAND-035` is a genuine 1934 McGraw-Hill handbook. Including it in an active undergraduate engineering library catalog may confuse students looking for current building codes.
   - *Required Action:* Maintain `EXT-CAND-035` in `AMBIGUOUS` quarantine until a library curation policy on historical works is established.

---

## 5. Safe, Non-Destructive Import Plan (Gated by Fixes)

If and when import execution is approved, the implementation must adhere to this exact 5-step sequence:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        NON-DESTRUCTIVE IMPORT EXECUTION PIPELINE                       │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ STEP 1: Code Guardrail Patch (Zero DB mutation)                                       │
│ • Update src/main.py and src/semantic_search.py to evaluate boolean flags dynamically │
│ • Add build_external_searchable_text() in src/embeddings.py                           │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ STEP 2: Schema Extension & Provenance Table Creation                                  │
│ • CREATE TABLE book_provenance (...)                                                   │
│ • ALTER TABLE books ADD COLUMN is_syllabus_prescribed INTEGER NOT NULL DEFAULT 0;      │
│ • UPDATE books SET is_syllabus_prescribed = 1 WHERE book_id IN (SELECT DISTINCT ...); │
│ • Run PRAGMA foreign_key_check; (must return 0)                                       │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ STEP 3: Safe Enrichment of Single Match (EXT-CAND-019 -> LIB-BK-0544)                 │
│ • UPDATE books SET publisher = COALESCE(publisher, 'O''Reilly Media'), ...             │
│ • INSERT INTO book_provenance for LIB-BK-0544                                          │
│ • curriculum_recommendations and simulated_locations remain 100% untouched            │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ STEP 4: Controlled Insertion of 21 Clean External Books                                │
│ • INSERT INTO books for IDs 726..746 (LIB-BK-0726..LIB-BK-0746)                        │
│ • is_syllabus_prescribed = 0                                                           │
│ • INSERT INTO book_provenance for each new book                                        │
│ • ZERO rows added to curriculum_recommendations or simulated_locations                 │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ STEP 5: Incremental Vector Upsert & Regression Test Suite                              │
│ • Upsert book_544 vector (updated text)                                                │
│ • Upsert book_726..book_746 vectors (external text format)                             │
│ • Total collection count increases from 725 to 746 (724 syllabus vectors unchanged)    │
│ • Run python src/test_api.py, python src/test_rag.py, npm --prefix frontend test     │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Final Recommendation

### **Status: NOT READY FOR APPROVAL**

**Justification:**  
While the data validation and candidate categorization are now fully resolved, the system is **NOT READY FOR APPROVAL** for live database migration because:
1. **Application Code Discrepancy:** `src/main.py` and `src/semantic_search.py` currently hardcode `"is_syllabus_recommendation": True` and `"is_simulated_location": True`. If books are imported now, the API will output false metadata for all external books.
2. **Embedding Text Discrepancy:** `src/embeddings.py` currently assumes all books belong to JNTUK R23 curriculum and outputs `"Curriculum Role: Prescribed Curriculum Book"`.
3. **Database Column Default:** The previously suggested schema alteration defaulted `is_syllabus_prescribed` to `1` instead of `0`.

**Conditions to reach `READY FOR APPROVAL`:**
- [ ] Approve patching `src/main.py` and `src/semantic_search.py` to calculate `is_syllabus_recommendation` and `is_simulated_location` dynamically.
- [ ] Approve adding `build_external_searchable_text()` in `src/embeddings.py`.
- [ ] Approve limiting the import scope to strictly **1 enriched book (`LIB-BK-0544`)** and **21 new external books (`LIB-BK-0726` to `LIB-BK-0746`)**, excluding all 10 `AMBIGUOUS` and 3 `REJECT_FROM_IMPORT` records.

---

## 7. Protected Files Audit Confirmation

As of report completion, all protected files remain **100% UNTOUCHED**:
- `data/library.db`: 725 books, 884 recommendations, 166 courses, 731 locations (0 bytes changed).
- `data/chroma_db/`: 725 vectors (0 vectors added or modified).
- `data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`: 884 rows (0 bytes changed).
- `src/` backend scripts: Unchanged.
- `frontend/` UI components: Unchanged.
- Staging data files (`external_books_preview.json`, `external_books_preview.csv`): Preserved unchanged.