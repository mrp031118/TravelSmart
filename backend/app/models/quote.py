
from sqlalchemy import (
    BigInteger,
    CHAR,
    Column,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func
)

from app.database import Base
from sqlalchemy.orm import relationship


class Quote(Base):
    __tablename__ = "quotes"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    travel_request_id = Column(
        BigInteger,
        ForeignKey("travel_requests.id"),
        nullable=False
    )

    quote_number = Column(
        String(30),
        unique=True,
        nullable=False
    )

    subtotal = Column(Numeric(12, 2), nullable=False)
    discount = Column(Numeric(12, 2), nullable=False, default=0)
    total = Column(Numeric(12, 2), nullable=False)

    currency = Column(CHAR(3), nullable=False, default="PEN")

    status = Column(
        String(30),
        nullable=False,
        default="draft"
    )

    valid_until = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    travel_request = relationship("TravelRequest")

    items = relationship(
        "QuoteItem",
        back_populates="quote",
        cascade="all, delete-orphan"
    )
