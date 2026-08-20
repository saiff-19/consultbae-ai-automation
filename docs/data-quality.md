# Data Quality Report

Based on an inspection of the three provided CSV datasets (`source1_naukri_applicants.csv`, `source2_gig_workers.csv`, `source3_cbnexus_contacts.csv`), we identified several data-quality issues that needed to be handled during the ingestion pipeline.

---

## 1. Phone Number Inconsistencies
**Problem**: Phone numbers were formatted inconsistently across all datasets.
**Example**: `+919000000254`, `09000000287`, `9000000237`, `+91-9000000131`.
**Impact**: If not normalized, identical individuals would fail to match during entity resolution, creating duplicate records.
**Handling**: All non-numeric characters (like `+`, `-`, spaces) are stripped. The leading `0` or `91` country code prefix is normalized/stripped so that all numbers conform to a 10-digit standard where applicable.
**Reason**: This ensures deterministic matching on phone numbers works reliably.

---

## 2. Empty Rows
**Problem**: Completely empty rows existed in the data.
**Example**: `source2_gig_workers.csv` contains an empty row: `,,,,,`
**Impact**: It can cause null pointer exceptions or insert garbage data into the canonical database.
**Handling**: Pandas `dropna(how='all')` is used to skip entirely empty rows during ingestion.
**Reason**: Empty rows provide zero value and should be ignored early in the pipeline.

---

## 3. Name Formatting Inconsistencies
**Problem**: The capitalization and casing of names varied significantly.
**Example**: `Tanvi Gupta` vs `VARUN.SAXENA21@EXAMPLE.IN` (which isn't a name) vs `RAHUL MALHOTRA` vs `Isha Chopra`.
**Impact**: String matching would fail due to case sensitivity.
**Handling**: All names are stripped of leading/trailing whitespace and converted to lower-case. Multiple spaces are collapsed to a single space.
**Reason**: Lowercase string matching handles human entry error better.

---

## 4. Shifted / Corrupted Data Rows
**Problem**: Some rows were manually shifted or corrupted.
**Example**: In `source2_gig_workers.csv`, row 20 is shifted: `"react, javascript, mysql",ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG,Isha Chopra,1406/hr,Pune,active` (Skills listed under email).
**Impact**: Trying to parse email or name from this row would result in corrupted entity records.
**Handling**: We validate the email field using a simple regex pattern. If an email doesn't look like an email, we flag the record or extract the email defensively.
**Reason**: Strict schema validation ensures we do not pollute canonical entity fields.

---

## 5. Embedded Header Rows
**Problem**: A file contained its header repeated in the middle of the dataset.
**Example**: `source3_cbnexus_contacts.csv` has `Name,Phone Number,City,Verified,Projects Completed` on row 16.
**Impact**: The system would try to create a person named "Name" with the phone number "Phone Number".
**Handling**: The ingestion script checks if a row's values exactly match the header names, or filters out rows where phone == 'Phone Number'.
**Reason**: Prevents invalid records from polluting the canonical persons table.

---

## 6. Email Casing
**Problem**: Email addresses were sometimes in uppercase.
**Example**: `ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG`
**Impact**: String match failure.
**Handling**: Convert to lowercase and strip whitespace.
**Reason**: Emails are case-insensitive by spec, so normalizing to lowercase is standard practice.
