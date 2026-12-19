-- All state changes and audit events are one atomic operation. Redis TIME is authoritative.
local nowparts = redis.call('TIME')
local now = tonumber(nowparts[1]) + tonumber(nowparts[2])/1000000
local mode, ip, actor, reason = ARGV[1], ARGV[2], ARGV[3], ARGV[4]
local ttl, limit = tonumber(ARGV[5]), tonumber(ARGV[6])
local function audit(action, target, who, why, duration)
  redis.call('XADD', KEYS[3], '*', 'action', action, 'ip', target,
    'actor', who, 'reason', why, 'ttl_seconds', tostring(duration), 'time', tostring(now))
end
local function remove(target, who, why)
  if redis.call('SISMEMBER', KEYS[1], target) == 1 then
    audit('unblock', target, who, why, 0)
    redis.call('SREM', KEYS[1], target)
    redis.call('ZREM', KEYS[2], target)
    redis.call('HDEL', KEYS[5], target)
    return 1
  end
  return 0
end
-- Bound cleanup work; an individual expired address is always removed below as well.
for _, target in ipairs(redis.call('ZRANGEBYSCORE', KEYS[2], '-inf', now, 'LIMIT', 0, 1000)) do
  remove(target, 'system:rate-limit', 'expired')
end
local expiry = tonumber(redis.call('ZSCORE', KEYS[2], ip) or '0')
if expiry > 0 and expiry <= now then remove(ip, 'system:rate-limit', 'expired'); expiry = 0 end
if mode == 'unblock' then
  local changed = remove(ip, actor, reason)
  redis.call('DEL', KEYS[6], KEYS[7])
  return changed
end
if mode == 'stats' then
  return {redis.call('GET', KEYS[4]) or '0', redis.call('ZCOUNT', KEYS[2], '(' .. now, '+inf')}
end
if mode == 'list' then
  local rows = {}
  for _, target in ipairs(redis.call('ZRANGEBYSCORE', KEYS[2], '(' .. now, '+inf', 'LIMIT', 0, 1000)) do
    table.insert(rows, {target, redis.call('HGET', KEYS[5], target) or '{}',
      math.ceil(tonumber(redis.call('ZSCORE', KEYS[2], target))-now)})
  end
  return rows
end
if mode == 'check' then
  if redis.call('SISMEMBER', KEYS[1], ip) == 1 and expiry > now then
    return math.ceil(expiry-now)
  end
  local window = reason == 'auth_burst' and KEYS[7] or KEYS[6]
  redis.call('ZREMRANGEBYSCORE', window, '-inf', now-1)
  redis.call('ZADD', window, now, ARGV[7])
  redis.call('EXPIRE', window, 2)
  if redis.call('ZCARD', window) <= limit then return 0 end
end
-- Explicit or deterministic automatic block. No user-controlled reason text enters audit.
audit('block', ip, actor, reason, ttl)
redis.call('SADD', KEYS[1], ip)
redis.call('ZADD', KEYS[2], now+ttl, ip)
redis.call('HSET', KEYS[5], ip, cjson.encode({actor=actor, reason=reason, ttl_seconds=ttl}))
redis.call('INCR', KEYS[4])
return ttl
