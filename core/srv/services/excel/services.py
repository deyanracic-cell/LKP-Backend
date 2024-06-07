import abc
import base64
import dataclasses
import io
from typing import List, Optional, Dict
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import load_workbook

from core.srv.services.core.services import BaseService
from core.srv.services.excel.exceptions import UploadExcelException


class ExcelReaderService(metaclass=abc.ABCMeta):
    """Сервис для загрузки данных из файла Excel"""

    @abc.abstractmethod
    async def read(self, path: str, sheet: Optional[str] = None, load_images: Optional[bool] = False) \
            -> List[Dict[str, any]]:
        """Метод для считывания данных из указанного листа"""

    @abc.abstractmethod
    async def read_base64(self, data: str, sheet: Optional[str] = None, load_images: Optional[bool] = False) \
            -> List[Dict[str, any]]:
        """Метод для считывания данных из указанного листа"""


@dataclasses.dataclass
class ExcelReaderServiceImpl(
    BaseService,
    ExcelReaderService
):
    async def read(self, path, sheet=0, load_images=False):
        return self._read(path, sheet, load_images)

    async def read_base64(self, data, sheet=None, load_images=False):
        i = io.BytesIO(base64.decodebytes(bytes(data, "utf-8")))
        return self._read(i, sheet, load_images)

    def _read(self, file: str | io.BytesIO, sheet: str, load_images: bool):
        try:
            wb = load_workbook(file, read_only=not load_images)
            ws = wb[sheet]

            values = ws.values
            columns = list(values.__next__())
            data = self._to_table(values, columns)

            if load_images:
                images_data = self._get_images(ws, columns)
                for key in images_data.keys():
                    for key_image in images_data[key].keys():
                        data[key - 1][key_image] = images_data[key][key_image]
        except Exception as e:
            raise UploadExcelException(e)

        return data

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
        return dict([(columns[ind], values[ind]) for ind in range(len(columns))])
