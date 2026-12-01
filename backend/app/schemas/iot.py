
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class IoTDeviceResponse(BaseModel):
    id: int
    destination_id: int
    device_name: str
    device_type: str
    location_description: str | None = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SensorReadingCreate(BaseModel):
    device_id: int = Field(gt=0)
    reading_type: Literal[
        "temperature",
        "humidity",
        "visitor_count"
    ]
    reading_value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=20)


class SensorReadingResponse(BaseModel):
    id: int
    device_id: int
    reading_type: str
    reading_value: float
    unit: str
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)
