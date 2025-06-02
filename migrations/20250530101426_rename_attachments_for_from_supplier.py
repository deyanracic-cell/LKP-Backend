from loguru import logger
import os
import uuid
import pathlib
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        """
        Исправление записей в коллекции FormSupplier,
        где path_abs или path_real содержат MIME-типы Excel файлов
        """
        if "form_supplier" not in self.db.list_collection_names():
            return

        # Получить пути
        ROOT_DIR = pathlib.Path(__file__).parent.absolute().parent
        DOCS_URL = "/docs"
        DOCS_DIR = os.getenv("DOCS_DIR", os.path.join(ROOT_DIR, "docs"))
        # SERVER_URL = os.getenv("SERVER_URL", "http://localhost:8000")

        mime_types = [
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ]

        fixed_count = 0
        processed_count = 0

        # Поиск всех анкет с файлами
        cursor = self.db.form_supplier.find({"fourth_step.file_list": {"$exists": True, "$ne": None}})
        
        for form in cursor:
            form_updated = False
            fourth_step = form.get("fourth_step", {})
            file_list = fourth_step.get("file_list", [])
            
            for file_idx, file_data in enumerate(file_list):
                processed_count += 1
                path_abs = file_data.get("path_abs", "")
                path_real = file_data.get("path_real", "")
                file_user_name = file_data.get("file_user_name", "")
                
                if "vnd." in path_abs and file_user_name:

                    cur_file_names = path_abs.split("/docs/")
                    server_url = cur_file_names[0]

                    cur_uuid = cur_file_names[1].split(".")[0]

                    new_filename = f"{cur_uuid}.{file_user_name}"

                    rel_url = "/".join((DOCS_URL, new_filename))
                    new_abs_url = f"{server_url}{rel_url}"
                    new_file_path = f"{DOCS_DIR}/{new_filename}"

                    user_rel_url = "/".join((DOCS_URL, file_user_name))
                    new_user_abs_url = f"{server_url}{user_rel_url}"

                    old_file_found = os.path.exists(path_real)
                    if old_file_found:
                        try:
                            if os.path.exists(path_real):
                                os.rename(path_real, new_file_path)
                        except Exception as e:
                            logger.error(f"Предупреждение: Не удалось переименовать файл {path_real} в {new_file_path}: {e}")

                    file_list[file_idx]["path_abs"] = new_abs_url
                    file_list[file_idx]["path_real"] = new_file_path
                    file_list[file_idx]["path_user"] = new_user_abs_url

                    form_updated = True
                    fixed_count += 1

                    logger.info(f"Исправлен файл '{file_user_name}' в анкете {form['_id']}")
                    logger.info(f"  Новые пути - abs: {new_abs_url}")
                    logger.info(f"               real: {new_file_path}")
                    if old_file_found:
                        logger.info(f"  Физический файл переименован в: {new_filename}")
                    else:
                        logger.info(f"  Физический файл не найден, обновлены только метаданные")

            # Сохранить изменения в документе
            if form_updated:
                self.db.form_supplier.update_one(
                    {"_id": form["_id"]},
                    {"$set": {"fourth_step.file_list": file_list}}
                )
        
        logger.info(f"Миграция завершена: обработано {processed_count} файлов, исправлено {fixed_count} некорректных записей")

    def downgrade(self):
       pass
