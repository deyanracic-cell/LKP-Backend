class FormSupplierException(Exception):
    """Базовая ошибка сервиса"""

    pass


class FormSupplierFileUploadException(Exception):
    """Ошибка валидации файла"""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"{status_code}: {detail}")
