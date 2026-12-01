
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    ForeignKey,
    Integer,
    Numeric,
    String
)

from app.database import Base
from sqlalchemy.orm import relationship


class QuoteItem(Base):
    __tablename__ = "quote_items"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    quote_id = Column(
        BigInteger,
        ForeignKey("quotes.id", ondelete="CASCADE"),
        nullable=False
    )

    item_type = Column(String(30), nullable=False)

    reference_id = Column(BigInteger, nullable=True)

    description = Column(String(250), nullable=False)

    quantity = Column(Integer, nullable=False, default=1)

    unit_price = Column(Numeric(12, 2), nullable=False)

    subtotal = Column(Numeric(12, 2), nullable=False)

    is_included = Column(Boolean, nullable=False, default=False)

    quote = relationship(
        "Quote",
        back_populates="items"
    )