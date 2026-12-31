SELECT * FROM raw.gold_prices;


SELECT *
FROM raw.gold_prices
ORDER BY date DESC
LIMIT 10;

SELECT COUNT(*)
FROM raw.gold_prices;

## Gold prices
SELECT *
FROM analytics.stg_gold_prices
ORDER BY trading_date DESC
LIMIT 10;

## Gold returns
SELECT
    trading_date,
    close_price,
    ROUND((daily_return * 100)::numeric, 2)
        AS daily_return_pct,
    ROUND((cumulative_return * 100)::numeric, 2)
        AS cumulative_return_pct
FROM analytics.int_gold_returns
ORDER BY trading_date DESC
LIMIT 15;



SELECT *
FROM analytics.mart_gold_analytics
ORDER BY trading_date DESC
LIMIT 10;


SELECT
    table_schema,
    table_name,
    table_type
FROM information_schema.tables
WHERE table_name = 'mart_gold_analytics';