import logging
import time
from functools import wraps

import requests

logger = logging.getLogger(__name__)


def retry(retries: int = 3, delay: float = 2.00):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, retries + 1):
                try:
                    result = func(*args, **kwargs)
                    return result
                except (requests.ConnectionError, requests.Timeout) as e:
                    logger.warning(
                        f"FAILED TO CONNECT SERVER | "
                        f"REASON : {e} | "
                        f"LEFT ATTEMPTS {retries - attempt} / {retries}"
                    )

                    if attempt == retries:
                        logger.error(
                            f"Function {func.__name__} failed after all attempts"
                        )
                        raise
                    
                    idle_time = delay * (2 ** (attempt - 1))
                    logger.info(f"Wait time: {idle_time} seconds")
                    time.sleep(idle_time)

        return wrapper

    return decorator
