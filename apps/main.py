from fastapi import FastAPI
from fastapi.responses import Response
from mangum import Mangum

from apps.invoice import build_invoice_pdf
from apps.models import BookingInvoiceRequest

app = FastAPI(
    title="Guide Booker - Invoice Service",
    description="Generates professional PDF invoices for paid guide bookings.",
    version="1.0.0",
)


@app.get("/health")
def health_check() -> dict:
    """Basic liveness endpoint, also handy for Lambda warm-up checks."""
    return {"status": "ok"}


@app.post("/generate-invoice")
def generate_invoice(booking: BookingInvoiceRequest) -> Response:
    """Generate a PDF invoice for a booking and stream it back to the caller."""

    pdf_bytes = build_invoice_pdf(booking)
    filename = f"invoice-{booking.customer_name.replace(' ', '_').lower()}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# AWS Lambda entry point (Container Image support).
# API Gateway / Lambda Function URL events are adapted to ASGI by Mangum.
handler = Mangum(app)