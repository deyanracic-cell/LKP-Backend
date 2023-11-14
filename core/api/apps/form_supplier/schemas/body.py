from typing import Optional

from fastapi import File, UploadFile, Form
from pydantic import BaseModel


class FormSupplierFileAdd(BaseModel):
    file: UploadFile = File(...)
    user_id: str = Form(..., alias='userId'),
    code_file: str = Form(..., alias='codeFile'),
    form_id: str = Form(..., alias='formId'),
    supplier_id: Optional[str] = Form(..., alias='supplierId'),