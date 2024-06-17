class BaseExcelException(Exception):
    """Базовое исключение сервиса работы с Excel"""


class UploadExcelException(BaseExcelException):
    """Исключение загрузки файла Excel"""

