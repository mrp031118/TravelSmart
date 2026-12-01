
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal


class TravelRequestCreate(BaseModel):
    customer_id: int
    destination_id: int | None = None

    travel_date: date | None = None
    return_date: date | None = None

    travelers: int = Field(default=1, ge=1)

    budget: Decimal | None = Field(default=None, ge=0)
    currency: str = "PEN"

    preferences: str | None = None

    @model_validator(mode="after")
    def validar_fechas(self):
        if (
            self.travel_date is not None
            and self.return_date is not None
            and self.return_date <= self.travel_date
        ):
            raise ValueError(
                "La fecha de retorno debe ser posterior a la fecha de viaje."
            )

        return self


class TravelRequestResponse(BaseModel):
    id: int
    customer_id: int
    destination_id: int | None = None

    travel_date: date | None = None
    return_date: date | None = None

    travelers: int
    budget: Decimal | None = None
    currency: str

    preferences: str | None = None
    status: str

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TravelRequestDetailResponse(TravelRequestResponse):
    customer_name: str
    destination_name: str | None = None

class TravelRequestStatusUpdate(BaseModel):
    status: Literal[
        "pending",
        "pending_custom_quote",
        "quoted",
        "confirmed",
        "cancelled"
    ]
