from pydantic import BaseModel, Field


class ItineraryGenerationRequest(BaseModel):
    quote_id: int = Field(gt=0)


class ItineraryGenerationResponse(BaseModel):
    itinerary_id: int
    quote_id: int
    mode: str
    message: str


class TravelRecommendationRequest(BaseModel):
    destination: str | None = Field(default=None, max_length=100)
    budget: float | None = Field(default=None, gt=0)
    travelers: int = Field(default=1, ge=1, le=50)
    preferences: str | None = Field(default=None, max_length=500)


class RecommendedPackage(BaseModel):
    package_id: int
    package_name: str
    destination_name: str
    description: str
    duration_days: int
    price_per_person: float
    estimated_total: float
    currency: str
    reason: str


class TravelRecommendationResponse(BaseModel):
    mode: str
    message: str
    recommendations: list[RecommendedPackage]
