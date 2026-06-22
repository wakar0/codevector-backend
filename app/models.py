from sqlalchemy import Column, String, Float, TIMESTAMP, func, Index
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("ix_products_created_at_desc", created_at.desc()),
        Index("ix_products_category_created_at_desc", "category", created_at.desc()),
    )
