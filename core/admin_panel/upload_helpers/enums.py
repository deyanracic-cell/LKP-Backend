from enum import Enum
from typing import Dict, List


class FileType(str, Enum):
    """Перечисление типов файлов"""

    PDF = "pdf"
    EXCEL = "excel"
    IMAGE = "image"
    WORD = "word"
    OTHER = "other"

    @classmethod
    def get_extensions(cls) -> Dict[str, List[str]]:
        """Возвращает словарь допустимых расширений для каждого типа файла"""
        return {
            cls.PDF: ["pdf"],
            cls.EXCEL: ["xlsx", "xls"],
            cls.IMAGE: ["jpg", "jpeg", "png", "gif", "webp"],
            cls.WORD: ["doc", "docx"],
            cls.OTHER: [],
        }

    @classmethod
    def get_content_types(cls) -> Dict[str, List[str]]:
        """Возвращает словарь допустимых MIME-типов для каждого типа файла"""
        return {
            cls.PDF: ["application/pdf"],
            cls.EXCEL: [
                "application/vnd.ms-excel",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ],
            cls.IMAGE: ["image/jpeg", "image/png", "image/gif", "image/webp"],
            cls.WORD: ["application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"],
            cls.OTHER: [],
        }


class SourceType(str, Enum):
    """Перечисление типов сущностей"""

    INSTRUCTION = "instruction"
    DOCUMENT = "document"
    COMMERCIAL_OFFER = "commercial_offer"
    STANDARD_FORM = "standard_form"
    BANNER = "banner"

    @classmethod
    def get_allowed_file_types(cls) -> Dict[str, List[str]]:
        """Возвращает словарь допустимых типов файлов для каждого типа сущности"""
        return {
            cls.INSTRUCTION: [FileType.PDF, FileType.EXCEL, FileType.IMAGE],
            cls.DOCUMENT: [FileType.PDF, FileType.WORD, FileType.EXCEL, FileType.IMAGE, FileType.OTHER],
            cls.COMMERCIAL_OFFER: [FileType.PDF],
            cls.STANDARD_FORM: [FileType.PDF, FileType.WORD],
            cls.BANNER: [FileType.PDF, FileType.WORD, FileType.EXCEL, FileType.IMAGE, FileType.OTHER],
        }
