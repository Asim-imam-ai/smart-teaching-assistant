from dataclasses import dataclass

@dataclass(frozen=True)
class AgentLimits:
    max_repairs: int = 2
    max_retrieved_chunks: int = 20
    max_history_messages: int = 12
    max_response_chars: int = 16000
