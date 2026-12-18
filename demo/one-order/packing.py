def setup(db):
    db.execute("CREATE TABLE IF NOT EXISTS dispatch (order_id TEXT NOT NULL)")
    db.commit()


def paid(db, order_id):
    with db:
        db.execute("INSERT INTO dispatch(order_id) VALUES (?)", (order_id,))
