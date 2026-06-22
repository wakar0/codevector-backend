from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

class ProductSchema(BaseModel):
    id: UUID
    name: str
    category: str
    price: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProductsResponse(BaseModel):
    data: list[ProductSchema]
    next_cursor: str | None
