
class OutsourcingException(Exception):
    """Базовая ошибка сервиса"""
    pass


class OutsourcingBadStatusException(OutsourcingException):
    """Проблемные статусы сотрудников"""
    pass


class OutsourcingManyPassportException(OutsourcingException):
    """Несколько строк с одинаковым паспортом в файле Excel"""
    pass


class OutsourcingErrorCheckBNSException(OutsourcingException):
    """Ошибка при проверке сотрудника в СБ"""
    pass
