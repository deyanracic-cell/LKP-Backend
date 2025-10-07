import io
from typing import List

import pandas as pd
from openpyxl import load_workbook


class FormSupplierValidation:
    REQUIRED_PRICECHANGE_COLUMNS = [
        "Полное наименование товара",
        "Штрихкод",
        "Базовая ед.измерения",
        "Цена с НДС без всех скидок",
        "при отгрузке транспортной компанией поставщика на РЦ Покупателя в Хабаровске",
        "Вложимость в единицу поставки базовых единиц",
        "Предлагаемая отсрочка платежа",
    ]

    @classmethod
    def validate_excel_file(cls, file_content: bytes, filename: str) -> dict:
        """
        Валидация Excel файла из бинарных данных
        """
        try:
            # Проверяем расширение файла
            if not filename.lower().endswith((".xlsx", ".xls")):
                return {"is_valid": False, "error": "Файл должен быть в формате Excel (.xlsx или .xls)"}

            # Получаем все заголовки из файла
            all_headers = cls._get_all_headers_from_bytes(file_content)
            missing_columns, found_columns = cls._check_with_substring_search(all_headers)

            return {
                "is_valid": len(missing_columns) == 0,
                "missing_columns": missing_columns,
                "found_columns": found_columns,
            }

        except Exception as e:
            return {"is_valid": False, "error": f"Ошибка обработки файла: {str(e)}"}

    @classmethod
    def _get_all_headers_from_bytes(cls, file_content: bytes) -> List[str]:
        """Получение всех заголовков из первых 25 строк Excel файла"""
        try:
            # Создаем BytesIO объект из бинарных данных
            excel_bytes_io = io.BytesIO(file_content)

            # Пробуем открыть как xlsx с помощью openpyxl
            try:
                workbook = load_workbook(excel_bytes_io, read_only=True)
                worksheet = workbook.active

                all_headers = []
                for row_num in range(1, 26):  # Первые 25 строк
                    for cell in worksheet[row_num]:
                        if cell.value and str(cell.value).strip():
                            all_headers.append(str(cell.value).strip())

                workbook.close()
                return all_headers

            except Exception as openpyxl_error:
                excel_bytes_io.seek(0)
                try:
                    df = pd.read_excel(excel_bytes_io, nrows=25)
                    all_headers = []
                    for col in df.columns:
                        if pd.notna(col):
                            all_headers.append(str(col).strip())
                    for i in range(min(5, len(df))):
                        for cell in df.iloc[i]:
                            if pd.notna(cell) and str(cell).strip():
                                all_headers.append(str(cell).strip())
                    return all_headers

                except Exception as pandas_error:
                    raise Exception(f"Не удалось прочитать файл как XLSX или XLS: {openpyxl_error}, {pandas_error}")

        except Exception as e:
            raise Exception(f"Ошибка чтения Excel файла: {str(e)}")

    @classmethod
    def _check_with_substring_search(cls, all_headers: List[str]) -> tuple[List[str], List[str]]:
        """Проверка с поиском подстрок"""
        missing_columns = []
        found_columns = []

        all_headers_lower = [header.lower() for header in all_headers]

        for required_column in cls.REQUIRED_PRICECHANGE_COLUMNS:
            required_lower = required_column.lower()
            found = False

            for header_lower in all_headers_lower:
                if required_lower in header_lower:
                    found = True
                    found_columns.append(required_column)
                    break

            if not found:
                missing_columns.append(required_column)

        return missing_columns, found_columns
