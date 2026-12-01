
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal
from pydantic import model_validator


class QuoteItemResponse(BaseModel):
    id: int
    item_type: str
    reference_id: int | None = None
    description: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    is_included: bool

    model_config = ConfigDict(from_attributes=True)


class QuoteResponse(BaseModel):
    id: int
    travel_request_id: int
    quote_number: str
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    currency: str
    status: str
    valid_until: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuoteDetailResponse(QuoteResponse):
    items: list[QuoteItemResponse]


class QuoteStatusUpdate(BaseModel):
    status: Literal[
        "draft",
        "sent",
        "accepted",
        "rejected",
        "expired"
    ]


class QuoteActivityRequest(BaseModel):
    activity_id: int = Field(gt=0)


class QuoteCreate(BaseModel):
    travel_request_id: int = Field(gt=0)
    package_id: int = Field(gt=0)
    additional_activities: list[QuoteActivityRequest] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validar_actividades(self):
        activity_ids = [
            activity.activity_id
            for activity in self.additional_activities
        ]

        if len(activity_ids) != len(set(activity_ids)):
            raise ValueError(
                "No se puede seleccionar una actividad más de una vez."
            )

        return self

class CustomQuotePendingResponse(BaseModel):
    travel_request_id: int
    status: Literal["pending_custom_quote"]
    message: str
    package_duration_days: int
    requested_duration_days: int
    additional_days: int