# StockSmart Entity Relationship Diagram

This ERD is based on the `CREATE TABLE` statements in `database/schema.sql`,
whose table and foreign-key structure matches the checked-in `stocksmart.db`.
It shows declared primary keys, the unique email constraint, and declared
foreign keys. It does not infer relationships from matching column names.

```mermaid
erDiagram
    USERS {
        INTEGER id PK
        TEXT full_name
        TEXT email UK
        TEXT password_hash
        TEXT role
        INTEGER is_locked
    }

    PRODUCTS {
        TEXT sku PK
        TEXT name
        TEXT category
        INTEGER stock_qty
        INTEGER reorder_threshold
        TEXT shelf_location
        REAL unit_price
    }

    ORDERS {
        INTEGER id PK
        INTEGER customer_id FK "nullable"
        TEXT order_type
        TEXT status
        REAL total_amount
        TEXT created_at
    }

    ORDER_ITEMS {
        INTEGER id PK
        INTEGER order_id FK
        TEXT sku FK
        INTEGER quantity
    }

    SUPPLIERS {
        INTEGER id PK
        TEXT name
        TEXT contact_encrypted "nullable"
        TEXT email "nullable"
    }

    PURCHASE_QUOTES {
        INTEGER id PK
        TEXT sku FK
        INTEGER supplier_id FK
        INTEGER requested_qty
        TEXT status
        TEXT created_at
    }

    AUDIT_LOGS {
        INTEGER id PK
        INTEGER user_id FK "nullable"
        TEXT action
        TEXT sku "nullable; not a foreign key"
        INTEGER qty_change "nullable"
        INTEGER flagged_anomaly
        TEXT timestamp
    }

    USERS o|--o{ ORDERS : "optional customer"
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : referenced_by
    PRODUCTS ||--o{ PURCHASE_QUOTES : replenishment_for
    SUPPLIERS ||--o{ PURCHASE_QUOTES : supplier_for
    USERS o|--o{ AUDIT_LOGS : "optional user"
```

## Relationship notes

- `orders.customer_id` and `audit_logs.user_id` are nullable foreign keys to
  `users.id`.
- Every `order_items` row references one order and one product. An order can
  have zero or more item rows according to the schema constraints.
- Every `purchase_quotes` row references one product and one supplier.
- `audit_logs.sku` is a nullable text field without a declared foreign key, so
  no relationship to `products` is drawn for it.
- The schema does not declare cascading delete behavior.
