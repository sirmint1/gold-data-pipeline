{{ config(materialized='view') }}

SELECT
    date AS trading_date,
    open AS open_price,
    high AS high_price,
    low AS low_price,
    close AS close_price,
    adj_close AS adjusted_close_price,
    volume AS trading_volume

FROM {{ source('raw', 'GOLD_PRICES_RAW') }}