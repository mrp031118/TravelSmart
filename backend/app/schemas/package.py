
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PackageResponse(BaseModel):
    id: int
    destination_id: int
    destination_name: str

    name: str
    description: str | None = None

    duration_days: int
    base_price_per_person: Decimal
    currency: str

    includes: str | None = None
    excludes: str | None = None

    max_group_size: int | None = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PackageActivityResponse(BaseModel):
    activity_id: int
    name: str
    description: str | None = None
    duration_hours: Decimal | None = None
    price_per_person: Decimal
    currency: str
    is_included: bool
    display_order: int

    model_config = ConfigDict(from_attributes=True)


class PackageDetailResponse(PackageResponse):
    activities: list[PackageActivityResponse] = []
