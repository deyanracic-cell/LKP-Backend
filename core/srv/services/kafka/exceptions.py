class BaseKafkaException(Exception):
    """Базовое исключение обмена сообщения через Kafka"""

    pass


class GetMessagesKafkaException(BaseKafkaException):
    """Исключение получения сообщений из Kafka"""

    pass
