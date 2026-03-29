from __future__ import annotations

from app.providers.llm.base import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    def generate(self, prompt: str) -> str:
        return (
            "I prioritize explainability over open-ended generation. Based on the available account history, "
            "the strongest drivers are spending concentration, recurring charges, and month-over-month trend changes."
        )
