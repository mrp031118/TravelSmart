
from sqlalchemy import (
    BigInteger,
    CHAR,
    Column,
    Date,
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


class TravelRequest(Base):
    __tablename__ = "travel_requests"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    customer_id = Column(
        BigInteger,
        ForeignKey("customers.id"),
        nullable=False
    )

    destination_id = Column(
        BigInteger,
        ForeignKey("destinations.id"),
        nullable=True
    )

    travel_date = Column(Date, nullable=True)
    return_date = Column(Date, nullable=True)

    travelers = Column(Integer, nullable=False, default=1)

    budget = Column(Numeric(10, 2), nullable=True)
    currency = Column(CHAR(3), nullable=False, default="PEN")

    preferences = Column(Text, nullable=True)

    status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relaciones con cliente y destino
    customer = relationship("Customer")
    destination = relationship("Destination")
