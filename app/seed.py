import uuid
import random
from datetime import timezone
from faker import Faker
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import SessionLocal
from app.models import Product

fake = Faker()

CATEGORIES = ["Electronics", "Clothing", "Books", "Toys", "Food", "Sports", "Home", "Beauty"]
TOTAL = 200_000
BATCH_SIZE = 1_000

def seed():
    db = SessionLocal()
    try:
        for offset in range(0, TOTAL, BATCH_SIZE):
            db.bulk_insert_mappings(Product, [
                {
                    "id": uuid.uuid4(),
                    "name": fake.catch_phrase(),
                    "category": random.choice(CATEGORIES),
                    "price": round(random.uniform(1.0, 999.99), 2),
                    "created_at": (created_at := fake.date_time_between(start_date="-1y", tzinfo=timezone.utc)),
                    "updated_at": fake.date_time_between(start_date=created_at, tzinfo=timezone.utc),
                }
                for _ in range(BATCH_SIZE)
            ])
            db.commit()
            print(f"Inserted {min(offset + BATCH_SIZE, TOTAL)}/{TOTAL}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
