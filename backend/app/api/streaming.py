"""Safe SSE encoding for already-persisted conversation events."""
import json

def sse_event(event: str, payload: dict, event_id: str | None = None) -> str:
    # JSON escapes newlines and prevents event-stream frame injection.
    lines = []
    if event_id:
        lines.append(f"id: {event_id.replace(chr(10), '')}")
    lines += [f"event: {event}", f"data: {json.dumps(payload, ensure_ascii=False, default=str)}", ""]
    return "\n".join(lines) + "\n"
