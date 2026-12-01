
from sqlalchemy import (
    BigInteger,
    Boolean,
    CHAR,
    Column,
    Date,
    DateTime,
    Numeric,
    String,
    Text,
    func
)

from app.database import Base


class PricingRule(Base):
    __tablename__ = "pricing_rules"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    name = Column(String(120), nullable=False)

    description = Column(Text, nullable=True)

    rule_type = Column(String(30), nullable=False)

    value = Column(Numeric(12, 2), nullable=False)

    currency = Column(CHAR(3), nullable=False, default="PEN")

    is_active = Column(Boolean, nullable=False, default=True)

    valid_from = Column(Date, nullable=True)

    valid_until = Column(Date, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
