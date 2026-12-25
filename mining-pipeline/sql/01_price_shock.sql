-- 01_price_shock.sql
-- QUESTION THIS ANSWERS: how much did the world price of each commodity rise
-- in the boom, compared with just before it?
--
-- Working choice (can be changed in one place, here):
--   "before" = the 36 months of 2000 to 2002
--   "boom"   = the 108 months of 2003 to 2011
--   shock    = natural log of (average boom price / average before price)
--
-- Why a log ratio? ln(boom/before) is roughly the percentage rise for small
-- changes and treats rises and falls evenly. A shock of 0.69 means the price
-- doubled, because ln(2) = 0.69.
--
-- Prices are in nominal US dollars (not adjusted for inflation). Inflation
-- pushes every commodity up by the same amount, so it does not change which
-- commodity rose MORE than another, and that ranking is all the exposure
-- measure uses.

DROP TABLE IF EXISTS price_shock;

CREATE TABLE price_shock AS
WITH before AS (            -- step 1: average price just before the boom
    SELECT price_series,
           AVG(price_usd) AS avg_price_before,
           COUNT(*)       AS months_before
    FROM prices_monthly
    WHERE year BETWEEN 2000 AND 2002
    GROUP BY price_series
),
boom AS (                   -- step 2: average price during the boom
    SELECT price_series,
           AVG(price_usd) AS avg_price_boom,
           COUNT(*)       AS months_boom
    FROM prices_monthly
    WHERE year BETWEEN 2003 AND 2011
    GROUP BY price_series
)
SELECT b.price_series,
       b.avg_price_before,
       m.avg_price_boom,
       m.avg_price_boom / b.avg_price_before      AS price_ratio,
       LN(m.avg_price_boom / b.avg_price_before)  AS price_shock,
       b.months_before,
       m.months_boom
FROM before AS b
JOIN boom   AS m USING (price_series)
-- Only keep series with a price in every month of both windows, so no
-- average is built on a partial period.
WHERE b.months_before = 36 AND m.months_boom = 108;
