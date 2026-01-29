import time
from typing import Callable, TypeVar


T = TypeVar("T")

def retry(
    fn: Callable[[], T],
    attempts: int = 3,
    base_delay: float = 1.0,
    backoff: float = 2.0,
    on_retry=None,
) -> T:
    last_exc = None
    delay = base_delay

    for i in range(1, attempts + 1):
        try:
            return fn()
        except Exception as e:
            last_exc = e
            if i == attempts:
                break
            if on_retry:
                on_retry(i, e, delay)
            time.sleep(delay)
            delay *= backoff
    raise last_exc