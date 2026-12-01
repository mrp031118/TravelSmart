
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    ForeignKey,
    Integer
)

from app.database import Base
from sqlalchemy.orm import relationship

class PackageActivity(Base):
    __tablename__ = "package_activities"

    package_id = Column(
        BigInteger,
        ForeignKey("packages.id", ondelete="CASCADE"),
        primary_key=True
    )

    activity_id = Column(
        BigInteger,
        ForeignKey("activities.id", ondelete="CASCADE"),
        primary_key=True
    )

    is_included = Column(
        Boolean,
        nullable=False,
        default=True
    )

    display_order = Column(
        Integer,
        nullable=False,
        default=1
    )

    # Relación con el paquete turístico
    package = relationship(
        "Package",
        back_populates="package_activities"
    )

    # Relación con la actividad turística
    activity = relationship(
        "Activity",
        back_populates="package_activities"
    )