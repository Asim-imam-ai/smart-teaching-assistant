"""Bounded conversational context; conversations are never mixed between users."""

def history_window(messages: list[dict], max_messages: int = 12, max_chars: int = 12000) -> list[dict]:
    selected: list[dict] = []
    size = 0
    for message in reversed(messages[-max_messages:]):
        if message.get("role") not in {"user", "assistant"}: continue
        content = str(message.get("content", ""))
        if len(content) + size > max_chars: break
        selected.append({"role": message["role"], "content": content})
        size += len(content)
    return list(reversed(selected))
