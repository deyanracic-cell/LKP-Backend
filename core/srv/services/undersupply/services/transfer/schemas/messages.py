from core.srv.services.kafka.schemas.messages import KafkaMessageData


class OrderHistoryKafkaMessageData(KafkaMessageData):
    test: str
    test2: str
