# ConsultBae System Implementation Plan

This document outlines the step-by-step approach to building the ConsultBae end-to-end data ingestion, entity resolution, audio application, and automation task.

## Proposed Changes

We will construct this system incrementally to show a realistic development history via Git.

### 1. Project Initialization & Architecture
We will set up the foundational project structure as requested.

#### Tech Stack & Justifications
- **Python 3**: Industry standard for data engineering, automation, and backend development.
- **FastAPI** (`fastapi`, `uvicorn`): Extremely fast to build simple APIs and web views. Automatic data validation using Pydantic. It allows for both REST endpoints and rendering HTML templates effortlessly.
- **Pandas** (`pandas`): The best tool for loading, inspecting, and manipulating tabular CSV data quickly, especially for cleaning and normalization tasks.
- **SQLite & SQLAlchemy** (`sqlalchemy`): SQLite requires no external server setup, meeting the simplicity constraint. SQLAlchemy provides an ORM to cleanly map Python objects to our Canonical Persons and Audio Submissions tables.
- **Audio Processing** (`pydub`, `librosa`): Standard Python libraries to easily extract Duration, Sample Rate, Loudness (dB), and Bitrate without writing low-level audio parsing code.
- **HTML/CSS/JS (Jinja2 Templates)**: A basic vanilla frontend is the fastest reliable implementation for a simple audio upload/record page and listing view, avoiding the overhead of setting up a React toolchain.

#### [NEW] `requirements.txt`
Will include the dependencies mentioned above.

#### [NEW] Database setup (`app/database.py`, `app/models.py`)
- Define SQLite tables using SQLAlchemy.
- Tables: `persons` (canonical), `source_records` (provenance), `audio_submissions`.

### 2. Data Ingestion & Entity Resolution

#### [NEW] `scripts/inspect_data.py`
- Script to read the CSVs and output initial statistics to help form rules.

#### [NEW] `app/services/matching.py` and `app/services/ingestion.py`
- Normalization functions for Name, Email, and Phone.
- Deterministic and fallback fuzzy matching rules.
- Logic to merge persons and associate raw records.

#### [NEW] `scripts/ingest.py`
- The CLI tool that reads CSV files in `data/raw/` and populates the SQLite database.

### 3. Audio Application

#### [NEW] `app/main.py`
- FastAPI application entry point.

#### [NEW] `app/services/audio.py`
- Functions to handle audio uploads, generate unique filenames, and extract metadata.

#### [NEW] Frontend Templates (`app/templates/index.html`, `app/templates/submissions.html`)
- Simple HTML forms for worker name, phone, and audio upload/recording.
- A view to list audio submissions and play them.

### 4. Automation (n8n)

#### [NEW] `automation/n8n-workflow.json`
- Workflow: Webhook (Receives CSV row) -> Python script / API endpoint (Check DB for duplicate) -> Alert logic.

### 5. Documentation & Quality Reports

#### [NEW] `docs/data-quality.md`
- Documentation of every significant data-quality issue found during ingestion.

#### [NEW] `README.md`
- Comprehensive overview, architecture, setup instructions, stuck log, scalability, etc.

## Incremental Git Commit Strategy

To ensure a realistic development history, I will make small, meaningful commits as each piece of functionality is built. The plan for commits is:

1. `chore: initialize project structure and tech stack` (After creating requirements and folders)
2. `feat: add database models for canonical persons and provenance` (After setting up models.py)
3. `feat: implement data normalization for name, email, and phone` (After adding basic text cleaning functions)
4. `feat: add deterministic entity resolution matching logic` (After implementing matching rules)
5. `feat: add CSV ingestion script with source provenance` (After building the ingest.py script)
6. `docs: document data quality findings from CSV files` (After running data inspection)
7. `feat: implement audio metadata extraction` (After adding audio processing functions)
8. `feat: create web app for audio submission and listing` (After building FastAPI routes and HTML templates)
9. `feat: add n8n automation workflow for duplicate detection` (After generating the automation JSON)
10. `docs: complete README with architecture, stuck log, and scalability analysis` (Final documentation pass)

## Verification Plan

### Automated / Unit Tests
- Create `tests/test_matching.py` to ensure exact, phone, email, and composite matches work correctly.

### Manual Verification
- Run the ingestion script and check DB contents via sqlite3 shell.
- Run the web app, test audio upload via the browser UI, and verify metadata extraction.
