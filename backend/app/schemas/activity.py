
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ActivityResponse(BaseModel):
    id: int
    destination_id: int
    destination_name: str
    name: str
    description: str | None = None
    duration_hours: Decimal | None = None
    price_per_person: Decimal
    currency: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
