
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    String,
    func
)

from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)

    email = Column(
        String(150),
        unique=True,
        nullable=True
    )

    phone = Column(String(30), nullable=True)

    document_type = Column(String(20), nullable=True)
    document_number = Column(String(30), nullable=True)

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
