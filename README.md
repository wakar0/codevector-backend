# codevector-backend

A FastAPI backend for browsing and paginating a large product catalog, backed by PostgreSQL.

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Framework   | FastAPI                           |
| ORM         | SQLAlchemy                        |
| Database    | PostgreSQL                        |
| Validation  | Pydantic v2                       |
| Config      | python-dotenv                     |
| Seed data   | Faker                             |
| Server      | Uvicorn                           |

---

## Project Structure

```
codevector-backend/
├── app/
│   ├── main.py        # FastAPI app and routes
│   ├── database.py    # Engine, session, and Base
│   ├── models.py      # SQLAlchemy Product model
│   ├── schemas.py     # Pydantic response schemas
│   └── seed.py        # Database seeding script
└── .env
```

---

## Database Design

### products

| Column     | Type      | Notes                          |
|------------|-----------|--------------------------------|
| id         | UUID      | Primary key, auto-generated    |
| name       | String    | Product name                   |
| category   | String    | Product category               |
| price      | Float     | Product price                  |
| created_at | TIMESTAMP | Set on insert by the database  |
| updated_at | TIMESTAMP | Updated automatically on write |

### Indexes

| Index                                | Columns                    | Purpose                                  |
|--------------------------------------|----------------------------|------------------------------------------|
| `ix_products_created_at_desc`        | `created_at DESC`          | Speeds up sorted pagination              |
| `ix_products_category_created_at_desc` | `category, created_at DESC` | Speeds up category-filtered pagination |

---

## Cursor Pagination

The `GET /products` endpoint uses cursor-based pagination instead of offset pagination.

### How it works

Each response includes a `next_cursor` value. Pass it as a query parameter to fetch the next page. The cursor encodes the `created_at` timestamp and `id` of the last item on the current page as a base64 JSON string.

The query filters rows using a keyset condition:

```sql
WHERE created_at < :cursor_ts
   OR (created_at = :cursor_ts AND id < :cursor_id)
ORDER BY created_at DESC, id DESC
LIMIT 20
```

### Why not offset pagination?

`OFFSET 40000 LIMIT 20` forces PostgreSQL to scan and discard 40,000 rows on every request. Cursor pagination jumps directly to the next position using an index, making every page O(log n) regardless of depth.

### Duplicate prevention

Because pages are anchored to `(created_at, id)` rather than a row count, newly inserted products (which have newer timestamps) never shift existing pages.

---

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL running locally or remotely

### Install dependencies

```bash
pip install fastapi sqlalchemy psycopg2-binary python-dotenv uvicorn faker pydantic
```

### Configure environment

Fill in your PostgreSQL connection string in `.env`:

```
DATABASE_URL=postgresql://<user>:<password>@<host>:<port>/<database>
```

---

## Running the App

```bash
uvicorn app.main:app --reload
```

Tables are created automatically on startup via `Base.metadata.create_all`.

Swagger UI is available at: `http://localhost:8000/docs`

---

## Running the Seed Script

Inserts 200,000 products with random names, categories, prices, and timestamps within the last year. Uses batch inserts of 1,000 rows for performance.

```bash
python app/seed.py
```

Progress is printed per batch:

```
Inserted 1000/200000
Inserted 2000/200000
...
Inserted 200000/200000
```

---

## API Reference

### `GET /products`

Returns the 20 newest products, with optional category filtering and cursor pagination.

#### Query Parameters

| Parameter  | Type   | Required | Description                                              |
|------------|--------|----------|----------------------------------------------------------|
| `category` | string | No       | Filter by category (e.g. `Electronics`, `Books`)         |
| `cursor`   | string | No       | Pagination cursor returned as `next_cursor` in response  |

#### Response

```json
{
  "data": [
    {
      "id": "a1b2c3d4-...",
      "name": "Ergonomic Concrete Chair",
      "category": "Electronics",
      "price": 499.99,
      "created_at": "2024-11-03T10:22:00",
      "updated_at": "2024-11-03T10:22:00"
    }
  ],
  "next_cursor": "eyJjcmVhdGVkX2F0IjogIjIwMjQtMTEtMDNUMTA..."
}
```

`next_cursor` is `null` on the last page.

#### Examples

```bash
# First page
curl http://localhost:8000/products

# Filter by category
curl http://localhost:8000/products?category=Electronics

# Next page
curl "http://localhost:8000/products?cursor=<next_cursor>"

# Combined
curl "http://localhost:8000/products?category=Books&cursor=<next_cursor>"
```

---

## Deployment

### Environment variables

Set `DATABASE_URL` in your deployment environment pointing to a production PostgreSQL instance:

```
DATABASE_URL=postgresql://<user>:<password>@<host>:<port>/<database>
```

### Running with Uvicorn (production)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install fastapi sqlalchemy psycopg2-binary python-dotenv uvicorn pydantic
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

```bash
docker build -t codevector-backend .
docker run -p 8000:8000 --env-file .env codevector-backend
```

### AWS

Recommended services:

- **App**: AWS App Runner or ECS Fargate — runs the Uvicorn container with auto-scaling
- **Database**: Amazon RDS for PostgreSQL — managed, with automated backups and Multi-AZ support
- **Secrets**: AWS Secrets Manager — store and inject `DATABASE_URL` securely at runtime
- **Traffic**: AWS Application Load Balancer — for distributing traffic across multiple app instances
