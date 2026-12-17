
import uuid
from pathlib import Path

from app.core.config import settings
from app.interfaces.document_processor import DocumentProcessor
from app.interfaces.vector_store import VectorStore
from app.repositories.document_repository import DocumentRepository


class DocumentService:

    def __init__(
        self,
        processor: DocumentProcessor,
        vector_store: VectorStore,
        repository: DocumentRepository
    ):
        self.processor = processor
        self.vector_store = vector_store
        self.repository = repository

    def upload_document(self, filename: str, content: bytes):

        if not filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF files are supported.")

        if not content.startswith(b"%PDF"):
            raise ValueError("The uploaded file is not a valid PDF.")

        if not content:
            raise ValueError("The uploaded file is empty.")

        document_id = str(uuid.uuid4())

        file_path = (
            settings.upload_directory / f"{document_id}.pdf"
        )

        try:
            file_path.write_bytes(content)

            chunks = self.processor.process(
                str(file_path),
                document_id,
                filename
            )

            if not chunks:
                raise ValueError("No text chunks were generated.")

            self.vector_store.add_documents(chunks)

            self.repository.create_document(
                document_id,
                filename,
                str(file_path)
            )

            document = self.repository.get_document(document_id)

            return {
                "document": document,
                "chunks_created": len(chunks)
            }

        except Exception:
            # Roll back partially completed vector/file operations.
            try:
                self.vector_store.delete_document(document_id)
            except Exception:
                pass

            file_path.unlink(missing_ok=True)
            raise

    def list_documents(self):
        return self.repository.list_documents()

    def get_document(self, document_id: str):
        return self.repository.get_document(document_id)

    def delete_document(self, document_id: str):

        document = self.repository.get_document(document_id)

        if not document:
            return False

        self.vector_store.delete_document(document_id)
        self.repository.delete_document(document_id)

        Path(document["file_path"]).unlink(missing_ok=True)

        return True
