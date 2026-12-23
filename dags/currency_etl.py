import psycopg2
from airflow.sdk import Connection, dag, task
from contextlib import closing

from src.extract import fetch_prices
from src.transform import transform_prices
from src.load import load_prices

@dag(schedule=None)
def currency_etl():
    @task
    def extract():
        return fetch_prices(["bitcoin"], vs_currency="usd")

    @task
    def transform(payload):
        df = transform_prices(
            payload,
            quote_cur="usd",
            assets_map={"bitcoin": "BTC"},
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