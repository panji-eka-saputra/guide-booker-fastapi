from datetime import date

from pydantic import BaseModel, Field


class BookingInvoiceRequest(BaseModel):
    customer_name: str = Field(..., min_length=1)
    guide_name: str = Field(..., min_length=1)
    date: date
    price: float = Field(..., gt=0)
    currency: str = Field(..., min_length=1, max_length=8)