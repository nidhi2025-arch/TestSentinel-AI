"""Provider-neutral completion contracts."""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Completion:
    text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class Provider(Protocol):
    def complete(self, prompt: str, *, max_tokens: int) -> Completion: ...
