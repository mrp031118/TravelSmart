
from sqlalchemy import BigInteger, Boolean, Column, DateTime, String, Text, func

from app.database import Base
from sqlalchemy.orm import relationship


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)

    name = Column(String(120), nullable=False)
    region = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False, default="Perú")

    description = Column(Text, nullable=True)
    climate = Column(String(100), nullable=True)
    best_season = Column(String(150), nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    # Relación con los paquetes turísticos
    packages = relationship(
        "Package",
        back_populates="destination"
    )

    # Relación con las actividades turísticas
    activities = relationship(
        "Activity",
        back_populates="destination"
    )
