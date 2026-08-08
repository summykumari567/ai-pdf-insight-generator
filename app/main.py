from __future__ import annotations

import re
from collections import Counter
from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pypdf import PdfReader

app = FastAPI(title="AI PDF Insight Generator", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "has",
    "have",
    "in",
    "into",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "our",
    "that",
    "the",
    "their",
    "this",
    "to",
    "was",
    "were",
    "will",
    "with",
    "you",
    "your",
}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    contents = await file.read()
    if len(contents) < 10:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")

    try:
        reader = PdfReader(BytesIO(contents))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:  # pragma: no cover - defensive branch
        raise HTTPException(status_code=400, detail=f"Could not read the PDF: {exc}") from exc

    normalized = " ".join(text.split())
    if len(normalized) < 20:
        raise HTTPException(status_code=400, detail="The PDF did not contain enough extractable text.")

    return {
        "filename": file.filename,
        "page_count": len(reader.pages),
        "word_count": len(re.findall(r"\b\w+\b", normalized)),
        "summary": build_summary(normalized),
        "key_points": build_key_points(normalized),
        "topics": build_topics(normalized),
        "questions": build_questions(normalized),
        "preview": normalized[:600],
    }


def build_summary(text: str, limit: int = 3) -> str:
    sentences = split_sentences(text)
    if not sentences:
        return text[:280].strip()

    scored = []
    words = Counter(re.findall(r"[a-zA-Z]{3,}", text.lower()))
    for sentence in sentences:
        sentence_words = re.findall(r"[a-zA-Z]{3,}", sentence.lower())
        score = sum(words[word] for word in sentence_words if word not in STOPWORDS)
        scored.append((score, sentence))

    selected = [sentence for _, sentence in sorted(scored, key=lambda item: item[0], reverse=True)[:limit]]
    summary = " ".join(selected)
    if len(summary) > 320:
        summary = summary[:317].rsplit(" ", 1)[0] + "..."
    return summary.strip() or sentences[0]


def build_key_points(text: str, limit: int = 4) -> list[str]:
    sentences = split_sentences(text)
    if not sentences:
        return []

    scored = []
    words = Counter(re.findall(r"[a-zA-Z]{3,}", text.lower()))
    for sentence in sentences:
        sentence_words = re.findall(r"[a-zA-Z]{3,}", sentence.lower())
        score = sum(words[word] for word in sentence_words if word not in STOPWORDS)
        scored.append((score, sentence))

    return [sentence for _, sentence in sorted(scored, key=lambda item: item[0], reverse=True)[:limit]]


def build_topics(text: str, limit: int = 6) -> list[str]:
    words = [word.lower() for word in re.findall(r"[a-zA-Z]{4,}", text) if word.lower() not in STOPWORDS]
    counts = Counter(words)
    return [word.title() for word, _ in counts.most_common(limit)]


def build_questions(text: str, limit: int = 3) -> list[str]:
    topics = build_topics(text, limit=4)
    if not topics:
        return ["What are the document's most important takeaways?"]

    questions = []
    for topic in topics[:limit]:
        questions.append(f"What are the practical implications of {topic}?")
    return questions


def split_sentences(text: str) -> list[str]:
    return [segment.strip() for segment in re.split(r"(?<=[.!?])\s+", text) if segment.strip()]
