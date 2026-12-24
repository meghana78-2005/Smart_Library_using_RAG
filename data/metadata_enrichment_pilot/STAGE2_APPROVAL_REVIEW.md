# Stage 2 Approval Review — 7 `VERIFIED_HIGH` Books (Review Only)

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Date:** 2026-12-23  
**Inputs Reviewed:** [`stage1_verified_17.json`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/stage1_verified_17.json), [`STAGE1_VERIFICATION_REPORT.md`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/STAGE1_VERIFICATION_REPORT.md), and live read-only SQLite rows (`data/library.db?mode=ro`)  
**Scope:** Pre-write approval review ONLY. **No database writes have been executed.**

> [!IMPORTANT]
> **Strict Safety Guarantees Verified:**
> - **NULL-only enrichment:** Only currently `NULL` columns (`catalog_edition`, `catalog_year`, `isbn`, `verification_url`) are proposed for filling. Every existing non-`NULL` `title`, `author`, `publisher`, `catalog_edition`, and `catalog_year` is preserved verbatim.
> - **Descriptions omitted:** `description` remains **`NULL`** for all 7 books (no verbatim publisher blurb verified).
> - **Zero protected asset modifications:** SQLite, CSV, ChromaDB, backend, frontend, and all source files are **100% unchanged**.

---

## 1. Executive Summary & Readiness Check

All Google grounding HTTP redirect URLs from Stage 1 were resolved to **canonical URLs** and cross-checked directly via live HTTP requests and the **Open Library Books API**.

| # | System ID | NULL Fields Proposed to Fill | ISBN-13 Checksum | Canonical Verification URL Ready? | Recommendation |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | `LIB-BK-0064` | `catalog_edition`, `isbn`, `verification_url` | `9780070240353` (**VALID**) | Yes (Open Library + BCE PDF) | **READY** |
| 2 | `LIB-BK-0026` | `catalog_edition`, `isbn`, `verification_url` | `9780750611824` (**VALID**) | Yes (**Elsevier** + Open Library) | **READY** *(note eBook vs. print ISBN below)* |
| 3 | `LIB-BK-0021` | `isbn`, `verification_url` *(edition stays `NULL`)* | `9780199452811` (**VALID**) | Yes (Open Library + Google Books) | **READY** |
| 4 | `LIB-BK-0030` | `catalog_year`, `isbn`, `verification_url` | `9780070707962` (**VALID**) | Yes (AbeBooks; *NOT* in Open Library) | **READY WITH NOTE** *(year `2011` from secondary source; `Palanisamy`/`Palanichamy` spelling variant)* |
| 5 | `LIB-BK-0050` | `catalog_edition`, `isbn`, `verification_url` | `9788177000207` (**VALID**) | Yes (FOSSEE IITB + Open Library) | **READY WITH NOTE** *(ISBN spans 2009–2017 printings; DB keeps `2013`)* |
| 6 | `LIB-BK-0060` | `catalog_edition`, `isbn`, `verification_url` | `9789380358963` (**VALID**) | Yes (**IIT Ropar Koha OPAC** + Open Library) | **READY WITH NOTE** *(reject invalid ISBN-10 `9380358963`; 53rd Ed. first released Oct 2014, DB keeps `2016`)* |
| 7 | `LIB-BK-0068` | `catalog_edition`, `catalog_year`, `isbn`, `verification_url` | `9788131729342` (**VALID**) | Yes (**Official Pearson India** + Open Library) | **READY (GOLD STANDARD)** |

**Proposed `catalog_verification_status` change:** Only on approved write, update `catalog_verification_status` from `syllabus_citation_not_individually_catalog_verified` to:
- `publisher_catalog_verified` for books verified directly on an official publisher page (`LIB-BK-0026`, `LIB-BK-0068`) — **or** keep a consistent label such as `external_catalog_verified` for the other 5 verified via Open Library / IIT OPAC / Google Books / AbeBooks so we never overstate a non-publisher page as publisher-verified. *(Recommended!)*

---

## 2. Detailed Record-by-Record Approval Sheets

### 1. `LIB-BK-0064` (`book_id = 64`) — *Schaum's Outline of Programming with C*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Schaum's Outline of Programming with C"`
  - `author`: `"Byron Gottfried"`
  - `publisher`: `"McGraw-Hill"`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `"1996"`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **`"2nd"`** *(matching existing DB edition style like `"4th"`, `"1st"`)*
  - `isbn`: **`"9780070240353"`** *(ISBN-10 `0070240353` also valid; single canonical ISBN-13 stored in `books.isbn`)*
  - `verification_url`: **`https://openlibrary.org/books/OL966348M/Schaum's_outline_of_theory_and_problems_of_programming_with_C`**
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - Open Library API (`OL966348M`, live verified JSON): confirms title *"Schaum's outline of theory and problems of programming with C"*, author `Byron S. Gottfried`, publisher `McGraw Hill`, date `1996`, ISBN-13 `9780070240353`.
  - Academic catalog PDF (`https://bcebakhtiyarpur.ac.in/wp-content/uploads/2020/03/file_5e74d760b4df9.pdf`, **HTTP 200**): confirms **2nd Edition**, 1996, `0-07-024035-3`.
  - Stage 1 redirect #2 (`shantibooks.in`): **HTTP 404** (expired redirect token — replaced by Open Library API above).
- **ISBN Checksum:** ISBN-10 `0070240353` = **PASS** (Mod-11) · ISBN-13 `9780070240353` = **PASS** (EAN-13).
- **Uncertainty / Conflict:** Direct `mheducation.com` product page was not returned. DB uses short title without *"Theory and Problems of"* and author without middle initial `"S."` — existing values preserved.

---

### 2. `LIB-BK-0026` (`book_id = 26`) — *Introduction to Colloids and Surface Chemistry*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Introduction to Colloids and Surface Chemistry"`
  - `author`: `"D. J. Shaw"`
  - `publisher`: `"Butterworth-Heinemann"`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `"1992"`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **`"4th"`**
  - `isbn`: **`"9780750611824"`** *(print paperback ISBN-13; see format note below)*
  - `verification_url`: **`https://shop.elsevier.com/books/introduction-to-colloid-and-surface-chemistry/shaw/978-0-08-050910-5`** *(official Elsevier page for the same 4th Ed. work)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **Official Elsevier page** (`https://shop.elsevier.com/books/introduction-to-colloid-and-surface-chemistry/shaw/978-0-08-050910-5`, **HTTP 200**): confirms title, Duncan J. Shaw, Butterworth-Heinemann/Elsevier, **4th Edition**, 1992. *(Note: Elsevier's product URL carries the **eBook ISBN `978-0-08-050910-5`**.)*
  - **Open Library API** (`https://openlibrary.org/books/OL1557557M/Introduction_to_colloid_and_surface_chemistry`, live verified JSON): confirms **print ISBN-13 `9780750611824`**, `Duncan J. Shaw`, `Butterworth-Heinemann`, `1992`.
  - Blackwell's redirect (`https://blackwells.co.uk/bookshop/product/Introduction-to-Colloid-and-Surface-Chemistry-by-Duncan-J-Shaw/9780750611824`): **HTTP 403** (bot-blocked).
- **ISBN Checksum:** ISBN-10 `0750611820` = **PASS** · ISBN-13 `9780750611824` = **PASS**.
- **Uncertainty / Conflict:** Minor singular/plural title variance (`"Colloids"` in DB vs. `"Colloid"` on Elsevier/Open Library). Note that Elsevier URL references eBook ISBN `978-0-08-050910-5` while proposed `books.isbn` stores print paperback `9780750611824` (same 4th Ed., 1992). Confirm you prefer storing print ISBN `9780750611824`.

---

### 3. `LIB-BK-0021` (`book_id = 21`) — *Engineering Physics*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Engineering Physics"`
  - `author`: `"D. K. Bhattacharya; Poonam Tandon"`
  - `publisher`: `"Oxford Press"`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `"2015"`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **Leave `NULL`** *(edition number was not explicitly confirmed in retrieved sources)*
  - `isbn`: **`"9780199452811"`** *(ISBN-10 `0199452814` also valid)*
  - `verification_url`: **`https://books.google.com/books/about/Engineering_Physics.html?id=AGHusgEACAAJ`** *(HTTP 200)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **Google Books** (`https://books.google.com/books/about/Engineering_Physics.html?id=AGHusgEACAAJ`, **HTTP 200**): confirms *Engineering Physics*, D. K. Bhattacharya & Poonam Tandon, OUP, 2015.
  - **Open Library API** (`https://openlibrary.org/books/OL28581799M/Engineering_Physics`, live verified JSON): confirms title, both authors, `Oxford University Press India`, `2015`, ISBN-13 `9780199452811`.
  - **SapnaOnline** (`https://www.sapnaonline.com/books/engineering-physics-d-k-0199452814-9780199452811`, **HTTP 200**): confirms both ISBN-10 and ISBN-13.
- **ISBN Checksum:** ISBN-10 `0199452814` = **PASS** · ISBN-13 `9780199452811` = **PASS**.
- **Uncertainty / Conflict:** Official `india.oup.com` page was not returned, and edition number is not explicitly stated — leaving `catalog_edition` as `NULL` prevents guessing.

---

### 4. `LIB-BK-0030` (`book_id = 30`) — *Basic Civil Engineering*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Basic Civil Engineering"`
  - `author`: `"M. S. Palanisamy"`
  - `publisher`: `"Tata McGraw Hill Publications (India) Pvt. Ltd."`
  - `catalog_edition`: `"4th"`
  - `catalog_year`: `NULL`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_year`: **`"2011"`** *(subject to note below)*
  - `isbn`: **`"9780070707962"`** *(ISBN-10 `0070707960` also valid)*
  - `verification_url`: **`https://www.abebooks.com/9780070707962/BASIC-CIVIL-ENGINEERING-M.S-Palanichamy-0070707960/plp`** *(HTTP 200)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **AbeBooks** (`https://www.abebooks.com/9780070707962/BASIC-CIVIL-ENGINEERING-M.S-Palanichamy-0070707960/plp`, **HTTP 200**): confirms *Basic Civil Engineering*, `M. S. Palanichamy`, ISBN-10 `0070707960`, ISBN-13 `9780070707962`.
  - **Open Library API:** `9780070707962` was **NOT found** in Open Library.
  - **CUTN redirect:** Returned **HTTP 404** (expired grounding redirect token).
- **ISBN Checksum:** ISBN-10 `0070707960` = **PASS** · ISBN-13 `9780070707962` = **PASS**.
- **Uncertainty / Conflict:**
  - Author spelling variant: DB has `M. S. Palanisamy`; catalog listings spell `M. S. Palanichamy` (existing DB value preserved).
  - Year `2011` was retrieved in Stage 1 from secondary listings (SlideShare/university syllabus) — **not independently confirmed** by Open Library or an official `mheducation.co.in` page. Approve `catalog_year = "2011"` only if acceptable, or leave `catalog_year` as `NULL` and enrich only `isbn` + `verification_url`.

---

### 5. `LIB-BK-0050` (`book_id = 50`) — *Power System Engineering*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Power System Engineering"`
  - `author`: `"P. V. Gupta; M. L. Soni; U. S. Bhatnagar; A. Chakrabarti"`
  - `publisher`: `"Dhanpat Rai & Co."`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `"2013"`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **`"2nd"`** *(now independently corroborated by `sterlingbookhouse.com` and `psgitech.ac.in` OPAC for ISBN `9788177000207`!)*
  - `isbn`: **`"9788177000207"`** *(ISBN-10 `8177000209` also valid)*
  - `verification_url`: **`https://tbc-python.fossee.in/book-details/850/`** *(HTTP 200 — IIT Bombay FOSSEE Textbook Companion)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **IIT Bombay FOSSEE TBC** (`https://tbc-python.fossee.in/book-details/850/`, **HTTP 200**): confirms *A Textbook on Power System Engineering*, all 4 authors, Dhanpat Rai & Co., ISBN-13 `9788177000207`.
  - **Open Library API** (`https://openlibrary.org/books/OL27292878M/A_Text_Book_on_Power_System_Engineering`, live verified JSON): confirms all 4 authors, `DHANPAT RAI AND COMPANY PRIVATE LIMITED`, ISBN-13 `9788177000207`, date `Aug 28, 2009`. *(Note: web page triggers bot verification in raw curl, API returns clean JSON.)*
  - **Additional search confirmation (`sterlingbookhouse.com`, `psgitech.ac.in`):** confirms **2nd Edition** under `9788177000207`, reprinted across 2010–2017.
- **ISBN Checksum:** ISBN-10 `8177000209` = **PASS** · ISBN-13 `9788177000207` = **PASS**.
- **Uncertainty / Conflict:** Open Library lists `2009`, while institutional catalogs list printings in `2010`, `2015`, and `2017`, and our DB has `2013` (a reprint year). Existing DB `catalog_year = "2013"` and author order are preserved untouched.

---

### 6. `LIB-BK-0060` (`book_id = 60`) — *Engineering Drawing*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Engineering Drawing"`
  - `author`: `"N. D. Bhatt"`
  - `publisher`: `"Charotar Publishing House"`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `"2016"`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **`"53rd"`**
  - `isbn`: **`"9789380358963"`** *(ISBN-13 only — **DO NOT** store invalid ISBN-10 `9380358963`)*
  - `verification_url`: **`https://opac.iitrpr.ac.in/cgi-bin/koha/opac-MARCdetail.pl?biblionumber=18684`** *(HTTP 200 — IIT Ropar Nalanda Library Koha MARC OPAC)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **IIT Ropar Koha Library OPAC** (`https://opac.iitrpr.ac.in/cgi-bin/koha/opac-MARCdetail.pl?biblionumber=18684`, **HTTP 200**): confirms *Engineering Drawing*, N. D. Bhatt, Charotar Publishing House Pvt. Ltd., `9789380358963`.
  - **Bookforest** (`https://bookforest.in/products/engineering-drawing-53rd-edition`, **HTTP 200**): confirms **53rd Edition** under `9789380358963`.
  - **Open Library API** (`https://openlibrary.org/books/OL40211366M/Engineering_Drawing`, live verified JSON): confirms `Bhatt`, `Charotar`, `Oct 23, 2014`, ISBN-13 `9789380358963`.
- **ISBN Checksum:** ISBN-10 `9380358963` = **FAIL (REJECTED)** · ISBN-13 `9789380358963` = **PASS**.
- **Uncertainty / Conflict:** Open Library lists the 53rd Edition release date as `Oct 23, 2014`, whereas DB lists `2016` (likely a 2016 reprint of the 53rd Edition). Existing DB `catalog_year = "2016"` is preserved untouched.

---

### 7. `LIB-BK-0068` (`book_id = 68`) — *Programming in C: A Practical Approach*
- **Existing DB Values (preserved untouched):**
  - `title`: `"Programming in C: A Practical Approach"`
  - `author`: `"Ajay Mittal"`
  - `publisher`: `"Pearson"`
  - `catalog_edition`: `NULL`
  - `catalog_year`: `NULL`
  - `isbn`: `NULL`
  - `description`: `NULL`
  - `verification_url`: `NULL`
- **Proposed Updates (NULL fields ONLY):**
  - `catalog_edition`: **`"1st"`**
  - `catalog_year`: **`"2010"`**
  - `isbn`: **`"9788131729342"`** *(ISBN-10 `8131729346` also valid)*
  - `verification_url`: **`https://www.pearsoned.co.in/prc/book/ajay-mittal-programming-c-practical-approach-1e-1/9788131729342`** *(HTTP 200 — Official Pearson Education India)*
  - `description`: *(remains `NULL`)*
- **Resolved Canonical Sources & Field Support:**
  - **Official Pearson Education India** (`https://www.pearsoned.co.in/prc/book/ajay-mittal-programming-c-practical-approach-1e-1/9788131729342`, **HTTP 200**): confirms title, Ajay Mittal, **1st Edition**, **2010**, `9788131729342`.
  - **Open Library API** (`https://openlibrary.org/books/OL53444280M/Programming_in_C`, live verified JSON): confirms `Programming in C`, `Ajay Mittal`, `Dorling Kindersley (India)` (Pearson India imprint), `2010`, `9788131729342`.
  - **SapnaOnline** (`https://www.sapnaonline.com/books/programming-c-practical-approach-ajay-mittal-8131729346-9788131729342`, **HTTP 200**): confirms both ISBN-10 and ISBN-13.
- **ISBN Checksum:** ISBN-10 `8131729346` = **PASS** · ISBN-13 `9788131729342` = **PASS**.
- **Uncertainty / Conflict:** None — exact match across official publisher, Open Library, and bookseller catalog.

---

## 3. Proposed Stage 2 Execution Details (ONLY If You Approve)

If approved, Stage 2 will:
1. Back up `data/library.db` to `backups/pre_stage2/library.db.bak` before any write.
2. Execute `UPDATE books SET ... COALESCE(...)` strictly for the approved books — filling **only `NULL` fields**, never modifying `title`, `author`, `publisher`, existing non-`NULL` edition/year, `description`, `curriculum_recommendations` (remains `884` rows), or `simulated_locations` (remains `731` rows).
3. Set `catalog_verification_status`:
   - `publisher_catalog_verified` for `LIB-BK-0026` (Elsevier) and `LIB-BK-0068` (Pearson India)
   - `external_catalog_verified` *(or keep unchanged — your preference)* for `LIB-BK-0064`, `0021`, `0030`, `0050`, `0060`
4. Run `PRAGMA foreign_key_check` and verify `books` = `725`, `curriculum_recommendations` = `884`, `courses` = `166`, `simulated_locations` = `731`.
5. **Do not rebuild ChromaDB** (optionally ask separately before Stage 3 vector upsert for just these 7 IDs).

---

## 4. Protected Assets Confirmation

- `data/library.db`: **Unchanged** (read-only access only).
- `data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`: **Unchanged**.
- `data/chroma_db/`: **Unchanged**.
- `src/` and `frontend/`: **Unchanged**.
- `data/external_metadata_staging/`: **Unchanged**.
- **Only created:** [`data/metadata_enrichment_pilot/STAGE2_APPROVAL_REVIEW.md`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/STAGE2_APPROVAL_REVIEW.md).

---

### Awaiting Your Explicit Approval
Please reply confirming:
1. Approve enriching **all 7 books** above (and confirm `LIB-BK-0030` `catalog_year = "2011"` — include it or leave `NULL`?), **and**
2. Status label preference for the 5 non-publisher-page books (`external_catalog_verified` vs. keeping `syllabus_citation_not_individually_catalog_verified`).
