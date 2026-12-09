import logging
from contextlib import contextmanager
from time import perf_counter
log = logging.getLogger("app.agent")

@contextmanager
def operation_span(operation: str):
    start = perf_counter()
    try:
        yield
    except Exception:
        log.exception("Agent operation failed", extra={"operation": operation})
        raise
    finally:
        log.info("Agent operation finished", extra={"operation": operation,
                 "duration_ms": round((perf_counter()-start)*1000, 2)})
