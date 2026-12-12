from django.conf import settings
from django.utils.crypto import salted_hmac
from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry


RESERVE_ATTEMPT = """
local attempts = tonumber(redis.call('GET', KEYS[1]) or '0')
if attempts >= tonumber(ARGV[1]) then
    return math.max(1, redis.call('TTL', KEYS[1]))
end
if attempts == 0 then
    redis.call('SET', KEYS[1], 1, 'EX', ARGV[2])
else
    redis.call('INCR', KEYS[1])
end
return 0
"""


def reserve_login_attempt(remote_address: str) -> int:
    """Return the retry delay, or zero if an attempt was reserved."""
    address_digest = salted_hmac("climbapp.identity.login", remote_address, algorithm="sha256")
    key = f"climbapp:identity:login:{address_digest.hexdigest()}"
    with Redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=1,
        socket_timeout=1,
        retry=Retry(NoBackoff(), 0),
    ) as client:
        return int(client.eval(RESERVE_ATTEMPT, 1, key, settings.LOGIN_MAX_ATTEMPTS, settings.LOGIN_WINDOW_SECONDS))
