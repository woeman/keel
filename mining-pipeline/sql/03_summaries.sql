-- 03_summaries.sql
-- Small summary tables for the charts and for checking our work.

-- (a) How many deposits could be matched to a price, and how many could not?
DROP TABLE IF EXISTS summary_match_coverage;
CREATE TABLE summary_match_coverage AS
SELECT COALESCE(main_commodity, '(no commodity listed)') AS main_commodity,
       price_series,
       match_quality,
       COUNT(*) AS deposits
FROM deposit_exposure
GROUP BY 1, 2, 3
ORDER BY deposits DESC;

-- (b) Deposits by state and matched price series, with that series' shock.
DROP TABLE IF EXISTS summary_state_commodity;
CREATE TABLE summary_state_commodity AS
SELECT state,
       price_series,
       COUNT(*)         AS deposits,
       MIN(price_shock) AS price_shock   -- same value on every row of a series
FROM deposit_exposure
WHERE price_shock IS NOT NULL AND state IS NOT NULL
GROUP BY state, price_series
ORDER BY state, deposits DESC;

-- (c) Yearly average price, indexed so that the 2000-2002 average = 100.
--     Used for the price chart.
DROP TABLE IF EXISTS prices_yearly_indexed;
CREATE TABLE prices_yearly_indexed AS
SELECT p.price_series,
       p.year,
       AVG(p.price_usd)                              AS avg_price_usd,
       100.0 * AVG(p.price_usd) / s.avg_price_before AS index_2000_02
FROM prices_monthly AS p
JOIN price_shock    AS s USING (price_series)
WHERE p.year BETWEEN 1995 AND 2015
GROUP BY p.price_series, p.year
HAVING COUNT(*) = 12;      -- full years only
