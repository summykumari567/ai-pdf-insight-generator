from io import BytesIO

from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from app.main import app

client = TestClient(app)


def create_pdf(text: str) -> bytes:
    buffer = BytesIO()
    pdf_canvas = canvas.Canvas(buffer, pagesize=letter)
    pdf_canvas.setFont("Helvetica", 12)
    pdf_canvas.drawString(72, 720, text)
    pdf_canvas.save()
    buffer.seek(0)
    return buffer.getvalue()


def test_index_page_renders() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "AI PDF Insight Generator" in response.text


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_endpoint_returns_insights() -> None:
    pdf_bytes = create_pdf("Artificial intelligence is shaping modern products. Teams use it to automate repetitive work and uncover insights from large documents.")
    response = client.post(
        "/upload",
        files={"file": ("sample.pdf", pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "sample.pdf"
    assert payload["page_count"] == 1
    assert payload["summary"]
    assert payload["key_points"]
    assert payload["topics"]
    assert payload["questions"]
    assert "Artificial intelligence" in payload["preview"]
