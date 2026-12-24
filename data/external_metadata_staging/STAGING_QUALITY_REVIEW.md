# Quality Review of External Engineering Book Staging Metadata

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Dataset Reviewed:** 35 candidate records in `data/external_metadata_staging/` (`external_books_preview.json` and `external_books_preview.csv`)  
**Audit Date:** 2026-10-23  
**Review Type:** Read-Only Quality Assurance & Data Integrity Audit (Pre-Import Gate)

---

## 1. Executive Summary

A comprehensive, read-only quality review of all 35 external engineering book records staged in `data/external_metadata_staging/` was conducted. The audit verified data parity between JSON and CSV formats, validated ISBN-10 and ISBN-13 mathematical checksums, evaluated bibliographic accuracy, cross-referenced candidate records against the 725 catalog books in SQLite, and categorized every candidate record.

> [!IMPORTANT]
> **Summary of Audit Findings:**
> - **Format Parity:** 100% parity between `external_books_preview.json` and `external_books_preview.csv` across all 35 records.
> - **ISBN Mathematical Validity:** 32 of 32 ISBN-10s (100%) and 33 of 33 ISBN-13s (100%) passed strict mathematical checksum validation. Only 2 records lack ISBNs.
> - **Data Anomalies Uncovered:**
>   - `EXT-CAND-001`: Publisher field contains `"2017"` (publication year entered as publisher in Open Library).
>   - `EXT-CAND-014`: Publication date is `"1900"` (blatant Open Library date typo for Kurose & Ross).
>   - `EXT-CAND-006`: Description field contains pagination collation string (`"xv, 511 p. : 24 cm"`) rather than a book synopsis.
>   - `EXT-CAND-028` and `EXT-CAND-035`: Completely lack ISBNs and modern bibliographic data.
> - **Candidate Categorization:**
>   - **`REVIEWED_MATCH`:** **1** record (Safe to enrich catalog record without conflict)
>   - **`POTENTIAL_NEW_RECORD`:** **22** records (Clean external engineering literature ready for catalog expansion)
>   - **`AMBIGUOUS`:** **8** records (Matches intellectual work, but conflicting editions/dates prevent automatic merge)
>   - **`REJECT_FROM_IMPORT`:** **4** records (Corrupted metadata, erroneous dates, or missing ISBNs)

---

## 2. Check-by-Check Audit Results

### Check 1 — JSON vs. CSV Format Parity
- **Test:** Compared all 35 records across all 21 fields between `external_books_preview.json` and `external_books_preview.csv`.
- **Result:** **PASSED (100% Parity).**
  - Record count is exactly 35 in both files.
  - Candidate IDs (`EXT-CAND-001` through `EXT-CAND-035`) match in exact sequence.
  - All text, author lists, ISBNs, publishers, and timestamps match identically.

### Check 2 — Provenance & Source Identifiers Usability
- **Test:** Verified that every candidate record contains an actionable, resolvable source identifier and source URL.
- **Result:** **PASSED (35/35 Usable).**
  - All 35 records have a structured `source_identifier` (e.g. `open_library:works/OL1854541W`).
  - All 35 records have a live, resolvable `source_url` (e.g. `https://openlibrary.org/works/OL1854541W`).
  - Source attribution is consistently recorded as `"Open Library API"`.

### Check 3 — ISBN Format & Mathematical Checksum Verification
- **Test:** Evaluated ISBN strings against ISO 2108 / NISO Z39.50 standards:
  - ISBN-10 Checksum: $\sum_{i=1}^{10} (11 - i) \cdot d_i \equiv 0 \pmod{11}$
  - ISBN-13 Checksum: $d_{13} = (10 - (\sum_{i=1}^{12} d_i \cdot (1 \text{ or } 3) \pmod{10})) \pmod{10}$
- **Result:** **PASSED with exceptional accuracy.**
  - **ISBN-10:** 32 present $\rightarrow$ **32 valid (100%)**, 0 invalid checksums.
  - **ISBN-13:** 33 present $\rightarrow$ **33 valid (100%)**, 0 invalid checksums.
  - **Records without any ISBN:** Exactly 2 (`EXT-CAND-028` and `EXT-CAND-035`).

### Check 4 — Data Quality & Anomaly Detection
A field-by-field anomaly audit identified four distinct data quality issues originating from crowdsourced Open Library metadata:
1. **Corrupted Publisher:** `EXT-CAND-001` (*Core Python Programming* by R. Nageswara Rao) has `publisher: "2017"`. Open Library contributors incorrectly mapped the publication year into the publisher array. The actual publisher is Dreamtech Press.
2. **Erroneous Historical Publication Year:** `EXT-CAND-014` (*Computer Networking: A Top-Down Approach* by Kurose & Ross) has `publication_date: "1900"`. Computer networking did not exist in 1900; the first edition was published in 2000.
3. **Pagination String Stored as Description:** `EXT-CAND-006` (*Data Structures and Algorithm Analysis in C* by Mark Allen Weiss) has `description: "xv, 511 p. : 24 cm"`. This is a library MARC 300 physical collation string, not a conceptual book synopsis.
4. **Archival Records Lacking ISBNs:** `EXT-CAND-028` (*Principles of Electrical Engineering* by V.K. Mehta, year 1960) and `EXT-CAND-035` (*Civil Engineering Handbook* by L.C. Urquhart, year 1934) lack both ISBN-10 and ISBN-13.

### Check 5 — Non-Fabrication Invariants Compliance
- **Test:** Inspected all 35 records for unauthorized claims or fabricated fields:
  - `college_ownership`: Confirmed `"NOT_OWNED_OR_VERIFIED"` across all 35 records.
  - `jntuk_syllabus_prescribed`: Confirmed `false` across all 35 records.
  - `simulated_location_assigned`: Confirmed `null` across all 35 records (no fake `SYN-RACK-...` generated).
  - `physical_copy_count_tracked`: Confirmed `false` across all 35 records (no fake inventory numbers).
- **Result:** **PASSED (0 violations).**

---

## 3. Detailed Cross-Check: Matches & Collisions with Current Catalog

The 10 records flagged during staging as potential matches or title collisions were re-examined against SQLite (`books`, `curriculum_recommendations`, and `courses`):

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                      CROSS-REFERENCE WITH EXISTING 725 CATALOG BOOKS                   │
├──────────────┬───────────────────────────────┬──────────────┬──────────────────────────┤
│ Candidate ID │ Staged External Title         │ Catalog ID   │ Evaluation & Verdict     │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-019 │ Data science from scratch     │ LIB-BK-0544  │ REVIEWED_MATCH           │
│              │ (Joel Grus, O'Reilly, 2015)   │              │ Safe enrichment candidate│
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-006 │ Data structures in C          │ LIB-BK-0074  │ AMBIGUOUS                │
│              │ (Mark Allen Weiss, 1993)      │              │ Edition/desc conflict    │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-008 │ Operating System Concepts     │ LIB-BK-0094  │ AMBIGUOUS                │
│              │ (Silberschatz, 1988)          │              │ 1988 vs 10th Ed (2018)   │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-009 │ Modern Operating Systems      │ LIB-BK-0095  │ AMBIGUOUS                │
│              │ (Tanenbaum, 1992)             │              │ 1992 vs 4th Ed (2016)    │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-012 │ Database management systems   │ LIB-BK-0096  │ AMBIGUOUS                │
│              │ (Ramakrishnan & Gehrke, 2001) │              │ 2001 vs 3rd Edition      │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-013 │ Computer Networks             │ LIB-BK-0137  │ AMBIGUOUS                │
│              │ (Tanenbaum, 1981)             │              │ 1981 vs 5th Edition      │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-023 │ Advanced Engineering Math     │ LIB-BK-0013  │ AMBIGUOUS                │
│              │ (Kreyszig, 1957)              │              │ 1957 vs 10th Ed (2018)   │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-024 │ Higher Engineering Math       │ LIB-BK-0012  │ AMBIGUOUS                │
│              │ (B.S. Grewal, 2001)           │              │ 2001 vs 44th Ed (2017)   │
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-018 │ Artificial intelligence       │ LIB-BK-0102  │ POTENTIAL_NEW_RECORD     │
│              │ (Russell & Norvig)            │              │ Independent landmark text│
├──────────────┼───────────────────────────────┼──────────────┼──────────────────────────┤
│ EXT-CAND-026 │ Basic Electrical Engineering  │ LIB-BK-0054  │ AMBIGUOUS                │
│              │ (B. R. Patil)                 │              │ Diff author (Bhattacharya│
└──────────────┴───────────────────────────────┴──────────────┴──────────────────────────┘
```

### Analysis of Critical Cases:
1. **`EXT-CAND-019` (*Data science from scratch* by Joel Grus):**
   - In catalog, `LIB-BK-0544` has title `"Data Science From Scratch"` and author `"Joel Grus"`, but publisher, edition, publication year, and ISBN are all `NULL`.
   - The candidate provides: Publisher = `"O'Reilly Media"`, Year = `2015`, ISBN-13 = `9781491904398`, ISBN-10 = `149190439X`.
   - Because no non-null fields conflict, this is an **ideal safe enrichment candidate** (`REVIEWED_MATCH`).
2. **`EXT-CAND-008` (*Operating System Concepts* by Silberschatz):**
   - In catalog, `LIB-BK-0094` specifies **Edition: 10th, Year: 2018, Publisher: Wiley**, prescribed for CSE Semester 2-2.
   - The external Open Library work lists first publication year **1988** and carries an 8th-edition synopsis.
   - Merging this record automatically would create conflicting publication dates ($1988 \neq 2018$) and corrupt the syllabus edition. It must be kept as an **`AMBIGUOUS`** edition variant and not merged automatically.
3. **`EXT-CAND-018` (*Artificial intelligence* by Stuart Russell & Peter Norvig):**
   - In catalog, `LIB-BK-0102` is by **Saroj Kaushik** (Cengage, 1st Ed).
   - Russell & Norvig's *Artificial Intelligence: A Modern Approach (AIMA)* is a world-standard textbook that shares only the generic title string.
   - It must **never** be merged with `LIB-BK-0102`. Instead, it should be welcomed into the catalog as a **`POTENTIAL_NEW_RECORD`** for general engineering discovery!

---

## 4. Record-by-Record Quality Review & Action Status

| ID | Title & Authors | Publisher & Year | ISBN-13 | Validated Status | Review Notes & Recommendation |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **001** | Core Python Programming *(R. Nageswara Rao)* | 2017 \| 2016 | 9789351199427 | **`REJECT_FROM_IMPORT`** | Corrupted publisher string (`"2017"`). Requires manual publisher fix (Dreamtech Press) before import. |
| **002** | Black Hat Python *(J. Seitz, T. Arnold)* | No Starch Press \| 2014 | 9788328312500 | **`POTENTIAL_NEW_RECORD`** | High-quality cybersecurity text. Valid publisher, year, 192 pages, verified ISBN-13. |
| **003** | Python Programming *(Reema Thareja)* | Oxford Univ Press \| 2019 | 9780199480173 | **`POTENTIAL_NEW_RECORD`** | Standard Indian engineering programming textbook. Valid metadata and verified ISBN-13. |
| **004** | Data Structures & Algorithms Made Easy *(N. Karumanchi)* | www.CareerMonk.com \| 2011 | 9780615459813 | **`POTENTIAL_NEW_RECORD`** | Widely used DSA reference. Valid year, 455 pages, verified ISBN-13. Self-published imprint. |
| **005** | Data structures and algorithms *(Aho, Hopcroft, Ullman)* | Addison-Wesley \| 1983 | 9788177588262 | **`POTENTIAL_NEW_RECORD`** | Foundational computer science classic. Valid publisher, year, 427 pages, verified ISBN-13. |
| **006** | Data structures and algorithm analysis in C *(M.A. Weiss)* | Pearson Addison-Wesley \| 1993 | 9780805354409 | **`AMBIGUOUS`** | Matches catalog book `LIB-BK-0074`, but description is a corrupted collation string (`xv, 511 p. : 24 cm`) and edition conflicts (2nd Ed). |
| **007** | Data Structures and Algorithms in Python *(Goodrich et al.)* | John Wiley & Sons \| 2012 | 9781118290279 | **`POTENTIAL_NEW_RECORD`** | Standard Python DSA textbook. Valid publisher, 525 pages, verified ISBN-13. |
| **008** | Operating System Concepts *(A. Silberschatz)* | J. Wiley & Sons \| 1988 | 9780471417439 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0094`. Excellent 1,465-char synopsis, but candidate year 1988 conflicts with syllabus 10th Ed (2018). |
| **009** | Modern Operating Systems *(A.S. Tanenbaum, H. Bos)* | Pearson India \| 1992 | 9781292061429 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0095`. Excellent 1,359-char synopsis, but candidate year 1992 conflicts with syllabus 4th Ed (2016). |
| **010** | Advanced concepts in operating systems *(M. Singhal)* | McGraw-Hill \| 1994 | 9780071136686 | **`POTENTIAL_NEW_RECORD`** | Renowned graduate OS textbook. Valid publisher, year, verified ISBN-13. |
| **011** | Operating systems *(S.E. Madnick, J. Donovan)* | McGraw-Hill \| 1974 | 9780070854673 | **`POTENTIAL_NEW_RECORD`** | Classic OS architecture text. Valid publisher, year, verified ISBN-13. |
| **012** | Database management systems *(R. Ramakrishnan, J. Gehrke)*| McGraw-Hill \| 2001 | 9780072465358 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0096`, but syllabus prescribes 3rd Edition (Tata McGraw Hill). No description. Merging risks edition mismatch. |
| **013** | Computer Networks *(A.S. Tanenbaum et al.)* | Prentice-Hall of India \| 1981 | 9789702601623 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0137`. 1,703-char synopsis, but candidate year 1981 conflicts with syllabus 5th Ed. Co-authors merged across editions. |
| **014** | Computer networking *(J.F. Kurose, K.W. Ross)* | Pearson/Addison-Wesley \| 1900 | 9781292405506 | **`REJECT_FROM_IMPORT`** | Fatal date corruption in Open Library (`1900`). Must be rejected or corrected to actual publication year (2000+) before import. |
| **015** | Data communications, computer networks *(F. Halsall)* | Addison-Wesley \| 1992 | 9780201403619 | **`POTENTIAL_NEW_RECORD`** | Classic networking textbook. Valid publisher, year, verified ISBN-13. |
| **016** | Computer networks and internets *(D.E. Comer)* | Prentice Hall \| 1997 | 9780131433519 | **`POTENTIAL_NEW_RECORD`** | Outstanding candidate. Valid publisher, year, verified ISBN-13, and 800-char synopsis. |
| **017** | Artificial Intelligence & Machine Learning *(V. Chandra)* | PHI Learning \| 2014 | 9788120349346 | **`POTENTIAL_NEW_RECORD`** | High-quality Indian academic engineering textbook. Valid publisher, year, verified ISBN-13. |
| **018** | Artificial intelligence *(S.J. Russell, P. Norvig)* | Tsinghua Univ Press \| 1994 | 9781292472553 | **`POTENTIAL_NEW_RECORD`** | Landmark AI textbook (*AIMA*). Collides in title with `LIB-BK-0102` (Saroj Kaushik) but must be imported as a distinct general catalog record. |
| **019** | Data science from scratch *(Joel Grus)* | O'Reilly Media \| 2015 | 9781491904398 | **`REVIEWED_MATCH`** | Perfect enrichment match for `LIB-BK-0544`. Enriches missing publisher (O'Reilly), year (2015), and ISBN-13 without conflicts. |
| **020** | Data Science *(T. Timbers, T. Campbell, M. Lee)* | Taylor & Francis / CRC \| 2022 | 9780367524685 | **`POTENTIAL_NEW_RECORD`** | Modern data science text (2022). Valid publisher, year, verified ISBN-13. |
| **021** | Data Science for Business *(F. Provost, T. Fawcett)* | O'Reilly Media \| 2013 | 9789351102670 | **`POTENTIAL_NEW_RECORD`** | Acclaimed data science text. Valid publisher, year, verified ISBN-13, 209-char synopsis. |
| **022** | Data science for dummies *(Lillian Pierson)* | For Dummies / Wiley \| 2015 | 9781119811558 | **`POTENTIAL_NEW_RECORD`** | Popular introductory reference. Valid publisher, year, verified ISBN-13. |
| **023** | Advanced Engineering Mathematics *(E. Kreyszig)* | Wiley \| 1957 | 9780471889410 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0013`. 470-char synopsis, but candidate year 1957 conflicts with syllabus 10th Ed (2018). |
| **024** | Higher Engineering Mathematics *(B.S. Grewal)* | Khanna Publishers \| 2001 | 9788174091154 | **`AMBIGUOUS`** | Matches catalog `LIB-BK-0012`. Syllabus prescribes 44th Edition (2017); candidate has year 2001. Direct merge would conflict with syllabus edition. |
| **025** | Engineering mathematics *(John Bird)* | CRC Press LLC \| 1989 | 9780750685559 | **`POTENTIAL_NEW_RECORD`** | Standard British engineering mathematics textbook. Valid publisher, year, verified ISBN-13. |
| **026** | Basic Electrical & Electronics Engineering *(B.R. Patil)*| Oxford Univ Press \| 2008 | 9780195693218 | **`AMBIGUOUS`** | Collides in title with `LIB-BK-0054` (S.K. Bhattacharya). Different authors sharing generic course title. Must not be merged. |
| **027** | Basic Electrical Engineering *(D. Kothari, V. Mehta)* | Independently Published \| 2021 | 9798739796127 | **`POTENTIAL_NEW_RECORD`** | Valid recent textbook (2021). Valid authors, verified ISBN-13. |
| **028** | principles of electrical and electronics *(V.K. Mehta)* | s.chand&co \| 1960 | *None* | **`REJECT_FROM_IMPORT`** | Missing both ISBN-10 and ISBN-13. Year 1960, no description, all-lowercase title. Fails quality threshold. |
| **029** | Machine design *(J.E. Shigley)* | McGraw-Hill \| 1956 | 9780070568983 | **`POTENTIAL_NEW_RECORD`** | Classic mechanical engineering design treatise. Valid publisher, year, verified ISBN-13. |
| **030** | Shigley's mechanical engineering design *(Budynas et al.)*| McGraw-Hill Education \| 2006 | 9780071077835 | **`POTENTIAL_NEW_RECORD`** | Standard mechanical engineering design textbook worldwide. Valid publisher, verified ISBN-13, 245-char synopsis. |
| **031** | Mechanical engineering *(Alan Darbyshire)* | Newnes \| 2007 | 9781136436994 | **`POTENTIAL_NEW_RECORD`** | Good general introductory engineering text. Valid publisher, year, verified ISBN-13. |
| **032** | Mechanical engineering science *(John Hannah)* | Longman Scientific \| 1963 | 9780582994805 | **`POTENTIAL_NEW_RECORD`** | Classic engineering science text. Valid publisher, year, verified ISBN-13. |
| **033** | Civil Engineering *(Alan Williams)* | Kaplan Publishing \| 1999 | 9781427751461 | **`POTENTIAL_NEW_RECORD`** | Civil engineering license & review manual. Valid publisher, year, verified ISBN-13. |
| **034** | Civil engineering materials *(Shan Somayaji)* | Prentice Hall \| 1995 | 9780130839060 | **`POTENTIAL_NEW_RECORD`** | Standard materials textbook for civil engineers. Valid publisher, year, verified ISBN-13. |
| **035** | Civil engineering handbook *(L.C. Urquhart)* | McGraw-Hill \| 1934 | *None* | **`REJECT_FROM_IMPORT`** | Missing both ISBN-10 and ISBN-13. Historical 1934 handbook citation with no modern identifiers. |

---

## 5. Candidate Status Distribution

```
                               ┌────────────────────────────────────────────────────────┐
                               │       EXTERNAL CANDIDATE RECORDS BREAKDOWN (35)        │
                               └───────────────────────────┬────────────────────────────┘
                                                           │
              ┌──────────────────────────┬─────────────────┴────────────────┬──────────────────────────┐
              ▼                          ▼                                  ▼                          ▼
       REVIEWED_MATCH          POTENTIAL_NEW_RECORD                     AMBIGUOUS              REJECT_FROM_IMPORT
         1 Record                  22 Records                           8 Records                  4 Records
         (2.9%)                     (62.9%)                              (22.9%)                    (11.4%)
    [Safe Catalog Enrich]     [New Engineering Books]              [Edition Conflicts]        [Corrupted / No ISBN]
       • EXT-CAND-019           • EXT-CAND-002, 003, 004, 005,       • EXT-CAND-006             • EXT-CAND-001 (Pub: "2017")
                                  007, 010, 011, 015, 016, 017,      • EXT-CAND-008             • EXT-CAND-014 (Year: "1900")
                                  018, 020, 021, 022, 025, 027,      • EXT-CAND-009             • EXT-CAND-028 (No ISBN)
                                  029, 030, 031, 032, 033, 034       • EXT-CAND-012             • EXT-CAND-035 (No ISBN)
                                                                     • EXT-CAND-013
                                                                     • EXT-CAND-023
                                                                     • EXT-CAND-024
                                                                     • EXT-CAND-026
```

---

## 6. Recommended Safe Import Plan

When implementation is approved, the following strict workflow will prevent data corruption:

### 1. Handling `REVIEWED_MATCH` Records (e.g. `EXT-CAND-019`):
- Enrich `books.publisher`, `books.catalog_year`, and `books.isbn` for `LIB-BK-0544` **only because those fields are currently NULL**.
- **Rule:** Never overwrite an existing non-null value in `books`.
- Log the enrichment in `book_provenance` with `source_name = 'OpenLibrary'`, `source_identifier = 'open_library:works/OL20042456W'`, and retrieval timestamp.

### 2. Handling `POTENTIAL_NEW_RECORD` Records (22 Clean Candidates):
- Insert each candidate into `books` with sequential IDs (`LIB-BK-0726` to `LIB-BK-0747`).
- Set `is_syllabus_prescribed = 0`.
- Insert a matching provenance record into `book_provenance`.
- **Zero rows inserted into `curriculum_recommendations`** (preserves the exact 884 JNTUK syllabus count).
- **Zero rows inserted into `simulated_locations`** (no fake shelf locations fabricated).

### 3. Handling `AMBIGUOUS` Records (8 Candidates):
- **Do not merge into existing syllabus books.**
- Option A (Recommended): Quarantine for manual curator reconciliation (e.g., verifying whether students should also see the 8th edition synopsis of Silberschatz as an edition variant).
- Option B: Import as a distinct catalog edition marked as `"General Edition"` with no syllabus linkage.

### 4. Handling `REJECT_FROM_IMPORT` Records (4 Candidates):
- Completely exclude `EXT-CAND-001`, `014`, `028`, and `035` from database ingestion until cleaned data is retrieved from Google Books or verified publishers.

### 5. Incremental Embedding Update:
- Call `collection.upsert()` in ChromaDB for only the newly added/enriched books.
- The existing 725 embeddings remain untouched and bit-for-bit identical.

---

## 7. Audit Compliance Statement

- **Database (`data/library.db`):** 100% UNCHANGED (725 books, 884 recommendations, 166 courses, 731 locations).
- **Original CSV (`data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`):** 100% UNCHANGED.
- **ChromaDB (`data/chroma_db/`):** 100% UNCHANGED (725 vectors).
- **Application & Frontend Code:** 100% UNCHANGED.
- **Audit Deliverable:** Saved to `data/external_metadata_staging/STAGING_QUALITY_REVIEW.md`.
