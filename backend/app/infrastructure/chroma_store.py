
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

from app.core.config import settings
from app.interfaces.vector_store import VectorStore


class ChromaVectorStore(VectorStore):
    def __init__(self):
        embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model
        )

        self.vectorstore = Chroma(
            collection_name=settings.chroma_collection,
            embedding_function=embeddings,
            persist_directory=str(settings.chroma_directory)
        )

    def add_documents(self, documents: list[Document]) -> None:
        if documents:
            self.vectorstore.add_documents(documents)

    def search(self, question: str, k: int) -> list[Document]:
        return self.vectorstore.similarity_search(
            query=question,
            k=k
        )

    def delete_document(self, document_id: str) -> None:
        self.vectorstore.delete(where={"document_id": document_id})
