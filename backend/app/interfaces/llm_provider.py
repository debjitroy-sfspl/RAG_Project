
from abc import ABC, abstractmethod


class LLMProvider(ABC):

    @abstractmethod
    def generate_answer(self, question: str, context: str, history: str = "") -> str:
        pass
