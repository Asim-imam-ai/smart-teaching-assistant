ALLOWED_TRANSITIONS = {"pending": {"approved", "rejected"}, "rejected": {"pending"}, "approved": set()}

def ensure_transition(current: str, target: str) -> None:
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"Invalid approval transition: {current} -> {target}")
