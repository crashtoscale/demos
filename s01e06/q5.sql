DROP TABLE IF EXISTS get_profit_user4242;   -- so you can run it again
CREATE TABLE get_profit_user4242 AS
SELECT symbol, count(*) AS trades,
       sum(CASE WHEN side = 'S' THEN qty * price
                ELSE -qty * price END) AS pnl
FROM trades WHERE user_id = 4242
GROUP BY symbol;
