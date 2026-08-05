import io
import uuid
from datetime import date, datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)

from apps.models import BookingInvoiceRequest

COMPANY_NAME = "Guide Booker"
COMPANY_TAGLINE = "Local Guides, Booked Instantly"
BRAND_COLOR = colors.HexColor("#1F2A44")
ACCENT_COLOR = colors.HexColor("#E63946")


def _invoice_number(booking_date: date) -> str:
    return f"INV-{booking_date.strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


def build_invoice_pdf(booking: BookingInvoiceRequest) -> bytes:
    """Render a professional invoice PDF and return it as raw bytes."""

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        title=f"Invoice - {booking.customer_name}",
    )

    styles = {
        "company": ParagraphStyle(
            "company", fontName="Helvetica-Bold", fontSize=20, textColor=BRAND_COLOR
        ),
        "tagline": ParagraphStyle(
            "tagline", fontName="Helvetica", fontSize=9, textColor=colors.grey
        ),
        "invoice_title": ParagraphStyle(
            "invoice_title",
            fontName="Helvetica-Bold",
            fontSize=16,
            textColor=ACCENT_COLOR,
            alignment=TA_RIGHT,
        ),
        "meta": ParagraphStyle(
            "meta", fontName="Helvetica", fontSize=9, textColor=colors.grey, alignment=TA_RIGHT
        ),
        "section": ParagraphStyle(
            "section", fontName="Helvetica-Bold", fontSize=11, textColor=BRAND_COLOR
        ),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10),
        "footer": ParagraphStyle(
            "footer", fontName="Helvetica-Oblique", fontSize=8, textColor=colors.grey
        ),
    }

    invoice_no = _invoice_number(booking.date)
    issued_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    elements = []

    header_table = Table(
        [
            [
                Paragraph(COMPANY_NAME, styles["company"]),
                Paragraph("INVOICE", styles["invoice_title"]),
            ],
            [
                Paragraph(COMPANY_TAGLINE, styles["tagline"]),
                Paragraph(f"No: {invoice_no}<br/>Issued: {issued_at}", styles["meta"]),
            ],
        ],
        colWidths=[95 * mm, 75 * mm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 1), (-1, 1), 4),
            ]
        )
    )
    elements.append(header_table)
    elements.append(Spacer(1, 4 * mm))

    divider = Table([[""]], colWidths=[170 * mm], rowHeights=[1.2])
    divider.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1.2, BRAND_COLOR)]))
    elements.append(divider)
    elements.append(Spacer(1, 8 * mm))

    elements.append(Paragraph("Billed To", styles["section"]))
    elements.append(Spacer(1, 2 * mm))
    elements.append(Paragraph(booking.customer_name, styles["body"]))
    elements.append(Spacer(1, 8 * mm))

    elements.append(Paragraph("Booking Details", styles["section"]))
    elements.append(Spacer(1, 3 * mm))

    detail_data = [
        ["Description", "Date", "Amount"],
        [
            f"Guided Tour: {booking.guide_name}",
            booking.date.strftime("%d %B %Y"),
            f"{booking.currency} {booking.price:,.2f}",
        ],
    ]
    detail_table = Table(detail_data, colWidths=[85 * mm, 45 * mm, 40 * mm])
    detail_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BRAND_COLOR),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("ALIGN", (2, 0), (2, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LINEBELOW", (0, 1), (-1, 1), 0.5, colors.lightgrey),
            ]
        )
    )
    elements.append(detail_table)
    elements.append(Spacer(1, 6 * mm))

    total_table = Table(
        [["Total Due", f"{booking.currency} {booking.price:,.2f}"]],
        colWidths=[130 * mm, 40 * mm],
    )
    total_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 12),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("TEXTCOLOR", (0, 0), (-1, -1), BRAND_COLOR),
                ("LINEABOVE", (0, 0), (-1, 0), 1, BRAND_COLOR),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(total_table)
    elements.append(Spacer(1, 20 * mm))

    elements.append(
        Paragraph(
            "Thank you for booking with Guide Booker. This invoice confirms your "
            "payment has been received for the tour listed above.",
            styles["body"],
        )
    )
    elements.append(Spacer(1, 6 * mm))

    doc.build(elements)
    return buffer.getvalue()