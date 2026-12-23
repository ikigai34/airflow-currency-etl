from contextlib import closing

import pendulum
import psycopg2
from airflow.sdk import Connection, dag, task

from src.extract import fetch_prices
from src.transform import transform_prices
from src.load import load_prices
from src.assets import DEFAULT_ASSETS

QUOTE = "usd"

@dag(
    schedule="0 0 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
)
def currency_etl():
    @task
    def extract():
        return fetch_prices(list(DEFAULT_ASSETS), vs_currency=QUOTE)

    @task
    def transform(payload):
        df = transform_prices(
            payload,
            quote_cur=QUOTE,
            assets_map=DEFAULT_ASSETS,
        )
        return df.to_dict(orient="records")

    @task
    def load(rows):
        db = Connection.get("currency_postgres")

        with closing(psycopg2.connect(
            host=db.host,
            port=db.port,
            dbname=db.schema,
            user=db.login,
            password=db.password,
        )) as conn:
            load_prices(conn, rows)

    payload = extract()
    rows = transform(payload)
    load(rows)

currency_etl()