CREATE TABLE get_profit_user4242 AS
SELECT symbol, count(*) AS trades,
       sum(CASE WHEN side = 'S' THEN qty * price
                ELSE -qty * price END) AS pnl
FROM trades WHERE user_id = 4242
GROUP BY symbol;
