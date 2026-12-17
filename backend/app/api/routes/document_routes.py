
from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from app.schemas.document_schema import (
    DocumentResponse,
    DocumentListResponse,
    DocumentUploadResponse
)

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    request: Request,
    file: UploadFile = File(...)
):
    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 20 MB limit."
        )

    service = request.app.state.document_service

    try:
        result = service.upload_document(
            filename=file.filename or "document.pdf",
            content=content
        )

        return {
            "message": "Document uploaded and processed successfully.",
            **result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the document."
        )

    finally:
        await file.close()


@router.get("", response_model=DocumentListResponse)
def list_documents(request: Request):
    service = request.app.state.document_service

    return {
        "documents": service.list_documents()
    }


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: str, request: Request):
    service = request.app.state.document_service

    document = service.get_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


@router.delete("/{document_id}")
def delete_document(document_id: str, request: Request):
    service = request.app.state.document_service

    try:
        deleted = service.delete_document(document_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        return {
            "message": "Document deleted successfully."
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while deleting the document."
        )
