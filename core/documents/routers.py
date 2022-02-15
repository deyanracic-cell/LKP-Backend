from fastapi import APIRouter
from core.base.schemas.responses import ErrorResponseData
from core.srv.db.mongodb import engine
from .models import Documents
from .schemas.data import DocumentData
from .schemas.responses import DocumentResponseData

router = APIRouter()


@router.get("/{code}",
            responses={
                200: {"model": DocumentResponseData, "description": "Success found document"},
                400: {"model": ErrorResponseData, "description": "Found document error"}
            })
async def get_document(code: str):
    document = await engine.find_one(Documents, Documents.code == code, Documents.enabled == True)
    document = document if document else []
    return DocumentResponseData(data=document)
