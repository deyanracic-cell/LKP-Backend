
class OutsourcingException(Exception):
    """Базовая ошибка сервиса"""
    pass


class OutsourcingBadStatusException(OutsourcingException):
    """Проблемные статусы сотрудников"""
    pass
