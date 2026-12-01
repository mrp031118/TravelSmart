
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Numeric, String, func
from app.database import Base


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    device_id = Column(BigInteger, ForeignKey("iot_devices.id", ondelete="CASCADE"), nullable=False)
    reading_type = Column(String(50), nullable=False)
    reading_value = Column(Numeric(12, 2), nullable=False)
    unit = Column(String(20), nullable=False)
    recorded_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
