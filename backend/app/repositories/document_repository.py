
import sqlite3
from contextlib import contextmanager

from app.core.config import settings


class DocumentRepository:

    def __init__(self):
        self.database_path = settings.database_path
        self.initialize()

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def create_document(
        self,
        document_id: str,
        filename: str,
        file_path: str
    ):
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO documents
                (document_id, filename, file_path)
                VALUES (?, ?, ?)
                """,
                (document_id, filename, file_path)
            )

    def get_document(self, document_id: str):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE document_id = ?",
                (document_id,)
            ).fetchone()

            return dict(row) if row else None

    def list_documents(self):
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT document_id, filename, created_at
                FROM documents
                ORDER BY created_at DESC
                """
            ).fetchall()

            return [dict(row) for row in rows]

    def delete_document(self, document_id: str) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM documents WHERE document_id = ?",
                (document_id,)
            )

            return cursor.rowcount > 0
