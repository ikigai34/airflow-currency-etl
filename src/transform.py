from datetime import datetime, timezone
from typing import Any
import pandas as pd
from fontTools.varLib.instancer import instantiateItemVariationStore
from numpy.f2py.crackfortran import previous_context

DEFAULS_ASSETS: dict[Any, Any] = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "usdt": "USDT",
    "gram": "GRAM",
}

def transform_prices(
    payload: dict[str, Any],
    quote_cur: str = "usd",
    assets_map: dict[str, str] | None = None,
    prev_prices: dict[str, float] | None = None,
    max_jump_ratio: float = 10.0,
    max_age_seconds: int | None = None,
    now_ts: float | None = None,
) -> pd.DataFrame:
    if not isinstance(payload, dict) or not payload:
        raise ValueError("payload cannot be empty")

    mapping = assets_map if assets_map else DEFAULS_ASSETS
    quote = quote_cur.lower()
    current_ts = now_ts if now_ts is not None else datetime.now(timezone.utc).timestamp()

    rows: list[dict[str, Any]] = []

    for asset_id, symbol in mapping.items():
        raw_item = payload.get(asset_id)
        if not isinstance(raw_item, dict) or quote not in raw_item:
            raise ValueError(f"missing data for {symbol}")
        raw_price = raw_item.get(quote)
        if raw_price is None or isinstance(raw_price, bool):
            raise ValueError(f"invalid {symbol} price")

        try:
            price=float(raw_price)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid price for {symbol} (not transformed)")

        if pd.isna(price) or price <= 0:
            raise ValueError(f"invalid price for {symbol} (must ba more than 0)")

        updated_at = raw_item.get("last_updated_at")
        if updated_at is not None:
            try:
                ts = float(updated_at)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid last_updated_at for {symbol}")

            if max_age_seconds is not None and (current_ts - ts) > max_age_seconds:
                raise ValueError(f"{symbol} has expired")

            price_dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        else:
            price_dt = datetime.fromtimestamp(current_ts, tz=timezone.utc)

        if prev_prices and symbol in prev_prices:
            prev = prev_prices[symbol]
            if prev > 0 and (price > prev * max_jump_ratio or price < prev / max_jump_ratio):
                raise ValueError(f"anomal price jump for {symbol} ({prev} -> {price})")

        rows.append(
            {
                "asset_id": asset_id,
                "symbol": symbol,
                "quote_currency": quote.upper(),
                "price": round(price, 8),
                "price_date": price_dt.strftime("%Y-%m-%d"),
                "updated_at_utc": price_dt.isoformat(),
            }
        )

    df = pd.DataFrame(rows)
    if df.empty or df[["symbol", "price", "price_date"]].isna().any().any():
        raise ValueError(f"missing data for {symbol} (dataframe is empty or none")

    return df