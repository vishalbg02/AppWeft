**Review:** The patch is sound. The `UNIQUE` constraint makes SQLite reject a second row for the same `order_id` atomically. `ON CONFLICT … DO NOTHING` requires SQLite 3.24 or later.

**Tests (file-backed DB):**
1. **Replay after restart:** `paid("BLR-1042")`, close, reopen, `setup`, `paid("BLR-1042")` → 1 row.
2. **Same buyer, new order:** `paid("BLR-1042")`, `paid("BLR-1043")` → 2 rows.
3. **Concurrent retries:** 8 threads, each with its own connection (`timeout=5`), call `paid("BLR-1042")` → 1 row, no errors.

**Boundary:** This guarantees one *queue row* per order, not one physical parcel. Downstream dispatch must also be idempotent. Acknowledge the notification only after commit. Existing databases need migration.