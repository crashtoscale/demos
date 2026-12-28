-- OUR DEMO: token bucket in one atomic Redis script.
-- KEYS[1] = bucket key; ARGV = capacity, refill per second, now (seconds, float)
local cap, rate, now = tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3])
local b = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local tokens = tonumber(b[1]) or cap          -- new user: full bucket
local ts = tonumber(b[2]) or now
tokens = math.min(cap, tokens + (now - ts) * rate)   -- add tokens for the time that passed
local allowed = 0
if tokens >= 1 then tokens = tokens - 1; allowed = 1 end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'ts', now)
redis.call('EXPIRE', KEYS[1], math.ceil(cap / rate) + 1)
return {allowed, tostring(tokens)}
