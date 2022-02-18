
class RegisterWithoutStatusException(Exception):
    """Если у заявки нет status"""
    pass


class RegisterWithoutIdException(Exception):
    """Если у заявки нет id"""
    pass
