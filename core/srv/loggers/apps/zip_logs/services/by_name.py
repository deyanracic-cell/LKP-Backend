import dataclasses
import datetime
import glob
import os
import zipfile
from typing import List, Optional

from core.srv.config import LOGS_DIR, LOG_DATE_PATTERN, LOG_DATETIME_PATTERN
from core.srv.loggers.apps.zip_logs.exceptions import NotFoundRotatedLogFilesException
from core.srv.loggers.apps.zip_logs.services.base import ZipLogsService


@dataclasses.dataclass
class LogFilename:
    """Структура имени лог файла"""

    app_name: str   # имя приложения лог файла
    rotation_data: str  # ротационные данные
    file_format: str    # формат файла

    def to_str(self) -> str:
        return ".".join((self.app_name, self.rotation_data, self.file_format))

    @classmethod
    def parse(cls, filename: str) -> 'LogFilename':
        app_name, rotation_data, file_format = filename.split(".")
        return cls(app_name=app_name, rotation_data=rotation_data, file_format=file_format)


@dataclasses.dataclass
class PathStructure:
    """Структура пути лог файла"""

    root_path: str  # главный путь
    base_path: str  # подпуть, относительно главного пути
    filename: LogFilename   # структура имени лог файла

    def to_str(self) -> str:
        return os.path.join(self.root_path, self.base_path, self.filename.to_str())

    @classmethod
    def parse(cls, path: str, *, root_path: Optional[str] = None) -> 'PathStructure':
        rel_path = os.path.relpath(path, root_path)
        filename = os.path.basename(rel_path)
        base_path = os.path.dirname(rel_path)
        return cls(root_path=root_path, base_path=base_path, filename=LogFilename.parse(filename))


@dataclasses.dataclass(frozen=True)
class Category:
    """
    Категория
    """

    base_path: str
    app_name: str

    @classmethod
    def create_from_path(cls, path: PathStructure) -> 'Category':
        return Category(base_path=path.base_path, app_name=path.filename.app_name)


@dataclasses.dataclass
class CategorizedPathStructure:
    """
    Категоризованная структура путей лог файлов

    Работа сервиса архивации построена по след. правилам:
    1) Создается один архив на одну категорию
    2) Все лог файлы категории сохраняются в этот архив
    """
    category: Category   # категория (base_path из PathStructure + app_name из LogFilename)
    paths: List[PathStructure]


@dataclasses.dataclass
class ZipLogsByNameService(ZipLogsService):
    """
    Архивация логов по их имени
    """

    root_path: str = LOGS_DIR

    # Поиск лог файлов
    glob_pattern: str = "**/*.*.?sv"
    recursive: bool = True

    # Архивация лог файлов
    archive_filename_pattern: str = "{name}-{date}.zip"
    compression: int = zipfile.ZIP_DEFLATED

    date_pattern: str = LOG_DATE_PATTERN
    datetime_pattern: str = LOG_DATETIME_PATTERN

    def _get_raw_log_paths(self) -> List[str]:
        """Найти все лог файлы, соответствующие заданному glob паттерну"""
        return glob.glob(os.path.join(self.root_path, self.glob_pattern), recursive=self.recursive)

    def _get_parsed_raw_log_paths(self, raw_paths: List[str]) -> List[PathStructure]:
        """Замапить все строковые пути лог файлов в схемы `PathStructure`"""
        return [PathStructure.parse(raw_path, root_path=self.root_path) for raw_path in raw_paths]

    def _delete_log_files(self, log_paths: List[str]):
        """Удалить все лог файлы"""
        for log_path in log_paths:
            os.remove(log_path)

    def _get_categorized_log_paths(self, paths: List[PathStructure]) -> List[CategorizedPathStructure]:
        """Замапить все структуры пути логов в категоризованные обертку `CategorizedPathStructure`"""
        temp_categories = {}

        for path in paths:
            category = Category.create_from_path(path)

            if category in temp_categories:
                temp_categories[category].append(path)
            else:
                temp_categories[category] = [path]

        result = [CategorizedPathStructure(category=category, paths=paths)
                  for category, paths in temp_categories.items()]

        return result

    def _archive_categorized_logs(self, categorized_logs: List[CategorizedPathStructure]):
        """Заархивировать все категоризованные логи по принципу один архив на одну категорию"""
        today = datetime.datetime.today()

        for categorized_log in categorized_logs:
            category = categorized_log.category
            paths = categorized_log.paths

            # формирование имени архива и его пути, где date в self.archive_filename_pattern является datetime.date
            archive_name = self.archive_filename_pattern.format(name=category.app_name,
                                                                date=today.strftime(self.date_pattern))
            archive_path = os.path.join(self.root_path, category.base_path, archive_name)

            # если такой архив уже существует, то
            # формирование имени архива и его пути, где date в self.archive_filename_pattern является datetime.datetime
            if os.path.exists(archive_path):
                archive_name = self.archive_filename_pattern.format(name=category.app_name,
                                                                    date=today.strftime(self.datetime_pattern))
                archive_path = os.path.join(self.root_path, category.base_path, archive_name)

            with zipfile.ZipFile(archive_path, mode="w", compression=self.compression) as archive:
                for path in paths:
                    archive.write(path.to_str(), arcname=path.filename.to_str())

    def run(self):
        """
        Заархивировать все логи, а затем удалить их

        :raises NotFoundRotatedLogFilesException: если не было найдено ни одного ротационного лога
        """

        # поиск файлов по glob паттерну
        raw_paths = self._get_raw_log_paths()
        if not raw_paths:
            raise NotFoundRotatedLogFilesException

        # маплю данные в схемы, т.к. так намного легче работать с ними
        paths = self._get_parsed_raw_log_paths(raw_paths)

        # разбиваю по категориям
        categorized_logs = self._get_categorized_log_paths(paths)

        # архивирую все категоризованные логи
        self._archive_categorized_logs(categorized_logs)

        # удаляю все заархивированные логи
        self._delete_log_files(raw_paths)
