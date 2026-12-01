
from sqlalchemy import (
    BigInteger,
    Boolean,
    CHAR,
    Column,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func
)

from app.database import Base
from sqlalchemy.orm import relationship


class Activity(Base):
    __tablename__ = "activities"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    destination_id = Column(
        BigInteger,
        ForeignKey("destinations.id"),
        nullable=False
    )

    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    duration_hours = Column(Numeric(5, 2), nullable=True)

    price_per_person = Column(
        Numeric(10, 2),
        nullable=False
    )

    currency = Column(CHAR(3), nullable=False, default="PEN")

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    # Relación con el destino turístico
    destination = relationship(
        "Destination",
        back_populates="activities"
    )

    # Relación con los paquetes turísticos
    package_activities = relationship(
        "PackageActivity",
        back_populates="activity"
    )