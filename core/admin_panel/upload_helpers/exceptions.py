class UploadException(Exception):
    """Исключение для ошибок загрузки файлов"""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class FileUploadError(UploadException):
    """Ошибка загрузки файла"""

    def __init__(self, message: str):
        super().__init__(message)


class SaveFileError(UploadException):
    """Ошибка сохранения файла"""

    def __init__(self, message: str):
        super().__init__(message)
