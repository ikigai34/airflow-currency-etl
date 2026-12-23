from typing import Any
from psycopg2.extensions import connection

UPSERT_PRICES = """
INSERT INTO crypto_prices (
    asset_id, symbol, quote_cur, price, price_date, updated_at_utc
)
VALUES (
    %(asset_id)s, %(symbol)s, %(quote_cur)s, %(price)s,
    %(price_date)s, %(updated_at_utc)s
)
ON CONFLICT (symbol, quote_cur, price_date) DO UPDATE
SET asset_id = EXCLUDED.asset_id,
    price = EXCLUDED.price,
    updated_at_utc = EXCLUDED.updated_at_utc,
    loaded_at_utc = NOW()
WHERE EXCLUDED.updated_at_utc > crypto_prices.updated_at_utc
"""

def load_prices(conn: connection, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with conn:
        with conn.cursor() as cursor:
            cursor.executemany(UPSERT_PRICES, rows)
