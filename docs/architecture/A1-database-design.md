# Database Design — Receipt Digitizer

## ERD (text table diagram showing columns and relationships)

receipts
- id UUID PK DEFAULT gen_random_uuid()
- original_filename TEXT NOT NULL
- image_path TEXT NOT NULL
- enhanced_image_path TEXT NULL
- vendor TEXT NULL
- receipt_date DATE NULL
- currency VARCHAR(3) NULL
- subtotal NUMERIC(10,2) NULL
- tax NUMERIC(10,2) NULL
- total NUMERIC(10,2) NULL
- validation_status VARCHAR(10) NULL
- confidence_scores JSONB NULL
- raw_ocr_text TEXT NULL
- extracted_json JSONB NULL
- created_at TIMESTAMPTZ NOT NULL DEFAULT now()
- updated_at TIMESTAMPTZ NOT NULL DEFAULT now()

receipt_items
- id UUID PK DEFAULT gen_random_uuid()
- receipt_id UUID NOT NULL FK -> receipts.id ON DELETE CASCADE
- description TEXT NOT NULL
- quantity NUMERIC(10,3) NULL
- unit_price NUMERIC(10,2) NULL
- amount NUMERIC(10,2) NOT NULL
- line_order INTEGER NOT NULL

Relationship
- receipts (1) ---- (N) receipt_items via receipt_items.receipt_id

## Table: receipts (every column with type and constraint)

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() |
| original_filename | TEXT | NOT NULL |
| image_path | TEXT | NOT NULL |
| enhanced_image_path | TEXT | NULL |
| vendor | TEXT | NULL |
| receipt_date | DATE | NULL |
| currency | VARCHAR(3) | NULL |
| subtotal | NUMERIC(10,2) | NULL |
| tax | NUMERIC(10,2) | NULL |
| total | NUMERIC(10,2) | NULL |
| validation_status | VARCHAR(10) | NULL |
| confidence_scores | JSONB | NULL |
| raw_ocr_text | TEXT | NULL |
| extracted_json | JSONB | NULL |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() |

## Table: receipt_items (every column with type and constraint)

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, NOT NULL, DEFAULT gen_random_uuid() |
| receipt_id | UUID | NOT NULL, FOREIGN KEY -> receipts.id, ON DELETE CASCADE |
| description | TEXT | NOT NULL |
| quantity | NUMERIC(10,3) | NULL |
| unit_price | NUMERIC(10,2) | NULL |
| amount | NUMERIC(10,2) | NOT NULL |
| line_order | INTEGER | NOT NULL |

## Alembic migration note

- Use PostgreSQL-specific types UUID and JSONB in the migration.
- Ensure pgcrypto is enabled before table creation so gen_random_uuid() is available:
	- CREATE EXTENSION IF NOT EXISTS pgcrypto;
- Set server defaults in migration for UUID primary keys and timestamp columns:
	- server_default=sa.text("gen_random_uuid()") for id columns.
	- server_default=sa.text("now()") for created_at and updated_at.
- Add foreign key constraint from receipt_items.receipt_id to receipts.id with ondelete="CASCADE".

## Supabase connection note

- Supabase runs on PostgreSQL, so this schema is compatible as-is.
- Configure SQLAlchemy URL using the Supabase Postgres connection string (SSL required in most environments).
- Store connection credentials in environment variables (for example DATABASE_URL) and do not commit secrets.
- Ensure Alembic runs against the same Supabase project database used by the FastAPI backend.
