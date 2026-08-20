# ConsultBae AI Automation Engineering Task

This repository contains the end-to-end implementation for the ConsultBae AI Automation take-home assignment. The system handles messy data ingestion, entity resolution, audio metadata extraction, and workflow automation.

## Project Overview
1. **Data Ingestion & Normalization**: Automatically processes multiple messy CSV datasets, standardizes fields (names, phone numbers, emails), and resolves identical individuals into canonical database records.
2. **Audio Web Application**: A FastAPI web interface that allows users to submit audio. It automatically extracts duration, sample rate, bitrate, and loudness using Python audio libraries.
3. **No-Code Automation**: Integrates with an external webhook (n8n/Zapier) to flag and alert on duplicate records. *(Coming in Step 4)*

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

---
*(Additional documentation on Architecture, Matching Strategy, Data Quality, and Stuck Log will be added here as the project reaches completion).*
