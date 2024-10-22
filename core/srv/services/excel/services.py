import abc
import base64
import dataclasses
import io
from typing import List, Optional, Dict, TypeVar, Type
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import load_workbook
from pydantic import BaseModel

from core.srv.services.core.services import BaseService
from core.srv.services.excel.exceptions import UploadExcelException

T = TypeVar('T', bound=BaseModel)


class ExcelReaderService(metaclass=abc.ABCMeta):
    """Сервис для загрузки данных из файла Excel"""

    @abc.abstractmethod
    async def read(self, path: str,
                   value_type: Type[T],
                   sheet: Optional[str] = None,
                   load_images: Optional[bool] = False) -> List[T]:
        """Метод для считывания данных из указанного листа"""

    @abc.abstractmethod
    async def read_base64(self, data: str,
                          value_type: Type[T],
                          sheet: Optional[str] = None,
                          load_images: Optional[bool] = False) -> List[T]:
        """Метод для считывания данных из указанного листа"""


@dataclasses.dataclass
class ExcelReaderServiceImpl(
    BaseService,
    ExcelReaderService
):
    async def read(self, path, value_type, sheet=0, load_images=False):
        return self._read(path, value_type, sheet, load_images)

    async def read_base64(self, data, value_type, sheet=None, load_images=False):
        i = io.BytesIO(base64.decodebytes(bytes(data, "utf-8")))
        return self._read(i, value_type, sheet, load_images)

    def _read(self, file: str | io.BytesIO, value_type: Type[T], sheet: str, load_images: bool) -> List[T]:
        try:
            wb = load_workbook(file, read_only=not load_images)
            ws = wb[sheet]

            values = ws.values
            columns_excel = list(values.__next__())
            columns = list(value_type.model_fields.keys())
            if len(columns) != len(columns_excel):
                raise UploadExcelException('incorrect column composition')

            data = self._to_table(values, columns)

            if load_images:
                images_data = self._get_images(ws, columns)
                for key in images_data.keys():
                    for key_image in images_data[key].keys():
                        data[key - 1][key_image] = images_data[key][key_image]
        except Exception as e:
            raise UploadExcelException(e)

        return [value_type.model_validate(item) for item in data if self._validate_item(item, columns)]

    @staticmethod
    def _validate_item(item: Dict[str, any], columns: List[str]):
        for col in columns:
            if item[col]:
                return True

        return False

    @staticmethod
    def _get_images(sheet: Worksheet, columns: List[str]):
        images = {}
        sheet_images = sheet._images
        for image in sheet_images:
            row = image.anchor._from.row
            col = image.anchor._from.col
            base64_encoded_data = base64.b64encode(image._data())
            images[row] = {columns[col]: base64_encoded_data.decode('utf-8')}

        return images

    @staticmethod
    def _to_table(data, columns: List[str]) -> List[Dict[str, any]]:
        return list(map(lambda values: ExcelReaderServiceImpl._dict_values(values, columns), data))

    @staticmethod
    def _dict_values(values, columns):
        return dict([(columns[ind], values[ind] if values[ind] is not None else '') for ind in range(len(columns))])
