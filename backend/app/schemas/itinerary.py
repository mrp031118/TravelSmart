
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ItineraryDay(BaseModel):
    day: int = Field(ge=1)
    title: str
    activities: list[str] = Field(default_factory=list)


class ItineraryCreate(BaseModel):
    travel_request_id: int = Field(gt=0)
    quote_id: int | None = Field(default=None, gt=0)
    title: str
    description: str | None = None
    itinerary_details: list[ItineraryDay]


class ItineraryResponse(BaseModel):
    id: int
    travel_request_id: int
    quote_id: int | None = None
    title: str
    description: str | None
    start_date: date | None
    end_date: date | None
    total_days: int
    itinerary_details: list[ItineraryDay]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
