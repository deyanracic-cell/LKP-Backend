import logging
import os
import pathlib
import re

from mongodb_migrations.base import BaseMigration

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class Migration(BaseMigration):
    def upgrade(self):
        """
        Миграция для нормализации имен файлов в коллекции FormSupplier.
        Убирает все символы после UUID в имени файла и добавляет расширение из file_user_name.

        Правило: UUID + расширение из оригинального файла (path_user/file_user_name)
        Пример: 550e8400-e29b-41d4-a716-446655440000_extra_text.tmp -> 550e8400-e29b-41d4-a716-446655440000.pdf
        """
        if "form_supplier" not in self.db.list_collection_names():
            logger.warning("Коллекция form_supplier не найдена, пропускаем миграцию")
            return

        # Получить пути
        ROOT_DIR = pathlib.Path(__file__).parent.absolute().parent
        DOCS_URL = "/docs"
        DOCS_DIR = os.getenv("DOCS_DIR", os.path.join(ROOT_DIR, "docs"))

        # Регулярное выражение для UUID v4
        UUID_PATTERN = re.compile(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", re.IGNORECASE)

        processed_count = 0
        migrated_count = 0
        error_count = 0

        logger.info("=== Начинаем миграцию нормализации имен файлов ===")

        # Поиск всех анкет с файлами
        cursor = self.db.form_supplier.find({"fourth_step.file_list": {"$exists": True, "$ne": None}})

        for form in cursor:
            form_updated = False
            fourth_step = form.get("fourth_step", {})
            file_list = fourth_step.get("file_list", [])

            for file_idx, file_data in enumerate(file_list):
                processed_count += 1

                # Получаем данные файла
                path_abs = file_data.get("path_abs", "")
                path_user = file_data.get("path_user", "")
                code_file = file_data.get("code_file", "")

                if not path_abs or not path_user:
                    logger.warning(f"Пропускаем файл без path_abs или path_user в анкете {form['_id']}")
                    continue

                # Извлекаем текущее имя файла из path_abs
                current_filename = ""
                if "/docs/" in path_abs:
                    parts = path_abs.split("/docs/")
                    if len(parts) > 1:
                        current_filename = parts[-1]
                        server_url = parts[0]
                    else:
                        logger.warning(f"Некорректный path_abs: {path_abs}")
                        continue
                else:
                    logger.warning(f"Некорректный формат path_abs (нет /docs/): {path_abs}")
                    continue

                # Извлекаем UUID из текущего имени файла
                uuid_match = UUID_PATTERN.search(current_filename)
                if not uuid_match:
                    logger.warning(f"UUID не найден в файле: {current_filename}")
                    continue

                uuid_part = uuid_match.group(1)

                # Извлекаем расширение из path_user (пользовательского пути)
                extension = ""
                if path_user and "." in path_user:
                    # Извлекаем имя файла из URL path_user
                    user_filename = path_user.split("/")[-1] if "/" in path_user else path_user
                    if "." in user_filename:
                        extension = "." + user_filename.split(".")[-1].lower()
                        logger.debug(f"Найдено расширение '{extension}' из path_user: {path_user}")
                    else:
                        logger.warning(f"Не удалось извлечь расширение из path_user: {path_user}")
                else:
                    logger.warning(f"path_user не содержит расширения: {path_user}")

                # Формируем новое имя файла
                new_filename = f"{uuid_part}{extension}"

                # Проверяем, нужно ли переименование
                if current_filename == new_filename:
                    logger.debug(f"Файл {current_filename} уже имеет корректное имя")
                    continue

                # Формируем новые пути
                new_rel_url = "/".join((DOCS_URL, new_filename))
                new_abs_url = f"{server_url}{new_rel_url}"
                new_file_path = os.path.join(DOCS_DIR, new_filename)

                # Переименовываем физический файл на диске
                # Ищем файл в локальной папке docs, а не по path_real из БД
                old_file_path = os.path.join(DOCS_DIR, current_filename)
                file_renamed = False

                try:
                    if os.path.exists(old_file_path):
                        # Проверяем, не существует ли уже файл с новым именем
                        if os.path.exists(new_file_path):
                            logger.warning(f"Файл {new_file_path} уже существует, пропускаем переименование")
                            error_count += 1
                            continue

                        # Переименовываем файл
                        os.rename(old_file_path, new_file_path)
                        file_renamed = True
                        logger.info(f"Файл переименован: {current_filename} -> {new_filename}")
                    else:
                        logger.warning(f"Физический файл не найден: {old_file_path}")
                        # Продолжаем миграцию метаданных даже если файл не найден

                except Exception as e:
                    logger.error(f"Ошибка переименования файла {old_file_path} -> {new_file_path}: {e}")
                    error_count += 1
                    continue

                # Обновляем метаданные в базе данных
                file_list[file_idx]["path_abs"] = new_abs_url
                file_list[file_idx]["path_real"] = new_file_path

                form_updated = True
                migrated_count += 1

                logger.info(f"Обновлены метаданные файла в анкете {form['_id']} (код: {code_file})")
                logger.info(f"  Старое имя: {current_filename}")
                logger.info(f"  Новое имя: {new_filename}")
                logger.info(f"  Расширение из path_user: {path_user} -> {extension}")
                logger.info(f"  Новый path_abs: {new_abs_url}")
                logger.info(f"  Новый path_real: {new_file_path}")
                if file_renamed:
                    logger.info("  Физический файл успешно переименован")

            # Сохраняем изменения в документе
            if form_updated:
                try:
                    self.db.form_supplier.update_one(
                        {"_id": form["_id"]}, {"$set": {"fourth_step.file_list": file_list}}
                    )
                    logger.debug(f"Обновлена анкета {form['_id']}")
                except Exception as e:
                    logger.error(f"Ошибка обновления анкеты {form['_id']}: {e}")
                    error_count += 1

        logger.info("=== Миграция нормализации имен файлов завершена ===")
        logger.info("Статистика:")
        logger.info(f"    Обработано файлов: {processed_count}")
        logger.info(f"    Мигрировано файлов: {migrated_count}")
        logger.info(f"    Ошибок: {error_count}")

        if migrated_count > 0:
            logger.info(f"Успешно нормализовано {migrated_count} файлов")
        else:
            logger.info("Файлы для миграции не найдены или уже нормализованы")

    def downgrade(self):
        """
        Откат миграции не поддерживается, так как:
        1. Мы не сохраняем оригинальные имена файлов с лишними символами
        2. Обратное преобразование может привести к конфликтам имен
        3. Нормализация имен является односторонней операцией
        """
        logger.warning("Откат миграции нормализации имен файлов не поддерживается")
        logger.info("Причина: невозможно восстановить оригинальные имена с лишними символами")
