
from app.interfaces.vector_store import VectorStore
from app.interfaces.llm_provider import LLMProvider
from app.repositories.document_repository import DocumentRepository
from app.core.config import settings


class ChatService:
    def __init__(
        self,
        vector_store: VectorStore,
        llm_provider: LLMProvider,
        repository: DocumentRepository
    ):
        self.vector_store = vector_store
        self.llm_provider = llm_provider
        self.repository = repository

    def ask_question(self, question: str):
        available_documents = self.repository.list_documents()

        if not available_documents:
            raise ValueError("No documents have been uploaded yet.")

        retrieved_documents = self.vector_store.search(
            question=question,
            k=settings.retrieval_k
        )

        if not retrieved_documents:
            raise ValueError("No relevant content was found in the uploaded documents.")

        context_parts = []
        sources = []
        seen_sources = set()

        for doc in retrieved_documents:
            filename = doc.metadata.get("filename", "Unknown")
            page = doc.metadata.get("page", 0)

            context_parts.append(
                f"Source: {filename}, Page: {page}\n"
                f"Content: {doc.page_content}"
            )

            source_key = (filename, page)

            if source_key not in seen_sources:
                sources.append({
                    "filename": filename,
                    "page": page
                })
                seen_sources.add(source_key)

        context = "\n\n".join(context_parts)

        answer = self.llm_provider.generate_answer(
            question=question,
            context=context,
        )

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }
