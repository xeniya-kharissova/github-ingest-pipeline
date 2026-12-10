import logging
from collections.abc import Iterable, Iterator
from itertools import islice
from typing import TypeVar

T = TypeVar("T")
logger = logging.getLogger(__name__)


def chunked(iterable: Iterable[T], batch_size: int = 50) -> Iterator[list[T]]:
    if batch_size <= 0:
        logger.error("Batch size must be > 0")
        raise ValueError("Batch size must be > 0")
    it = iter(iterable)
    while True:
        batch = list(islice(it, batch_size))
        if not batch:
            break
        yield batch
