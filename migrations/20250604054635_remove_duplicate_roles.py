from loguru import logger
from mongodb_migrations.base import BaseMigration
from bson import ObjectId


class Migration(BaseMigration):
    def upgrade(self):
        """Миграция для нормализации и дедупликации ролей"""
        logger.info("Начало миграции ролей...")
        
        # Шаг 1: Нормализовать типы данных в полях roles
        self._normalize_data_types()
        
        # Шаг 2: Дедупликация ролей
        duplicates_removed = self._deduplicate_roles()
        
        # Шаг 3: Удалить неиспользуемые роли
        unused_removed = self._cleanup_unused_roles()
        
        logger.info(f"Миграция завершена. Дубликатов удалено: {duplicates_removed}, неиспользуемых: {unused_removed}")

    def _normalize_data_types(self):
        """Нормализация типов данных к ObjectId"""
        logger.info("Нормализация типов данных...")
        
        # Нормализовать User.roles - строки в массиве
        for user in self.db.user.find({"roles": {"$exists": True}}):
            if user.get("roles"):
                normalized_roles = []
                for role in user["roles"]:
                    if isinstance(role, str) and ObjectId.is_valid(role):
                        normalized_roles.append(ObjectId(role))
                    elif isinstance(role, ObjectId):
                        normalized_roles.append(role)
                
                if normalized_roles != user["roles"]:
                    self.db.user.update_one(
                        {"_id": user["_id"]},
                        {"$set": {"roles": normalized_roles}}
                    )
        
        # Нормализовать Service.roles
        for service in self.db.service.find({"roles": {"$exists": True}}):
            if service.get("roles"):
                normalized_roles = []
                for role in service["roles"]:
                    if isinstance(role, str) and ObjectId.is_valid(role):
                        normalized_roles.append(ObjectId(role))
                    elif isinstance(role, ObjectId):
                        normalized_roles.append(role)
                
                if normalized_roles != service["roles"]:
                    self.db.service.update_one(
                        {"_id": service["_id"]},
                        {"$set": {"roles": normalized_roles}}
                    )
        
        # Нормализовать Role.access
        for role in self.db.role.find({"access": {"$exists": True}}):
            if role.get("access"):
                normalized_access = []
                for perm in role["access"]:
                    if isinstance(perm, str) and ObjectId.is_valid(perm):
                        normalized_access.append(ObjectId(perm))
                    elif isinstance(perm, ObjectId):
                        normalized_access.append(perm)
                
                if normalized_access != role["access"]:
                    self.db.role.update_one(
                        {"_id": role["_id"]},
                        {"$set": {"access": normalized_access}}
                    )
        
        logger.info("Нормализация завершена")

    def _deduplicate_roles(self):
        """Дедупликация ролей по имени"""
        logger.info("Дедупликация ролей...")
        
        total_removed = 0
        
        # Группировать роли по имени
        role_groups = {}
        for role in self.db.role.find():
            name = role["name"]
            if name not in role_groups:
                role_groups[name] = []
            role_groups[name].append(role)
        
        # Обработать дубликаты
        for name, roles in role_groups.items():
            if len(roles) <= 1:
                continue
            
            logger.info(f"Найдено {len(roles)} дубликатов роли '{name}'")
            
            # Выбрать главную роль (с максимальным количеством прав)
            main_role = max(roles, key=lambda r: len(r.get("access", [])))
            duplicates = [r for r in roles if r["_id"] != main_role["_id"]]
            
            # Объединить права доступа
            all_access = set(main_role.get("access", []))
            for dup in duplicates:
                all_access.update(dup.get("access", []))
            
            # Обновить главную роль
            self.db.role.update_one(
                {"_id": main_role["_id"]},
                {"$set": {"access": list(all_access)}}
            )
            
            # Заменить ссылки на дубликаты в User.roles
            duplicate_ids = [dup["_id"] for dup in duplicates]
            for user in self.db.user.find({"roles": {"$in": duplicate_ids}}):
                new_roles = []
                has_main = False
                
                for role_id in user.get("roles", []):
                    if role_id in duplicate_ids:
                        if not has_main:
                            new_roles.append(main_role["_id"])
                            has_main = True
                    else:
                        new_roles.append(role_id)
                
                self.db.user.update_one(
                    {"_id": user["_id"]},
                    {"$set": {"roles": new_roles}}
                )
            
            # Заменить ссылки на дубликаты в Service.roles
            for service in self.db.service.find({"roles": {"$in": duplicate_ids}}):
                new_roles = []
                has_main = False
                
                for role_id in service.get("roles", []):
                    if role_id in duplicate_ids:
                        if not has_main:
                            new_roles.append(main_role["_id"])
                            has_main = True
                    else:
                        new_roles.append(role_id)
                
                self.db.service.update_one(
                    {"_id": service["_id"]},
                    {"$set": {"roles": new_roles}}
                )
            
            # Удалить дубликаты
            result = self.db.role.delete_many({"_id": {"$in": duplicate_ids}})
            total_removed += result.deleted_count
            logger.info(f"Удалено {result.deleted_count} дубликатов роли '{name}'")
        
        return total_removed

    def _cleanup_unused_roles(self):
        """Удаление неиспользуемых ролей"""
        logger.info("Очистка неиспользуемых ролей...")
        
        # Собрать все используемые role_id
        used_roles = set()
        
        # Из User.roles
        for user in self.db.user.find({"roles": {"$exists": True, "$ne": []}}):
            users_roles = user.get("roles", [])
            if users_roles:
                used_roles.update(users_roles)
        
        # Из Service.roles
        for service in self.db.service.find({"roles": {"$exists": True, "$ne": []}}):
            services_roles = service.get("roles", [])
            if services_roles:
                used_roles.update(services_roles)
        
        # Удалить неиспользуемые роли
        if used_roles:
            result = self.db.role.delete_many({"_id": {"$nin": list(used_roles)}})
            logger.info(f"Удалено {result.deleted_count} неиспользуемых ролей")
            return result.deleted_count
        
        return 0

    def downgrade(self):
        pass
