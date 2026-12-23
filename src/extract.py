from typing import Any
import requests

COINGECKO_SIMPLE_PRICE_URL = "https://api.coingecko.com/api/v3/simple/price"

DEFAULT_ASSETS: dict[Any, Any] = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "usdt": "USDT",
    "gram": "GRAM",
}

def fetch_prices(
        asset_ids: list[str],
        vs_currency: str = "usd",
        timeout_seconds: int = 10,
) -> dict[str, Any]:
    if not asset_ids:
        raise ValueError("asset_ids cannot be empty")

    params = {
        "ids": ",".join(asset_ids),
        "vs_currencies": vs_currency.lower(),
        "include_last_updated_at": "true",
    }

    response = requests.get(
        COINGECKO_SIMPLE_PRICE_URL,
        params=params,
        timeout=timeout_seconds,
    )
    response.raise_for_status()

    data = response.json()
    if not isinstance(data, dict) or not data:
        raise ValueError("data cannot be empty")
    return data