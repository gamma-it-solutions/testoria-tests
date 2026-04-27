import logging
import time
from typing import Any, Callable, Tuple


LoggerTuple = Tuple[logging.Logger, Callable]


def wait_until_true(condition: Callable[[], bool], max_wait_time: int = 30,
                    poll_interval: float = 0.5) -> bool:
    deadline = time.time() + max_wait_time
    while time.time() < deadline:
        try:
            if condition():
                return True
        except Exception:
            pass
        time.sleep(poll_interval)
    return False


def unpack_logger(logger: Any) -> LoggerTuple:
    if isinstance(logger, tuple) and len(logger) == 2:
        return logger[0], logger[1]
    if isinstance(logger, logging.Logger):
        return logger, lambda lg, msg: lg.info(msg)
    fallback = logging.getLogger(__name__)
    return fallback, lambda lg, msg: lg.info(msg)


def setup_test_context(setup: Any) -> Any:
    return setup
