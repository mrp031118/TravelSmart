
from sqlalchemy import BigInteger, Boolean, Column, DateTime, ForeignKey, String, Text, func
from app.database import Base


class IoTDevice(Base):
    __tablename__ = "iot_devices"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    destination_id = Column(BigInteger, ForeignKey("destinations.id"), nullable=False)
    device_name = Column(String(120), nullable=False)
    device_type = Column(String(50), nullable=False)
    location_description = Column(String(200), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
