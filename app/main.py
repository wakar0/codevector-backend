import base64
import json
from datetime import datetime
from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from .database import Base, engine, get_db
from .models import Product
from .schemas import ProductsResponse
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI()
LIMIT = 20

def encode_cursor(created_at, id) -> str:
    payload = {"created_at": created_at.isoformat(), "id": str(id)}
    return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()

def decode_cursor(cursor: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(cursor.encode()))

@app.get("/products", response_model=ProductsResponse)
def get_products(
    category: str = Query(None, description="Filter products by category (e.g. Electronics, Books)"),
    cursor: str = Query(None, description="Pagination cursor returned from the previous response as next_cursor"),
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    if cursor:
        decoded = decode_cursor(cursor)
        cur_ts, cur_id = datetime.fromisoformat(decoded["created_at"]), decoded["id"]
        query = query.filter(
            or_(
                Product.created_at < cur_ts,
                and_(Product.created_at == cur_ts, Product.id < cur_id)
            )
        )
    products = query.order_by(Product.created_at.desc(), Product.id.desc()).limit(LIMIT).all()
    next_cursor = encode_cursor(products[-1].created_at, products[-1].id) if len(products) == LIMIT else None
    return {"data": products, "next_cursor": next_cursor}
