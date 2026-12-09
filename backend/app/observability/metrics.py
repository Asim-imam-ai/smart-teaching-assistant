from collections import Counter
from threading import Lock
_lock = Lock()
_counts: Counter[str] = Counter()

def increment_metric(name: str) -> None:
    with _lock: _counts[name] += 1

def metric_snapshot() -> dict[str, int]:
    with _lock: return dict(_counts)
# Process-local diagnostics only; a production deployment should export OpenTelemetry metrics.
