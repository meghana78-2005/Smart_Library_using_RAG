# External Book Metadata Staging Preview Audit Report

**Generated:** 2026-10-23T14:16:33.696256+00:00  
**Status:** Staging Preview Only (No DB Modification)  
**Total Candidates Staged:** 35 (Ceiling: 45)

---

## 1. API Availability & Execution Audit

- **Primary Source Attempted:** Google Books API (`https://www.googleapis.com/books/v1/volumes`)
  - **Status:** HTTP 429 Too Many Requests (shared consumer quota exceeded for unauthenticated queries).
  - **Reason:** Public Google Books API volume search shares a global unauthenticated IP/consumer pool (`project_number:624717413613`), which is exhausted.
- **Secondary Source Authorized & Used:** Open Library API (`https://openlibrary.org/search.json` and `/works/*.json`)
  - **Status:** 200 OK across all topics with 1.2s polite delay.
  - **Result:** Successfully retrieved authentic, real-world bibliographic metadata and descriptions.

---

## 2. Candidate Ingestion Summary by Subject

| Search Subject Topic | Candidates Staged |
| :--- | :---: |
| Python Programming | 3 |
| Data Structures and Algorithms | 4 |
| Operating Systems | 4 |
| Database Management Systems | 1 |
| Computer Networks | 4 |
| Artificial Intelligence and Machine Learning | 2 |
| Data Science | 4 |
| Engineering Mathematics | 3 |
| Electrical and Electronics Engineering | 3 |
| Mechanical Engineering | 4 |
| Civil Engineering | 3 |

---

## 3. Metadata Completeness & Missing Field Statistics

Out of 35 candidate records:

| Field Name | Populated Count | Missing (NULL) Count | % Missing | Policy |
| :--- | :---: | :---: | :---: | :--- |
| **Title** | 35 | 0 | 0.0% | Mandatory |
| **Authors** | 35 | 0 | 0.0% | Preserved as NULL |
| **Publisher** | 35 | 0 | 0.0% | Preserved as NULL |
| **Publication Date/Year** | 35 | 0 | 0.0% | Preserved as NULL |
| **ISBN-13** | 33 | 2 | 5.7% | Cleaned & preserved |
| **ISBN-10** | 32 | 3 | 8.6% | Cleaned & preserved |
| **No ISBN (Either 10 or 13)** | 33 | 2 | 5.7% | NULL |
| **Description / Synopsis** | 9 | 26 | 74.3% | Populated from works API |
| **Page Count** | 28 | 7 | 20.0% | Preserved as NULL |

---

## 4. Comparison with Existing 725 Catalog Books

- **Total Catalog Books Compared:** 725
- **Exact ISBN Matches:** 0
- **Potential Title & Author Matches:** 8 (Flagged for manual edition/year review)
- **Ambiguous Title Collisions:** 2 (Shared title but different/missing author; kept distinct)
- **New General Engineering Candidates:** 25 (No match in syllabus catalog; expands general collection)

### Detailed Matches Breakdown:

#### A. Exact ISBN Matches (0)
*(None found in this sample batch — consistent with only 8 catalog books currently having ISBNs)*

#### B. Potential Title & Author Matches (8)
- **[EXT-CAND-006]** "Data structures and algorithm analysis in C" by ['Mark Allen Weiss'] -> Matches Catalog Book `LIB-BK-0074` (Title and author match catalog book LIB-BK-0074. Flagged for manual edition/year review.)
- **[EXT-CAND-008]** "Operating System Concepts" by ['Abraham Silberschatz'] -> Matches Catalog Book `LIB-BK-0094` (Title and author match catalog book LIB-BK-0094. Flagged for manual edition/year review.)
- **[EXT-CAND-009]** "Modern Operating Systems" by ['Andrew S. Tanenbaum', 'Herbert Bos'] -> Matches Catalog Book `LIB-BK-0095` (Title and author match catalog book LIB-BK-0095. Flagged for manual edition/year review.)
- **[EXT-CAND-012]** "Database management systems" by ['Raghu Ramakrishnan', 'Johannes Gehrke'] -> Matches Catalog Book `LIB-BK-0096` (Title and author match catalog book LIB-BK-0096. Flagged for manual edition/year review.)
- **[EXT-CAND-013]** "Computer Networks" by ['Andrew S. Tanenbaum', 'John David Wetherall', 'David J. Wetherall', 'Nickolas Feamster', 'David Wetherall', 'James F. Kurose', 'Keith W. Ross'] -> Matches Catalog Book `LIB-BK-0137` (Title and author match catalog book LIB-BK-0137. Flagged for manual edition/year review.)
- **[EXT-CAND-019]** "Data science from scratch" by ['Joel Grus'] -> Matches Catalog Book `LIB-BK-0544` (Title and author match catalog book LIB-BK-0544. Flagged for manual edition/year review.)
- **[EXT-CAND-023]** "Advanced Engineering Mathematics" by ['Erwin Kreyszig'] -> Matches Catalog Book `LIB-BK-0013` (Title and author match catalog book LIB-BK-0013. Flagged for manual edition/year review.)
- **[EXT-CAND-024]** "Higher Engineering Mathematics" by ['B.S. Grewal'] -> Matches Catalog Book `LIB-BK-0012` (Title and author match catalog book LIB-BK-0012. Flagged for manual edition/year review.)

#### C. Ambiguous Title Collisions (2)
- **[EXT-CAND-018]** "Artificial intelligence" -> Collides with Catalog Book `LIB-BK-0102` (Shares title with catalog book LIB-BK-0102, but author differs or is missing. Distinct work.)
- **[EXT-CAND-026]** "Basic Electrical and Electronics Engineering" -> Collides with Catalog Book `LIB-BK-0054` (Shares title with catalog book LIB-BK-0054, but author differs or is missing. Distinct work.)

#### D. Sample New General Engineering Candidates (25)
- **[EXT-CAND-001]** "Core Python Programming" by R. Nageswara Rao (Python Programming) — *No description*
- **[EXT-CAND-002]** "Black Hat Python" by Justin Seitz, Tim Arnold (Python Programming) — *No description*
- **[EXT-CAND-003]** "Python Programming" by Reema Thareja (Python Programming) — *No description*
- **[EXT-CAND-004]** "Data Structures and Algorithms Made Easy" by Narasimha Karumanchi (Data Structures and Algorithms) — *No description*
- **[EXT-CAND-005]** "Data structures and algorithms" by Alfred V. Aho, John E. Hopcroft, Jeffrey D. Ullman (Data Structures and Algorithms) — *No description*
- **[EXT-CAND-007]** "Data Structures and Algorithms in Python" by Michael T. Goodrich, Roberto Tamassia, Michael H Goldwasser (Data Structures and Algorithms) — *No description*
- **[EXT-CAND-010]** "Advanced concepts in operating systems" by Mukesh Singhal (Operating Systems) — *No description*
- **[EXT-CAND-011]** "Operating systems" by Stuart E. Madnick, John Donovan (Operating Systems) — *No description*
- **[EXT-CAND-014]** "Computer networking" by James F. Kurose, Keith W. Ross (Computer Networks) — *No description*
- **[EXT-CAND-015]** "Data communications, computer networks, and open systems" by Fred Halsall (Computer Networks) — *No description*

---

## 5. Non-Destructive Integrity Statement

- **SQLite Database (`data/library.db`):** 100% UNTOUCHED (0 records inserted/updated).
- **Original CSV (`data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`):** 100% UNTOUCHED.
- **ChromaDB (`data/chroma_db/`):** 100% UNTOUCHED (725 vectors preserved).
- **Frontend & Backend Routes:** 100% UNTOUCHED.
