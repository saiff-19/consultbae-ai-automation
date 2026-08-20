# ConsultBae — AI Automation Engineering Task

## Role

You are a software engineer completing a take-home assignment for ConsultBae.

Your goal is to build a **working end-to-end system**, not a polished production product. Prioritize:

1. Correctness
2. Sensible engineering decisions
3. Robust handling of messy data
4. Clear architecture
5. Working automation
6. A realistic development/commit history
7. The ability to explain every important decision

The expected effort is approximately **10–14 focused hours**.

Do not over-engineer the solution. Ship a complete, understandable implementation.

---

# 1. Overall Problem

ConsultBae operates multiple products and internal systems, each with separate databases.

You have been given **three CSV files from different systems** containing overlapping people and intentionally messy/inconsistent data.

Build a small system that:

* Ingests all three CSV files
* Cleans and normalizes the data
* Identifies the same person across different datasets
* Stores each real person as a single database record
* Provides an automation using a no-code/low-code platform
* Provides a web application for collecting worker audio
* Extracts technical audio metadata automatically
* Stores audio submissions and metadata in the database
* Provides a view for reviewing submitted recordings
* Documents every important data-quality issue discovered

The final implementation should work end-to-end.

---

# 2. Technology Constraints

Choose technologies that allow you to finish the assignment reliably within the available time.

Recommended baseline:

### Backend

* Python
* FastAPI or Flask

### Database

* SQLite for simplicity

Use SQLAlchemy or another lightweight ORM if useful.

### Data processing

* Python
* pandas
* standard-library utilities where practical

### Audio processing

Use an appropriate audio/media library or system utility such as:

* FFmpeg
* pydub
* librosa
* soundfile

Choose the simplest reliable approach.

### Frontend

Use whichever option allows the fastest reliable implementation:

* Plain HTML/CSS/JavaScript
* React
* Streamlit

Do not spend excessive time on UI polish.

### Automation

Use:

* n8n
* Make
* Zapier

Prefer **n8n** if practical.

The automation must genuinely use the no-code/low-code platform. A pure Python implementation does not satisfy this requirement.

---

# 3. Repository Structure

Create a clean repository structure similar to:

```text
consultbae-ai-automation/
│
├── data/
│   ├── raw/
│   │   ├── file1.csv
│   │   ├── file2.csv
│   │   └── file3.csv
│   └── processed/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── routes/
│   ├── services/
│   │   ├── matching.py
│   │   ├── ingestion.py
│   │   └── audio.py
│   └── templates/
│
├── scripts/
│   ├── ingest.py
│   ├── inspect_data.py
│   └── seed.py
│
├── audio/
│   └── uploads/
│
├── automation/
│   └── n8n-workflow.json
│
├── docs/
│   └── data-quality.md
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Adjust the structure if another organization is more appropriate.

Do not create unnecessary abstractions merely to make the repository look sophisticated.

---

# 4. Task 1 — Data Ingestion and Entity Resolution

## Objective

Build one clean database containing the people represented across all three CSV files.

The critical requirement is:

> If the same person appears in multiple CSV files, they must become ONE person in the final database.

There is deliberately no universal ID shared across every source.

Therefore, implement a sensible **entity-resolution / record-linking strategy**.

---

## 4.1 Inspect the raw data first

Before writing the final ingestion pipeline:

1. Inspect all three CSV files.
2. Identify their schemas.
3. Compare column names.
4. Identify fields that can potentially identify a person.
5. Identify inconsistent formatting.
6. Identify missing values.
7. Identify duplicates.
8. Identify conflicting values.
9. Record every important issue.

Do not blindly assume that similarly named columns contain clean values.

---

# 5. Normalization

Create explicit normalization functions for fields used during matching.

Examples:

### Name

Normalize:

* lowercase
* leading/trailing whitespace
* repeated spaces
* punctuation
* potentially reversed name ordering where justified

Example:

```text
" John  Smith "
"john smith"
"JOHN SMITH"
```

should normalize consistently.

Do not blindly remove information that could create false matches.

---

### Phone

Normalize phone numbers by:

* removing spaces
* removing punctuation
* handling country-code formatting where appropriate

For example:

```text
+91 98765 43210
+919876543210
09876543210
```

may represent the same number depending on the dataset/context.

Document the assumptions.

---

### Email

Normalize:

* lowercase
* surrounding whitespace
* obvious formatting inconsistencies

Do not invent missing email addresses.

---

# 6. Entity Matching Strategy

Implement a deterministic matching strategy before considering fuzzy matching.

For example:

### Strong match

If normalized phone numbers match, treat records as the same person unless there is strong contradictory evidence.

### Strong match

If normalized email addresses match, treat records as the same person.

### Composite match

If:

```text
normalized name + phone
```

matches, merge.

Or:

```text
normalized name + email
```

matches.

### Fuzzy matching

Use fuzzy matching only where deterministic matching cannot resolve the record.

Potential fields:

* name
* email
* phone

If fuzzy matching is used:

* define a threshold
* document the threshold
* avoid blindly merging low-confidence records

The system should favor **avoiding incorrect merges** over aggressively combining uncertain people.

---

# 7. Database Design

Create a canonical person/entity table.

Example:

```text
persons
-------
id
name
email
phone
created_at
updated_at
```

Create supporting source/raw tables if useful:

```text
source_records
--------------
id
person_id
source_name
source_record_id
raw_data
created_at
```

This is preferable to throwing away the original source information.

If useful, maintain a mapping:

```text
source_records.person_id -> persons.id
```

This allows the system to explain why records were merged.

---

# 8. Ingestion Pipeline

The ingestion pipeline should:

1. Read all three CSV files.
2. Validate their schemas.
3. Normalize relevant fields.
4. Detect obvious malformed values.
5. Match records against existing people.
6. Create new people where no match exists.
7. Associate source records with canonical people.
8. Preserve source provenance.
9. Produce useful logging/statistics.

Example output:

```text
Source A:
  Records processed: 500
  New people: 320
  Matched people: 180

Source B:
  Records processed: 400
  New people: 150
  Matched people: 250

Source C:
  Records processed: 300
  New people: 90
  Matched people: 210
```

The exact numbers should come from the supplied data.

---

# 9. Task 2 — No-Code/Low-Code Automation

Build **ONE real automation** using n8n, Make, or Zapier.

Do not replace this with a Python-only solution.

The automation must connect to the data/database created in Task 1.

---

## Recommended Automation

Implement:

### New CSV → Duplicate Detection → Alert

Example flow:

```text
Webhook
   ↓
Receive CSV
   ↓
Parse CSV
   ↓
Normalize relevant fields
   ↓
Check database
   ↓
Detect existing person
   ↓
IF duplicate
   ↓
Send Slack/email/webhook alert
```

The automation should demonstrate a useful business workflow.

---

## Alternative

You may instead implement:

```text
New person
   ↓
LLM
   ↓
Classify skills
   ↓
Write category to database
```

Possible categories:

```text
automation-heavy
web-dev
data
other
```

But choose whichever automation is easier to make genuinely functional.

---

# 10. Automation Requirements

The automation must:

* Actually execute
* Connect to your application/data
* Have a meaningful trigger
* Perform useful processing
* Produce a visible result
* Be exportable

Store the exported workflow in:

```text
automation/n8n-workflow.json
```

The README should explain:

1. How to import it
2. Required credentials
3. Required environment variables
4. How to trigger it
5. Expected result

The screen recording must demonstrate the automation running.

---

# 11. Task 3 — Mini Audio Collection Application

Build a small web application where a worker can submit an audio recording.

The application must allow the user to:

1. Enter their name.
2. Enter their phone number.
3. Record audio in the browser OR upload an audio file.
4. Submit the recording.
5. Store the audio.
6. Create/update a person record in the database.
7. Store the audio submission against that person.

---

# 12. Audio Metadata Extraction

For every submitted audio file, automatically extract:

### Required

* Duration
* Sample rate in kHz
* Bitrate
* Loudness in dB

### Optional bonus

* Rough noise/quality estimate

Example database structure:

```text
audio_submissions
-----------------
id
person_id
file_path
original_filename
duration_seconds
sample_rate_khz
bitrate_kbps
loudness_db
quality_score
created_at
```

Do not require the user to manually enter these values.

They must be extracted automatically from the uploaded/recorded file.

---

# 13. Audio Processing

The backend should:

1. Validate the uploaded file.
2. Generate a unique storage name.
3. Store the file.
4. Extract metadata.
5. Save metadata to the database.
6. Associate it with the correct person.
7. Return a successful response.

Handle failures gracefully.

For example:

```text
Upload succeeds
→ metadata extraction fails
→ do not silently pretend the submission succeeded
```

Return a useful error and log the problem.

---

# 14. Submission Listing Page

Create a second view showing all audio submissions.

Each row should contain at least:

```text
Worker
Phone
Audio
Duration
Sample Rate
Bitrate
Loudness
```

Provide a play button for each audio file.

The reviewer should be able to:

1. See the worker.
2. Play the recording.
3. See the extracted metadata.

The UI does not need to be beautiful.

---

# 15. Task 4 — Data Quality Report

Create a detailed report describing **every significant data-quality problem discovered** in the three CSV files.

For every issue document:

```text
Problem
------
What was wrong?

Example
------
Specific example from the dataset.

Impact
------
Why does this matter?

Handling
--------
What did the implementation do?

Reason
------
Why did you choose that approach?
```

Potential categories include:

* Missing values
* Duplicate records
* Formatting differences
* Name inconsistencies
* Phone inconsistencies
* Email inconsistencies
* Conflicting information
* Invalid values
* Different schemas
* Different date formats
* Unexpected values
* Potential false matches

Do not invent issues that do not exist in the supplied files.

The report must be based on actual inspection.

---

# 16. Task 5 — Optional Scalability Analysis

If time permits, add a one-page document answering:

> We launch the audio app to 5,000 gig workers over one weekend. What breaks first, and what would you change before launch?

Discuss:

### Storage

* Local disk limitations
* Object storage
* File retention
* Storage costs

### Uploads

* Large files
* Concurrent uploads
* Network failures
* Resumable uploads

### Database

* Connection limits
* Concurrent writes
* Indexing
* Query performance

### Duplicates

* Repeated submissions
* Idempotency
* Duplicate detection

### Reliability

* Failed processing
* Retry queues
* Background jobs
* Dead-letter handling

### Cost

* Storage
* Compute
* Database
* Audio processing
* Third-party services

Keep this realistic rather than designing an unnecessarily complex distributed architecture.

---

# 17. Testing

Add tests for the most important logic.

At minimum test:

### Normalization

```text
normalize_name()
normalize_phone()
normalize_email()
```

### Matching

Test:

* Exact match
* Phone match
* Email match
* Composite match
* Non-match
* Ambiguous/fuzzy match

### Audio

Test metadata extraction against at least one known sample.

### API

Test:

* Successful submission
* Invalid input
* Invalid audio
* Missing required fields

Do not spend most of the assignment writing tests. Focus on the highest-risk logic.

---

# 18. Error Handling

Do not allow the system to silently fail.

Handle:

* Invalid CSV
* Missing columns
* Malformed records
* Duplicate records
* Invalid phone numbers
* Invalid email values
* Missing names
* Audio upload failure
* Audio metadata extraction failure
* Database failure
* Automation failure

Use meaningful error messages and logging.

---

# 19. Git Commit Strategy — IMPORTANT

The repository must show **real incremental engineering work**.

Do NOT create the entire project and then make one giant commit.

The evaluator explicitly checks commit history.

Make small, meaningful commits as the implementation progresses.

A reasonable history could look like:

```text
chore: initialize project structure
docs: document initial data observations
feat: add database schema
feat: add CSV ingestion pipeline
feat: normalize person fields
feat: implement deterministic person matching
feat: preserve source record provenance
fix: handle inconsistent phone formats
fix: prevent ambiguous person merges
test: add entity resolution tests
feat: add audio submission endpoint
feat: extract audio metadata
feat: add submission listing UI
feat: add n8n duplicate detection workflow
docs: add data quality report
docs: add setup instructions
docs: add stuck log
docs: document scalability considerations
```

The exact commits should reflect what you actually do.

**Never manufacture a fake history.**

Commit after meaningful milestones.

---

# 20. Commit Quality

Avoid meaningless commits such as:

```text
update
changes
final
test
stuff
fix
done
```

Prefer commits that communicate engineering intent:

```text
fix: normalize Indian phone number formats before matching
```

or:

```text
feat: preserve source record provenance during entity resolution
```

or:

```text
fix: prevent low-confidence fuzzy matches from merging people
```

The commit history should allow a reviewer to understand how the system evolved.

---

# 21. Stuck Log

The README must contain a section called:

# Stuck Log

Document the **2–3 hardest problems** you encountered.

For each:

```text
## Problem 1 — <title>

### What I was trying to do

...

### What went wrong

...

### What I searched

...

### What I asked AI

...

### Suggestions I considered

...

### What I rejected

...

### Why I rejected it

...

### Final solution

...

### What I learned

...
```

Be honest.

Do not write generic statements such as:

> "I searched Google and found the answer."

Instead explain the actual debugging process.

The assignment explicitly values how you get unstuck.

---

# 22. AI Usage

AI tools are allowed.

You may use:

* ChatGPT
* Claude
* Copilot
* Other coding assistants

However:

**You must understand the implementation.**

Before final submission, review every important part of the code.

You should be able to explain:

* Why the matching algorithm works
* Why a particular threshold was selected
* Why the database schema looks the way it does
* How audio metadata is extracted
* How the automation works
* What happens when something fails
* What limitations remain

Do not submit code you cannot explain.

---

# 23. README Requirements

The README must include:

## Project Overview

What the system does.

## Architecture

Show the major components and how they interact.

Example:

```text
CSV files
   ↓
Ingestion pipeline
   ↓
Normalization
   ↓
Entity resolution
   ↓
SQLite
   ↑
   │
Audio API → Audio storage
   │
   ↓
Audio metadata extraction

n8n
 ↓
Database
 ↓
Duplicate alert
```

## Setup

Include exact commands.

Example:

```bash
git clone <repo>
cd consultbae-ai-automation

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python scripts/ingest.py

python -m app.main
```

Use commands appropriate to the actual implementation.

## Database Schema

Explain the important tables.

## Data Matching Strategy

Explain:

* normalization
* deterministic matching
* fuzzy matching, if used
* thresholds
* ambiguity handling

## Automation

Explain the n8n/Make/Zapier workflow.

## Audio Processing

Explain how:

* duration
* sample rate
* bitrate
* loudness

are extracted.

## Data Quality Report

Include the complete findings.

## Stuck Log

Include the real debugging journey.

## Limitations

Be honest about what is not production-ready.

## Scalability

Include the stretch analysis if completed.

---

# 24. Screen Recording

Maximum duration:

**6 minutes**

The recording should prioritize functionality over presentation.

Suggested structure:

### 0:00–0:30

Briefly explain the architecture.

### 0:30–1:30

Run the CSV ingestion pipeline.

Show:

* input files
* matching
* resulting database

### 1:30–2:30

Show the audio app.

Demonstrate:

* entering a worker
* uploading/recording audio
* submitting
* successful processing

### 2:30–3:30

Show the submission listing.

Demonstrate:

* play button
* duration
* sample rate
* bitrate
* loudness

### 3:30–4:30

Run the no-code automation.

Show the actual workflow executing.

### 4:30–5:45

Explain the 2–3 hardest engineering decisions.

Examples:

* entity resolution
* messy data handling
* audio metadata extraction
* automation design

### 5:45–6:00

Briefly show the repository and README.

Do not waste recording time scrolling through code.

---

# 25. Final Engineering Checklist

Before submission, verify:

* [ ] All three CSV files can be ingested.
* [ ] Data normalization works.
* [ ] Duplicate people are merged sensibly.
* [ ] Ambiguous matches are handled safely.
* [ ] Source provenance is preserved.
* [ ] Database contains canonical person records.
* [ ] No-code/low-code automation actually works.
* [ ] Automation JSON is committed to the repository.
* [ ] Audio can be uploaded or recorded.
* [ ] Audio files are stored.
* [ ] Duration is extracted.
* [ ] Sample rate is extracted.
* [ ] Bitrate is extracted.
* [ ] Loudness is extracted.
* [ ] Audio submissions are stored in the database.
* [ ] Submission listing works.
* [ ] Audio playback works.
* [ ] Data-quality report is complete.
* [ ] README contains setup instructions.
* [ ] README contains architecture.
* [ ] README contains matching strategy.
* [ ] README contains automation instructions.
* [ ] README contains stuck log.
* [ ] README contains limitations.
* [ ] Optional scalability analysis completed if time permits.
* [ ] Tests cover important matching logic.
* [ ] Git history shows incremental development.
* [ ] Commit messages describe actual engineering changes.
* [ ] Final code has been reviewed manually.
* [ ] Every important implementation decision can be explained.
* [ ] Screen recording is ≤6 minutes.
* [ ] Repository link is ready.
* [ ] Video link is ready.
* [ ] Submission is sent before the 48-hour deadline.

---

# 26. Engineering Priority

If time becomes limited, prioritize in this order:

### P0 — Must Work

1. CSV ingestion
2. Entity resolution
3. Database
4. Audio submission
5. Audio metadata extraction
6. Submission listing
7. Working no-code automation
8. Data-quality report
9. README
10. Commit history

### P1 — Important

11. Tests
12. Better error handling
13. Better UI
14. Better logging

### P2 — Stretch

15. Noise/quality estimation
16. Scalability analysis
17. Deployment
18. Additional automation improvements

Never sacrifice a working core feature just to add polish.

---

# 27. Definition of Done

The assignment is complete when a reviewer can clone the repository and understand how to:

```text
1. Load the three CSV files
        ↓
2. Run the ingestion pipeline
        ↓
3. See unified people in the database
        ↓
4. Run the no-code automation
        ↓
5. Open the audio application
        ↓
6. Submit an audio recording
        ↓
7. See metadata automatically extracted
        ↓
8. See the submission in the database/listing
        ↓
9. Play the submitted audio
        ↓
10. Read the data-quality findings
        ↓
11. Understand the engineering decisions
        ↓
12. Inspect a meaningful Git history
```

The final result should demonstrate **engineering judgment, debugging ability, data reasoning, automation skills, and the ability to ship a complete working system under time constraints.**
