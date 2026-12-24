# Stage 1: External Bibliographic Verification Report (17-Book Pilot)

**Project:** AI-Powered Smart Library Management System with a RAG-Based Conversational Assistant  
**Date:** 2026-12-23  
**Scope:** External bibliographic verification ONLY (read-only staging)  
**Staging Data File:** [`data/metadata_enrichment_pilot/stage1_verified_17.json`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/stage1_verified_17.json)

> [!IMPORTANT]
> **No protected assets were modified.** SQLite (`data/library.db`), the original CSV, ChromaDB (`data/chroma_db/`), and all application source code remain 100% unchanged. Existing database values are preserved verbatim.

---

## 1. Summary & Verification Breakdown

| Status | Count | Books |
| :--- | :---: | :--- |
| **`VERIFIED_HIGH`** | **7** | `LIB-BK-0064`, `LIB-BK-0026`, `LIB-BK-0021`, `LIB-BK-0030`, `LIB-BK-0050`, `LIB-BK-0060`, `LIB-BK-0068` |
| **`PARTIALLY_VERIFIED_NEEDS_REVIEW`** | **10** | `LIB-BK-0067`, `LIB-BK-0036`, `LIB-BK-0037`, `LIB-BK-0038`, `LIB-BK-0055`, `LIB-BK-0039`, `LIB-BK-0040`, `LIB-BK-0042`, `LIB-BK-0003`, `LIB-BK-0005` |
| **`UNVERIFIED`** | **0** | *(None completely unidentifiable, though several individual fields are marked `Unverified` below)* |

> **Important Source URL Note:** Web search results return Google grounding HTTP redirect URLs (`vertexaisearch.cloud.google.com/grounding-api-redirect/...`). All exact redirect URLs are preserved in [`stage1_verified_17.json`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/stage1_verified_17.json) alongside their target domains (`elsevier.com`, `pearsoned.co.in`, `cengage.co.in`, `penguin.co.in`, etc.). Before any Stage 2 DB write, resolve each redirect to its canonical publisher/catalog URL — no URL was invented or guessed.

> **Description Policy:** Authoritative verbatim publisher blurbs were not directly scraped from product pages in this search pass, so **`description` is marked `Unverified` (`null`) for all 17 books**. No descriptions were invented or paraphrased into DB fields.

---

## 2. Critical Data Quality Catches

1. **Two Invalid ISBN Checksums Rejected:**
   - `LIB-BK-0060` (*Engineering Drawing*, N. D. Bhatt): One listing gave `9380358963` as ISBN-10 — **FAILED Mod-11 checksum** (only `9789380358963` ISBN-13 is VALID). Rejected the invalid ISBN-10.
   - `LIB-BK-0005` (*Word Power Made Easy*, Norman Lewis): A search snippet cited `9781101873852` as an Anchor print ISBN — **FAILED EAN-13 checksum**. Rejected completely. Only `9780307817495` (2014 Anchor eBook) passed checksum validation.
2. **Author Spelling Differences vs. Existing DB (Preserve DB Until Approved):**
   - `LIB-BK-0038`: DB says `Jonathan Wicker`; verified spelling is **`Jonathan Wickert`**.
   - `LIB-BK-0030` & `LIB-BK-0039`: DB says `M. S. Palanisamy`; publisher/catalog listings spell **`M. S. Palanichamy`**.
3. **Edition / Year Conflicts & Multi-Edition Ambiguities:**
   - `LIB-BK-0067`: DB says edition `3rd`; the JNTU-adapted Indian edition with E. V. Prasad (`9788131514412`, 2011) is listed as **1st Edition** (adapted from the 3rd US Ed. of *Computer Science: A Structured Programming Approach Using C*).
   - `LIB-BK-0055`: DB says year `2021`; Pearson India's **11th Edition** (`9789332542600`) was released in **2015** (reprinted later, no distinct 2021 authored edition).
   - `LIB-BK-0039`: 2nd Edition (`9789355329547`) was published in **2024**, which *post-dates* the JNTUK R23 (2023) syllabus. The 1st Edition (`9789387572317`, 2018) is the pre-R23 candidate.
   - `LIB-BK-0036`, `0037`, `0038`, `0040`, `0042`: Syllabus leaves both edition and year `NULL`, and multiple editions exist — exact prescribed edition/ISBN is marked **`Unverified`**.

---

## 3. Book-by-Book Verification Table (All 17 Books)

| # | System ID | Existing DB (Title / Author / Pub / Ed / Yr) | Proposed Verified Metadata (NULL-fill candidates) | Validated ISBN-13 | Primary Source Domain(s) | Status | Key Notes / Conflicts |
| :-: | :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| 1 | `LIB-BK-0064` | *Schaum's Outline of Programming with C* / Byron Gottfried / McGraw-Hill / `NULL` / `1996` | Ed: **2nd Edition** · Yr: `1996` · ISBN-10: `0070240353` · Full title adds *"Theory and Problems of"* | `9780070240353` *(Valid)* | `bcebakhtiyarpur.ac.in`, `shantibooks.in` | **`VERIFIED_HIGH`** | Exact year/pub match; no direct `mheducation.com` page returned. |
| 2 | `LIB-BK-0026` | *Introduction to Colloids and Surface Chemistry* / D. J. Shaw / Butterworth-Heinemann / `NULL` / `1992` | Ed: **4th Edition** · Yr: `1992` · ISBN-10: `0750611820` · Title singular *"Colloid"* | `9780750611824` *(Valid)* | **`elsevier.com`**, `blackwells.co.uk` | **`VERIFIED_HIGH`** | Official Elsevier page confirms 4th Ed., 1992. Minor `Colloids`/`Colloid` variance. |
| 3 | `LIB-BK-0067` | *C Programming: A Problem-Solving Approach* / Forouzan; Gilberg; Prasad / Cengage / `3rd` / `NULL` | Ed: 1st Indian Adapted (for JNTU, from 3rd US Ed.) · Yr: `2011` · Author: E. V. Prasad | `9788131514412` *(Valid)* | **`cengage.co.in`**, **`cengage.com`**, `sapnaonline.com` | **`PARTIALLY_VERIFIED`** | **Conflict:** DB says `3rd`; JNTU edition `9788131514412` is 1st Indian adapted edition. |
| 4 | `LIB-BK-0036` | *Internal Combustion Engines* / V. Ganesan / Tata McGraw Hill India / `NULL` / `NULL` | Pub: McGraw Hill Education (India) · Ed/Yr/ISBN: **Unverified** (4th Ed. 2012 candidate) | *(Candidate: `9781259006197`)* | `sapnaonline.com`, `vit.ac.in` | **`PARTIALLY_VERIFIED`** | Multiple editions (2nd, 3rd, 4th 2012); syllabus omits edition/year. |
| 5 | `LIB-BK-0037` | *A Textbook of Theory of Machines* / S. S. Rattan / Tata McGraw Hill India / `NULL` / `NULL` | Pub: McGraw Hill Education (India) · Ed/Yr/ISBN: **Unverified** (4th Ed. 2019 vs. 3rd Ed.) | *(Candidates: `9789353166281`, `9780070144774`)* | `sapnaonline.com`, `pragationline.com`, `testbook.com` | **`PARTIALLY_VERIFIED`** | Multiple editions exist; syllabus omits edition/year. |
| 6 | `LIB-BK-0038` | *An Introduction to Mechanical Engineering* / Jonathan Wicker; Kemper Lewis / Cengage India / `NULL` / `NULL` | Author: **`Jonathan Wickert`** · Ed/Yr/ISBN: **Unverified** (Enhanced 4th SI Ed. 2021 candidate) | *(Candidate: `9789353507473`)* | `abebooks.com`, `meripustak.com`, `srmap.edu.in` | **`PARTIALLY_VERIFIED`** | **Spelling fix needed:** `Wicker` → `Wickert`. Multiple editions (3rd vs. 4th SI) circulate. |
| 7 | `LIB-BK-0021` | *Engineering Physics* / D. K. Bhattacharya; Poonam Tandon / Oxford Press / `NULL` / `2015` | Pub: Oxford University Press · Yr: `2015` · ISBN-10: `0199452814` · Ed: **Unverified** | `9780199452811` *(Valid)* | `google.com`, `sapnaonline.com` | **`VERIFIED_HIGH`** | Exact match on title, authors, OUP, 2015, ISBN. Edition number not stated in retrieved listings. |
| 8 | `LIB-BK-0030` | *Basic Civil Engineering* / M. S. Palanisamy / Tata McGraw Hill India / `4th` / `NULL` | Author: **`M. S. Palanichamy`** · Ed: `4th Edition` · Yr: **`2011`** · ISBN-10: `0070707960` | `9780070707962` *(Valid)* | `cutn.ac.in`, `abebooks.com` | **`VERIFIED_HIGH`** | 4th Ed./2011/ISBN match cleanly. Note spelling variant `Palanisamy` vs. `Palanichamy`. |
| 9 | `LIB-BK-0050` | *Power System Engineering* / Gupta; Soni; Bhatnagar; Chakrabarti / Dhanpat Rai & Co. / `NULL` / `2013` | Title: *A Textbook on Power System Engineering* · Ed: **2nd Edition** *(secondary source)* · Yr: `2013` | `9788177000207` *(Valid)* | `fossee.in`, `openlibrary.org`, `cst.edu.bt` | **`VERIFIED_HIGH`** | Authors/pub/2013/ISBN match (author order differs). Double-check 2nd Ed. label before writing. |
| 10 | `LIB-BK-0055` | *Electronic Devices & Circuit Theory* / R. L. Boylestad; Louis Nashelsky / Pearson Education / `NULL` / `2021` | Ed: **11th Edition** · Yr: **Unverified** (DB `2021` vs. India release `2015`, reprinted later) | *(Candidate: `9789332542600`)* | **`pearsoned.co.in`**, `google.com` | **`PARTIALLY_VERIFIED`** | **Conflict:** No distinct 2021 authored edition; US 11th Ed. (`9780132622264`) also exists. |
| 11 | `LIB-BK-0060` | *Engineering Drawing* / N. D. Bhatt / Charotar Publishing House / `NULL` / `2016` | Ed: **53rd Edition** · Yr: `2016` · **ISBN-10 omitted** (listed `9380358963` failed checksum) | `9789380358963` *(Valid)* | `iitrpr.ac.in`, `bookforest.in` | **`VERIFIED_HIGH`** | Exact match on 53rd Ed., 2016, ISBN-13. Do **not** store invalid ISBN-10 `9380358963`. |
| 12 | `LIB-BK-0068` | *Programming in C: A Practical Approach* / Ajay Mittal / Pearson / `NULL` / `NULL` | Ed: **1st Edition** · Yr: **`2010`** · ISBN-10: `8131729346` · Pub: Pearson Education India | `9788131729342` *(Valid)* | **`pearsoned.co.in`**, `sapnaonline.com` | **`VERIFIED_HIGH`** | Official Pearson Education India page confirms 1st Ed., 2010, valid ISBN-10/13. |
| 13 | `LIB-BK-0039` | *Basic Civil and Mechanical Engineering* / G. Shanmugam; M. S. Palanisamy / Tata McGraw Hill India / `NULL` / `NULL` | Author: **`M. S. Palanichamy`** · Ed/Yr/ISBN: **Unverified** (1st Ed. 2018 vs. 2nd Ed. 2024) | *(1st Ed. candidate: `9789387572317`)* | `sapnaonline.com`, `slideshare.net`, `srmap.edu.in` | **`PARTIALLY_VERIFIED`** | 2nd Ed. (`2024`, `9789355329547`) post-dates R23 (2023). Confirm 1st Ed. 2018 before enrichment. |
| 14 | `LIB-BK-0040` | *Thermal Engineering* / Mahesh M. Rathore / Tata McGraw Hill India / `NULL` / `NULL` | Ed/Yr/ISBN: **Unverified** (single-vol `2010` vs. Vol. 1 listing) | *(Candidate: `9780070681132`)* | `sapnaonline.com`, `bookchor.com`, `meripustak.com` | **`PARTIALLY_VERIFIED`** | Confirm single-volume (`9780070681132`) vs. Vol. 1 (`9789353160838`). |
| 15 | `LIB-BK-0042` | *Robotics, Volume I* / Appuu Kuttan K. K. / I. K. International / `NULL` / `NULL` | Title: standalone *Robotics* · Ed/Yr/ISBN: **Unverified** (2012 vs. 2019 edition) | *(Candidates: `9788189866389`, `9789389583281`)* | `sapnaonline.com`, `vit.ac.in`, `trident.ac.in` | **`PARTIALLY_VERIFIED`** | Published without `"Volume I"`; two distinct editions exist (2012 vs. 2019). |
| 16 | `LIB-BK-0003` | *Academic Writing: A Handbook for International Students* / Stephen Bailey / Routledge / `NULL` / `2014` | Ed: **4th Edition** · Yr: `2014` (`2014`/`2015` region-dependent) · Format ISBN to choose | `9781138778504` *(pb, Valid)* | `abebooks.com`, `google.co.ls` | **`PARTIALLY_VERIFIED`** | 4th Ed. matches 2014. Choose format ISBN (pb `9781138778504`, hb `9781138778498`, eb `9781315768960`). |
| 17 | `LIB-BK-0005` | *Word Power Made Easy* / Norman Lewis / Anchor / `NULL` / `2014` | Ed: 2014 Anchor eBook verified · **Print ISBN rejected (checksum failed)** | `9780307817495` *(eb, Valid)* | **`penguin.co.in`**, `toprankers.net.in` | **`PARTIALLY_VERIFIED`** | Rejected invalid `9781101873852`. Confirm eBook vs. print edition before Stage 2. |

---

## 4. Recommended Stage 2 Options (Waiting for Your Approval)

No changes have been applied. Please confirm which option you approve for **Stage 2**:

- **Option A (Safest — Recommended):** Enrich **only the 7 `VERIFIED_HIGH` books** (`LIB-BK-0064`, `0026`, `0021`, `0030`, `0050`, `0060`, `0068`) — filling only `NULL` fields (`catalog_edition`, `catalog_year`, `isbn`, and resolved `verification_url`), preserving all existing non-`NULL` title/author/publisher fields and leaving `description` `NULL`.
- **Option B:** Resolve the 10 `PARTIALLY_VERIFIED_NEEDS_REVIEW` conflicts first (e.g., decide on `LIB-BK-0003` paperback ISBN, `LIB-BK-0038` `Wickert` spelling, `LIB-BK-0055` 11th Ed. Pearson India, and `LIB-BK-0067` edition note), then run Stage 2 on the expanded approved set.
- **Option C:** Stop here for the demo and keep the current 725-book database untouched.

---

## 5. Protected Assets Confirmation

- `data/library.db`: **Unchanged** (read-only access only).
- `data/jntuk_r23_engineering_books_all_v3_with_synthetic_library_locations.csv`: **Unchanged**.
- `data/chroma_db/`: **Unchanged**.
- `src/` and `frontend/`: **Unchanged**.
- `data/external_metadata_staging/`: **Unchanged**.
- **Only created:** [`data/metadata_enrichment_pilot/stage1_verified_17.json`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/stage1_verified_17.json) and [`data/metadata_enrichment_pilot/STAGE1_VERIFICATION_REPORT.md`](file:///c:/Users/megha/OneDrive/Desktop/final_year_lib_pro/data/metadata_enrichment_pilot/STAGE1_VERIFICATION_REPORT.md).
