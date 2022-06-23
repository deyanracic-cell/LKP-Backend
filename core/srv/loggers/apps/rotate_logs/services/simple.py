import dataclasses
import datetime
import os
import re
import shutil
from typing import List, Optional

from core.srv.config import LOGS_DIR
from core.srv.loggers.apps.rotate_logs.exceptions import NotFoundLogFilesException
from core.srv.loggers.apps.rotate_logs.services.base import RotateLogsService


@dataclasses.dataclass
class LogFilename:
    """Структура имени лог файла"""

    app_name: str   # имя приложения лог файла
    file_format: str    # формат файла
    rotation_data: Optional[str] = None  # ротационные данные

    def to_str(self) -> str:
        if self.rotation_data is None:
            data = ".".join((self.app_name, self.file_format))
        else:
            data = ".".join((self.app_name, self.rotation_data, self.file_format))

        return data

    def to_str_with_rotation_data(self) -> str:
        return ".".join((self.app_name, self.rotation_data, self.file_format))

    def to_str_without_rotation_data(self) -> str:
        return ".".join((self.app_name, self.file_format))

    @classmethod
    def parse(cls, filename: str) -> 'LogFilename':
        data = filename.split(".")
        if len(data) == 3:
            app_name, rotation_data, file_format = data
        else:
            rotation_data = None
            app_name, file_format = data

        return cls(app_name=app_name, rotation_data=rotation_data, file_format=file_format)


@dataclasses.dataclass
class PathStructure:
    """Структура пути лог файла"""

    root_path: str  # главный путь
    base_path: str  # подпуть, относительно главного пути
    filename: LogFilename   # структура имени лог файла

    def to_str(self) -> str:
        return os.path.join(self.root_path, self.base_path, self.filename.to_str())

    def to_str_with_rotation_data(self) -> str:
        return os.path.join(self.root_path, self.base_path, self.filename.to_str_with_rotation_data())

    def to_str_without_rotation_data(self) -> str:
        return os.path.join(self.root_path, self.base_path, self.filename.to_str_without_rotation_data())

    @classmethod
    def parse(cls, path: str, *, root_path: Optional[str] = None) -> 'PathStructure':
        rel_path = os.path.relpath(path, root_path)
        filename = os.path.basename(rel_path)
        base_path = os.path.dirname(rel_path)
        return cls(root_path=root_path, base_path=base_path, filename=LogFilename.parse(filename))


@dataclasses.dataclass
class RotateLogsSimpleService(RotateLogsService):
    """
    Сервис ротации логов без условий, с добавлением в имя файла datetime ротации
    """

    root_path: str = LOGS_DIR

    # Поиск лог файлов
    search_pattern: str = r"^(?P<name>[^\.]+)\..sv$"
    search_pattern_re: re.Pattern = dataclasses.field(init=False)

    # Ротация лог файлов
    datetime_pattern: str = "%Y-%m-%d_%H-%M-%S_%f"

    def __post_init__(self):
        self.search_pattern_re = re.compile(self.search_pattern)

    def _scan_dir(self, path: str, *, matched_paths: List[str]):
        with os.scandir(path) as scanner:
            for entry in scanner:
                entry: os.DirEntry
                if entry.is_file() and self.search_pattern_re.match(entry.name):
                    matched_paths.append(entry.path)
                elif entry.is_dir():
                    self._scan_dir(entry.path, matched_paths=matched_paths)

    def _get_raw_log_paths(self) -> List[str]:
        """Найти все лог файлы, соответствующие заданному regex паттерну"""
        matched_paths = []
        self._scan_dir(self.root_path, matched_paths=matched_paths)
        return matched_paths

    def _get_parsed_raw_log_paths(self, raw_paths: List[str]) -> List[PathStructure]:
        """Замапить все строковые пути лог файлов в схемы `PathStructure`"""
        return [PathStructure.parse(raw_path, root_path=self.root_path) for raw_path in raw_paths]

    def _set_rotation_data_to_paths(self, paths: List[PathStructure]):
        today = datetime.datetime.today()
        rotation_data = today.strftime(self.datetime_pattern)

        for path in paths:
            path.filename.rotation_data = rotation_data

    def _rotate_logs(self, paths: List[PathStructure]):
        for path in paths:
            shutil.copyfile(path.to_str_without_rotation_data(), path.to_str_with_rotation_data())
            open(path.to_str_without_rotation_data(), mode='w').close()

    def run(self):
        """
        Произвести ротацию логов

        :raises NotFoundLogFilesException: если не были найдены лог файлы для ротации
        """
        # поиск файлов
        raw_paths = self._get_raw_log_paths()
        if not raw_paths:
            raise NotFoundLogFilesException

        # маплю данные в схемы, т.к. так намного легче работать с ними
        paths = self._get_parsed_raw_log_paths(raw_paths)

        # задаю ротационные данные в схемы
        self._set_rotation_data_to_paths(paths)

        # ротирую логи
        self._rotate_logs(paths)
