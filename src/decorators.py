import logging
import time
from functools import wraps

import requests

logger = logging.getLogger(__name__)


def _calculate_wait_time(
    e: requests.RequestException, delay: float, attempt: int
) -> float:
    if e.response is not None:
        try:
            retry_after = float(e.response.headers.get("Retry-After"))
            if retry_after > 0:
                return retry_after
        except (TypeError, ValueError):
            pass
    return delay * (2 ** (attempt - 1))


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
                    idle_time = _calculate_wait_time(e, delay, attempt)

                except requests.HTTPError as e:
                    status_code = (
                        e.response.status_code if e.response is not None else None
                    )
                    is_retryable = status_code == 429 or (
                        status_code is not None and 500 <= status_code < 600
                    )
                    if not is_retryable:
                        logger.error(f"Status code : {status_code} is non-retryable")
                        raise
                    if attempt == retries:
                        logger.error(
                            f"Function {func.__name__} failed after all attempts"
                        )
                        raise
                    logger.warning(
                        f"HTTP ERROR {status_code} | "
                        f"REASON : {e} | "
                        f"LEFT ATTEMPTS {retries - attempt} / {retries}"
                    )
                    idle_time = _calculate_wait_time(e, delay, attempt)
                logger.info(f"Wait time: {idle_time} seconds")
                time.sleep(idle_time)

        return wrapper

    return decorator
