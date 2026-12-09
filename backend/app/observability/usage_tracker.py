"""Accurate cost calculation requires provider usage + a versioned price table."""
from dataclasses import dataclass

@dataclass(frozen=True)
class TokenUsage:
    model: str
    input_tokens: int
    output_tokens: int

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens
