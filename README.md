# AI PDF Insight Generator

A simple end-to-end FastAPI app that uploads a PDF, extracts its text, and returns a compact set of insights: a summary, key points, topic highlights, follow-up questions, and a preview snippet.

## Features

- Upload a PDF through a clean web interface
- Extract text with PyPDF
- Generate:
  - a short summary
  - key points
  - likely topics
  - follow-up questions
  - metadata and preview text
- Includes automated tests for the main workflow

## Project structure

- app/main.py: FastAPI application and insight generation logic
- app/templates/index.html: minimal upload UI
- tests/test_main.py: smoke and workflow tests

## Requirements

- Python 3.10+
- pip

## Setup

1. Create and activate a virtual environment (optional but recommended)
   - Windows:
     - python -m venv .venv
     - .venv\Scripts\activate
   - macOS/Linux:
     - python3 -m venv .venv
     - source .venv/bin/activate
2. Install dependencies:
   - pip install -r requirements.txt
3. Run the app:
   - uvicorn app.main:app --reload
4. Open the browser at:
   - http://127.0.0.1:8000/

## API usage

### Health check

- GET /health

### Upload and analyze a PDF

- POST /upload
- Form field: file

Example with curl:

```bash
curl -X POST http://127.0.0.1:8000/upload -F "file=@sample.pdf"
```

## Testing

Run the tests with:

```bash
pytest -q
```

## Notes

This project uses a lightweight heuristic-based summarizer and topic extractor. It works well for local demos and simple document analysis without needing an external LLM API.
