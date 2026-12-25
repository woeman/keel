-- 02_deposit_exposure.sql
-- QUESTION THIS ANSWERS: for each deposit, how big was the price rise of the
-- commodity it mainly holds?
--
-- This is the building block of the thesis's exposure measure:
--     exposure of an area = (deposits known there before the boom)
--                           x (world price rise of each deposit's commodity)
--
-- TWO HONEST LIMITS, both recorded in the table itself:
--  1. The deposit list is today's, not the pre-2003 list. Deposits found
--     because of the boom are still in it. Column list_vintage says so.
--  2. Deposits are counted, not weighted by size, because the public layer
--     has no size field.

DROP TABLE IF EXISTS deposit_exposure;

CREATE TABLE deposit_exposure AS
SELECT d.deposit_id,
       d.name,
       d.state,
       d.longitude,
       d.latitude,
       d.operating_status,
       c.ga_commodity            AS main_commodity,
       m.price_series,
       m.match_quality,
       s.price_shock,            -- NULL when we have no price for the commodity
       'current list, NOT pre-2003' AS list_vintage
FROM deposits AS d
-- the deposit's main commodity is the one listed first (position = 1)
LEFT JOIN deposit_commodities AS c
       ON c.deposit_id = d.deposit_id AND c.position = 1
-- LEFT JOIN keeps deposits even when no price series matches, so that we can
-- count and report what is left out instead of silently dropping it.
LEFT JOIN commodity_price_map AS m
       ON m.ga_commodity = c.ga_commodity
LEFT JOIN price_shock AS s
       ON s.price_series = m.price_series;
