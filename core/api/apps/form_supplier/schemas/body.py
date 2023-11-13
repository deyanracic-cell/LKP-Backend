from fastapi import File, UploadFile, Form
from pydantic import BaseModel, Field
from typing import Optional, List




class FormSupplierFileAdd(BaseModel):
    name: str = Form(...)
    file: UploadFile = File(...)
    # file:UploadFile
    # extension: str = Field(description="Расширение", alias="extension")
    # name: str
    # data: str = Field(description="Документ", alias="data")
    # user_uuid: str = Field(description="Идентификатор пользователя", alias="userUuid")