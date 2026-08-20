# ConsultBae AI Automation Engineering Task

This repository contains the end-to-end implementation for the ConsultBae AI Automation take-home assignment. The system handles messy data ingestion, entity resolution, audio metadata extraction, and workflow automation.

## Project Overview
1. **Data Ingestion & Normalization**: Automatically processes multiple messy CSV datasets, standardizes fields (names, phone numbers, emails), and resolves identical individuals into canonical database records.
2. **Audio Web Application**: A FastAPI web interface that allows users to submit audio. It automatically extracts duration, sample rate, bitrate, and loudness using Python audio libraries.
3. **No-Code Automation**: Integrates with an n8n webhook to flag and alert on duplicate records conditionally.

## Architecture

```text
CSV files
   ↓
Ingestion pipeline (scripts/ingest.py)
   ↓
Normalization & Entity resolution (app/services/matching.py)
   ↓
SQLite (consultbae.db)
   ↑
   │
Audio API (FastAPI) → Audio storage (audio/uploads/)
   │
   ↓
Audio metadata extraction (pydub / librosa)

n8n Webhook
 ↓
FastAPI Duplicate Check API (/api/check-duplicate)
 ↓
Slack Alert (if duplicate)
```

## Setup Instructions

### 1. System Requirements (IMPORTANT: FFmpeg)
Because the audio application extracts metadata from compressed audio files (like `.mp3` and `.mpeg`), **FFmpeg** is required as a system-level dependency. Python libraries (`pydub`, `librosa`) act as wrappers around FFmpeg.

* **Windows**: `winget install ffmpeg` (Requires restarting terminal)
* **macOS**: `brew install ffmpeg`
* **Linux**: `sudo apt-get install ffmpeg`

*(Note: If FFmpeg is not installed, the application will reject compressed audio files with a 422 error. You can still test the app by uploading uncompressed `.wav` files without FFmpeg.)*

### 2. Python Environment Setup
Clone the repository and install the Python dependencies inside a virtual environment:

```bash
git clone https://github.com/saiff-19/consultbae-ai-automation.git
cd consultbae-ai-automation

# Create and activate virtual environment
python -m venv .venv

# On Windows:
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run Data Ingestion Pipeline
This command inspects the raw CSVs in `data/raw/`, performs entity resolution, and seeds the SQLite database (`consultbae.db`):

```bash
$env:PYTHONPATH = "."  # On Windows PowerShell
python scripts/ingest.py
```

### 4. Run the Web Application
Start the FastAPI application:

```bash
uvicorn app.main:app --reload
```
Open `http://localhost:8000` in your web browser.

## Data Matching Strategy

To ensure identical people are safely merged into a canonical record without aggressive false positives, the system implements **Deterministic Matching Rules**:

1. **Normalization**: 
   - **Phone Numbers**: Stripped of formatting (spaces, `+`, dashes). Country codes (`91`, `0`) are removed to normalize numbers down to their 10-digit base.
   - **Emails**: Trimmed and lowercased.
   - **Names**: Stripped of leading/trailing spaces, collapsed multi-spaces, and lowercased.
2. **Matching Criteria**:
   - **Strong Match**: Exact normalized Phone Number matches.
   - **Strong Match**: Exact normalized Email matches.
   - **Composite Match**: Exact normalized Name + Phone OR Name + Email matches.
3. **Ambiguity Handling**: Fuzzy matching was deliberately avoided to prevent incorrect merges (e.g. merging "Rahul Chopra" with "Rohit Chopra" by mistake).

## Automation (n8n Workflow)

The repository contains `automation/n8n-workflow.json`. 
**How to import and use:**
1. Import the JSON into an n8n instance.
2. The workflow triggers via a **Webhook**. Send a POST request containing a new person's details (`name`, `phone`, `email`) in the JSON body.
3. The workflow makes an HTTP request back to the FastAPI `/api/check-duplicate` endpoint.
4. An `If` node evaluates the response.
5. If the person is identified as a duplicate, a Slack Alert is fired containing the person's canonical database ID.

## Data Quality Report

See the detailed report in [docs/data-quality.md](docs/data-quality.md) outlining the 6 major data irregularities discovered during ingestion (formatting issues, embedded headers, empty rows, shifted columns, etc).

## Stuck Log

### Problem 1 — Missing FFmpeg for Audio Extraction
**What I was trying to do**: Extract audio duration, bitrate, and loudness from a user's uploaded `.mp3` file using `pydub`.
**What went wrong**: The server threw a `500 Internal Server Error` due to a `FileNotFoundError: [WinError 2] The system cannot find the file specified`. 
**What I searched**: "pydub windows [WinError 2] extraction failed".
**What I learned**: Python audio libraries are just wrappers around FFmpeg. Because Windows does not ship with FFmpeg, the system couldn't decode MP3s natively. 
**Final solution**: Wrapped the extraction logic in a try-catch block, added an explicit UI error message telling the user to install FFmpeg or use `.wav`, and documented the system requirement clearly in the README.

### Problem 2 — Corrupted Row (Shifted Schema)
**What I was trying to do**: Parse the email address out of `source2_gig_workers.csv`.
**What went wrong**: One row had the values entirely shifted (the skill list was in the email column, the email was in the name column).
**What I learned**: I cannot trust the column headers completely.
**Final solution**: Implemented basic regex validation for emails. If an email doesn't look like an email (e.g., no `@`), it is safely discarded rather than polluting the canonical database record.

## Limitations & Scalability Analysis

If this application was launched to **5,000 gig workers over one weekend**, the following bottlenecks would emerge:

### Storage
- **Current**: Storing audio files to the local disk (`audio/uploads/`).
- **Limitation**: Local disks fill up fast and don't scale across multiple load-balanced web servers.
- **Solution**: Move to an Object Storage service like AWS S3 or Cloudflare R2 for infinite scalability and cheaper storage costs.

### Processing
- **Current**: Running synchronous audio metadata extraction (librosa/pydub) on the main FastAPI server thread.
- **Limitation**: Audio processing is CPU intensive. 5,000 workers uploading audio will block the server and cause timeouts for other users.
- **Solution**: Decouple processing. FastApi should upload to S3, enqueue a job in RabbitMQ/Redis (Celery), and have a background worker pool extract metadata asynchronously.

### Database
- **Current**: SQLite database in the project root.
- **Limitation**: SQLite locks the database during writes, heavily restricting concurrent operations.
- **Solution**: Migrate to PostgreSQL.

### Duplicates & Idempotency
- **Limitation**: Workers might double-click the "Submit" button, causing duplicate file processing.
- **Solution**: Add Idempotency keys (or frontend debouncing) and fingerprint the uploaded audio hash to reject immediate duplicate uploads.
