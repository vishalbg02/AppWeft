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
