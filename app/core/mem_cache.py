import logging

import redis
from redis.backoff import ExponentialBackoff
from redis.exceptions import AuthenticationError
from redis.retry import Retry

from app.core.env_config import env_config

logger = logging.getLogger(__name__)

retry = Retry(ExponentialBackoff(), 6)

class RedisManager:
    def __init__(self) -> None:
        """Initialize the secure TLS connection to Redis"""

        self._client = redis.Redis(
            host=env_config.REDIS_HOST,
            port=env_config.REDIS_PORT,
            password=env_config.REDIS_PASSWORD,
            ssl=True,
            ssl_certfile=env_config.REDIS_TLS_CLIENT_CERT,
            ssl_keyfile=env_config.REDIS_TLS_CLIENT_KEY,
            ssl_ca_certs=env_config.REDIS_TLS_CA_CERT,
            decode_responses=True,
            retry=retry,
            health_check_interval=10
        )

    def initialize(self) -> None:
        """Initialize the secure TLS connection to Redis"""
        logger.info("Attempting to initialize secure Redis connection...")

        try:
            self._client.ping()
            logger.info("Secure Redis connection established")
        except AuthenticationError as e:
            logger.error(f"Redis server authentication error: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize Redis connection: {e}")
            raise

    @property
    def client(self) -> redis.Redis:
        return self._client

    def close(self) -> None:
        """Gracefully closes the Redis connection"""
        self._client.close()


# Global instance
redis_cache = RedisManager()

def get_redis_client() -> redis.Redis:
    return redis_cache.client

