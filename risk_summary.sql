SELECT
    customer_id,
    COUNT(*) AS total_txn,
    AVG(amount) AS avg_amount,
    SUM(amount) AS total_amount,
    MAX(amount) AS max_amount,
    SUM(CASE WHEN is_international THEN 1 ELSE 0 END) AS international_txn_count,
    SUM(CASE WHEN suspicious_flag THEN 1 ELSE 0 END) AS suspicious_txn_count,

    COUNT(CASE 
        WHEN timestamp >= (SELECT MAX(timestamp) FROM transactions) - INTERVAL 7 DAY 
        THEN 1 
    END) AS txn_count_7d

FROM transactions
GROUP BY customer_id;
