from sqlalchemy import (
    BigInteger, Column, Date, DateTime,
    ForeignKey, Integer, String, Text, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)

    travel_request_id = Column(
        BigInteger,
        ForeignKey("travel_requests.id"),
        nullable=False
    )

    quote_id = Column(
        BigInteger,
        ForeignKey("quotes.id"),
        nullable=True
    )

    quote = relationship("Quote")

    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    total_days = Column(Integer, nullable=False)
    itinerary_details = Column(Text, nullable=False)
    status = Column(String(30), nullable=False, default="generated")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )