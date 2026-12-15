-- funnel.sql - conversion funnel queries (Home -> Search -> Payment -> Confirmation).
-- Each page table lists the users who reached that page.

-- Query 1: Overall funnel - users at each step and conversion from the step before
WITH steps AS (
    SELECT 1 AS step, 'Home'         AS page, COUNT(*) AS users FROM home_page
    UNION ALL SELECT 2, 'Search',             COUNT(*) FROM search_page
    UNION ALL SELECT 3, 'Payment',            COUNT(*) FROM payment_page
    UNION ALL SELECT 4, 'Confirmation',       COUNT(*) FROM payment_confirmation
)
SELECT
    page,
    users,
    ROUND(100.0 * users / LAG(users) OVER (ORDER BY step), 1)          AS pct_of_previous_step,
    ROUND(100.0 * users / FIRST_VALUE(users) OVER (ORDER BY step), 2)  AS pct_of_visitors,
    LAG(users) OVER (ORDER BY step) - users                            AS users_lost
FROM steps
ORDER BY step;

-- Query 2: Funnel by device
SELECT
    u.device,
    COUNT(*)                                                         AS visitors,
    ROUND(100.0 * COUNT(s.user_id) / COUNT(*), 1)                    AS home_to_search_pct,
    ROUND(100.0 * COUNT(p.user_id) / COUNT(s.user_id), 1)            AS search_to_payment_pct,
    ROUND(100.0 * COUNT(c.user_id) / COUNT(p.user_id), 1)            AS payment_to_confirm_pct,
    ROUND(100.0 * COUNT(c.user_id) / COUNT(*), 2)                    AS overall_conversion_pct
FROM users AS u
LEFT JOIN search_page AS s           ON s.user_id = u.user_id
LEFT JOIN payment_page AS p          ON p.user_id = u.user_id
LEFT JOIN payment_confirmation AS c  ON c.user_id = u.user_id
GROUP BY u.device;

-- Query 3: Funnel by device and month - when did things change?
SELECT
    u.device,
    SUBSTR(u.date, 1, 7)                                             AS month,
    COUNT(*)                                                         AS visitors,
    ROUND(100.0 * COUNT(s.user_id) / COUNT(*), 1)                    AS home_to_search_pct,
    ROUND(100.0 * COUNT(p.user_id) / COUNT(s.user_id), 1)            AS search_to_payment_pct,
    ROUND(100.0 * COUNT(c.user_id) / COUNT(p.user_id), 1)            AS payment_to_confirm_pct,
    COUNT(c.user_id)                                                 AS purchases
FROM users AS u
LEFT JOIN search_page AS s           ON s.user_id = u.user_id
LEFT JOIN payment_page AS p          ON p.user_id = u.user_id
LEFT JOIN payment_confirmation AS c  ON c.user_id = u.user_id
GROUP BY u.device, month
ORDER BY u.device, month;

-- Query 4: Funnel by sex
SELECT
    u.sex,
    COUNT(*)                                                         AS visitors,
    ROUND(100.0 * COUNT(s.user_id) / COUNT(*), 1)                    AS home_to_search_pct,
    ROUND(100.0 * COUNT(p.user_id) / COUNT(s.user_id), 1)            AS search_to_payment_pct,
    ROUND(100.0 * COUNT(c.user_id) / COUNT(p.user_id), 1)            AS payment_to_confirm_pct,
    ROUND(100.0 * COUNT(c.user_id) / COUNT(*), 2)                    AS overall_conversion_pct
FROM users AS u
LEFT JOIN search_page AS s           ON s.user_id = u.user_id
LEFT JOIN payment_page AS p          ON p.user_id = u.user_id
LEFT JOIN payment_confirmation AS c  ON c.user_id = u.user_id
GROUP BY u.sex;
