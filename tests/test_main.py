from fastapi.testclient import TestClient
from apps.main import app

client = TestClient(app)

SAMPLE_PAYLOAD = {
    "customer_name": "Panji Eka Saputra",
    "guide_name": "Bali Explorer",
    "date": "2026-04-05",
    "price": 150.00,
    "currency": "USD",
}


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_generate_invoice_returns_pdf():
    response = client.post("/generate-invoice", json=SAMPLE_PAYLOAD)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment" in response.headers["content-disposition"]
    assert response.content[:4] == b"%PDF"


def test_generate_invoice_rejects_bad_payload():
    bad_payload = dict(SAMPLE_PAYLOAD)
    bad_payload["price"] = -10
    response = client.post("/generate-invoice", json=bad_payload)
    assert response.status_code == 422