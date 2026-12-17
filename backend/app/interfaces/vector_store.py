
from abc import ABC, abstractmethod
from langchain_core.documents import Document


class VectorStore(ABC):
    @abstractmethod
    def add_documents(self, documents: list[Document]) -> None:
        pass

    @abstractmethod
    def search(self, question: str, k: int) -> list[Document]:
        pass

    @abstractmethod
    def delete_document(self, document_id: str) -> None:
        pass
