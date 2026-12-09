-- (a) PENDING transfers older than one hour, with names
SELECT
    t.id,
    c.full_name                        AS customer_name,
    r.full_name                        AS recipient_name,
    printf('%.2f', t.amount_cents / 100.0) AS amount,
    t.created_at
FROM transfers t
JOIN customers  c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < datetime('now', '-1 hour')
ORDER BY t.created_at;

-- (b) This month's totals per customer, excluding FAILED and CANCELLED
SELECT
    c.id,
    c.full_name,
    printf('%.2f', SUM(t.amount_cents) / 100.0) AS total_amount,
    printf('%.2f', SUM(t.fee_cents) / 100.0)    AS total_fees
FROM transfers t
JOIN customers c ON c.id = t.customer_id
WHERE t.created_at >= date('now', 'start of month')
  AND t.status IN ('PENDING', 'PAID')
GROUP BY c.id, c.full_name
ORDER BY SUM(t.amount_cents) DESC;

-- (c) Customers who have never sent a transfer
SELECT c.id, c.full_name, c.email
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM transfers t WHERE t.customer_id = c.id
)
ORDER BY c.full_name;
