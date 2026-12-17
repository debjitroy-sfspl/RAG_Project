
import fitz

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.interfaces.document_processor import DocumentProcessor


class PDFProcessor(DocumentProcessor):

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )

    def process(
        self,
        file_path: str,
        document_id: str,
        filename: str
    ) -> list[Document]:

        page_documents = []

        with fitz.open(file_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text().strip()

                if text:
                    page_documents.append(
                        Document(
                            page_content=text,
                            metadata={
                                "document_id": document_id,
                                "filename": filename,
                                "page": page_number
                            }
                        )
                    )

        if not page_documents:
            raise ValueError(
                "No readable text was found in this PDF."
            )

        return self.text_splitter.split_documents(page_documents)
