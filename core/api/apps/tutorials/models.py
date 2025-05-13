from odmantic import Field, Model


class Tutorial(Model):
    """
    Модель обучающих материалов
    """

    id: str = Field(primary_field=True)
    title: str
    url: str
