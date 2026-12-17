
from abc import ABC, abstractmethod

from langchain_core.documents import Document


class DocumentProcessor(ABC):

    @abstractmethod
    def process(
        self,
        file_path: str,
        document_id: str,
        filename: str
    ) -> list[Document]:
        pass
