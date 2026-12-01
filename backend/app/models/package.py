
from sqlalchemy import (
    BigInteger,
    Boolean,
    CHAR,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func
)

from app.database import Base
from sqlalchemy.orm import relationship


class Package(Base):
    __tablename__ = "packages"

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

    duration_days = Column(Integer, nullable=False)

    base_price_per_person = Column(
        Numeric(10, 2),
        nullable=False
    )

    currency = Column(CHAR(3), nullable=False, default="PEN")

    includes = Column(Text, nullable=True)
    excludes = Column(Text, nullable=True)

    max_group_size = Column(Integer, nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    # Relación con el destino turístico
    destination = relationship(
        "Destination",
        back_populates="packages"
    )

    # Relación con las actividades del paquete
    package_activities = relationship(
        "PackageActivity",
        back_populates="package"
    )