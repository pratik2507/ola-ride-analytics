-- Why rides are cancelled, ranked inside each party.
SELECT cancelled_by, cancel_reason, COUNT(*) AS rides,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY cancelled_by), 1) AS share_of_party_pct,
       RANK() OVER (PARTITION BY cancelled_by ORDER BY COUNT(*) DESC)              AS reason_rank
FROM v_rides WHERE cancelled_by IS NOT NULL
GROUP BY cancelled_by, cancel_reason ORDER BY cancelled_by, reason_rank;
