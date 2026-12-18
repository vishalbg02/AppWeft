The current handler inserts every notification, so redelivery creates a duplicate shipment.

| Event | Current count | Correct count |
|---|---:|---:|
| 1. BLR-1042 | 1 | 1 |
| 2. BLR-1042 (redelivery) | 2 | 1 |
| 3. BLR-1043 | 3 | 2 |

```python
import sqlite3


def setup(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS dispatch (
            order_id TEXT NOT NULL UNIQUE
        )
    """)
    db.commit()


def paid(db, order_id):
    with db:
        db.execute(
            """
            INSERT INTO dispatch(order_id) VALUES (?)
            ON CONFLICT(order_id) DO NOTHING
        """,
            (order_id,),
        )
```

SQLite enforces uniqueness atomically across concurrent deliveries and restarts, ensuring one shipment per `order_id`.

**Existing databases:** `CREATE TABLE IF NOT EXISTS` won't update an existing schema. Back up the database, remove duplicate orders, and create a unique index on `dispatch(order_id)` within a transaction.