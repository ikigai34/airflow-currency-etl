CREATE TABLE IF NOT EXISTS crypto_prices (
    asset_id        VARCHAR(64)     NOT NULL,
    symbol          VARCHAR(16)     NOT NULL,
    quote_cur       VARCHAR(16)     NOT NULL,
    price           NUMERIC(18, 8)  NOT NULL,
    price_date      DATE            NOT NULL,
    updated_at_utc  TIMESTAMPTZ      NOT NULL,
    loaded_at_utc   TIMESTAMPTZ      NOT NULL DEFAULT NOW(),
    CONSTRAINT pk_prices PRIMARY KEY (symbol, quote_cur, price_date),
    CONSTRAINT chk_price_pos CHECK (price>0)
);