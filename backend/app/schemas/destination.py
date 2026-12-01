
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic import Field

from app.schemas.package import PackageResponse
from app.schemas.activity import ActivityResponse

class DestinationResponse(BaseModel):
    id: int
    name: str
    region: str
    country: str
    description: str | None = None
    climate: str | None = None
    best_season: str | None = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DestinationDetailResponse(DestinationResponse):
    packages: list[PackageResponse] = Field(default_factory=list)
    activities: list[ActivityResponse] = Field(default_factory=list)
