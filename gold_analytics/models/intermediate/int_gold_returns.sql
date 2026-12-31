{{ config(materialized='view') }}

WITH prices AS (

    SELECT
        trading_date,
        close_price,

        LAG(close_price) OVER (
            ORDER BY trading_date
        ) AS previous_close,

        FIRST_VALUE(close_price) OVER (
            ORDER BY trading_date
        ) AS initial_price

    FROM {{ ref('stg_gold_prices') }}

)

SELECT
    trading_date,
    close_price,
    previous_close,

    (close_price / NULLIF(previous_close, 0)) - 1
        AS daily_return,

    (close_price / NULLIF(initial_price, 0)) - 1
        AS cumulative_return

FROM prices