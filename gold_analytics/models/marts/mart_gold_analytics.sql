{{ config(materialized='table') }}

WITH metrics AS (

    SELECT
        trading_date,
        close_price,
        daily_return,
        cumulative_return,

        AVG(close_price) OVER (
            ORDER BY trading_date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS moving_avg_20,

        AVG(close_price) OVER (
            ORDER BY trading_date
            ROWS BETWEEN 49 PRECEDING AND CURRENT ROW
        ) AS moving_avg_50,

        STDDEV_SAMP(daily_return) OVER (
            ORDER BY trading_date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) * SQRT(252) AS rolling_volatility_20,

        MAX(close_price) OVER (
            ORDER BY trading_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS running_peak

    FROM {{ ref('int_gold_returns') }}

)

SELECT
    *,
    (close_price / NULLIF(running_peak, 0)) - 1
        AS drawdown

FROM metrics