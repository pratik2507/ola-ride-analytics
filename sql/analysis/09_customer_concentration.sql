-- How much revenue comes from the most valuable customers? (decile 1 = top 10%)
WITH c AS (SELECT customer_id, COUNT(*) AS rides, SUM(fare) AS revenue FROM v_rides WHERE is_completed GROUP BY customer_id),
d AS (SELECT *, NTILE(10) OVER (ORDER BY revenue DESC) AS decile FROM c)
SELECT decile, COUNT(*) AS customers, SUM(rides) AS rides, SUM(revenue) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)                   AS revenue_share_pct,
       ROUND(100.0 * SUM(SUM(revenue)) OVER (ORDER BY decile) / SUM(SUM(revenue)) OVER (), 1) AS cumulative_pct
FROM d GROUP BY decile ORDER BY decile;
