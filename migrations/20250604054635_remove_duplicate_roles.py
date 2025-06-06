from loguru import logger
from mongodb_migrations.base import BaseMigration
from bson import ObjectId
from collections import defaultdict


class Migration(BaseMigration):
    def upgrade(self):
        """Оптимизированная миграция для нормализации и дедупликации ролей и прав"""
        logger.info("Начало оптимизированной миграции ролей и прав...")
        
        # Сбор статистики перед началом
        stats = self._collect_initial_stats()
        logger.info(f"Начальное состояние: {stats}")
        
        # Шаг 1: Нормализация типов данных
        self._normalize_all_types()
        
        # Шаг 2: Дедупликация permissions
        perms_removed = self._deduplicate_permissions()
        
        # Шаг 3: Дедупликация ролей с учетом объединенных permissions
        roles_removed = self._deduplicate_roles()
        
        # Шаг 4: Очистка неиспользуемых объектов
        unused_removed = self._cleanup_unused()
        
        final_stats = self._collect_initial_stats()
        logger.info(f"Миграция завершена. Permissions удалено: {perms_removed}, Roles удалено: {roles_removed}, Неиспользуемых: {unused_removed}")
        logger.info(f"Финальное состояние: {final_stats}")

    def _collect_initial_stats(self):
        """Сбор статистики по коллекциям"""
        return {
            "users": self.db.user.count_documents({}),
            "services": self.db.service.count_documents({}),
            "roles": self.db.role.count_documents({}),
            "permissions": self.db.permission.count_documents({})
        }

    def _normalize_all_types(self):
        """Массовая нормализация типов данных через aggregation"""
        logger.info("Нормализация типов данных...")
        
        # Нормализация User.roles
        user_pipeline = [
            {"$match": {"roles": {"$exists": True, "$ne": []}}},
            {"$addFields": {
                "roles": {
                    "$map": {
                        "input": "$roles",
                        "as": "role",
                        "in": {
                            "$cond": {
                                "if": {"$eq": [{"$type": "$$role"}, "string"]},
                                "then": {"$toObjectId": "$$role"},
                                "else": "$$role"
                            }
                        }
                    }
                }
            }},
            {"$merge": {"into": "user", "whenMatched": "replace"}}
        ]
        list(self.db.user.aggregate(user_pipeline))
        
        # Нормализация Service.roles
        service_pipeline = [
            {"$match": {"roles": {"$exists": True, "$ne": []}}},
            {"$addFields": {
                "roles": {
                    "$map": {
                        "input": "$roles",
                        "as": "role",
                        "in": {
                            "$cond": {
                                "if": {"$eq": [{"$type": "$$role"}, "string"]},
                                "then": {"$toObjectId": "$$role"},
                                "else": "$$role"
                            }
                        }
                    }
                }
            }},
            {"$merge": {"into": "service", "whenMatched": "replace"}}
        ]
        list(self.db.service.aggregate(service_pipeline))
        
        # Нормализация Role.access
        role_pipeline = [
            {"$match": {"access": {"$exists": True, "$ne": []}}},
            {"$addFields": {
                "access": {
                    "$map": {
                        "input": "$access",
                        "as": "perm",
                        "in": {
                            "$cond": {
                                "if": {"$eq": [{"$type": "$$perm"}, "string"]},
                                "then": {"$toObjectId": "$$perm"},
                                "else": "$$perm"
                            }
                        }
                    }
                }
            }},
            {"$merge": {"into": "role", "whenMatched": "replace"}}
        ]
        list(self.db.role.aggregate(role_pipeline))
        
        logger.info("Нормализация завершена")

    def _deduplicate_permissions(self):
        """Дедупликация permissions по endpoint + method"""
        logger.info("Дедупликация permissions...")
        
        # Поиск дубликатов через aggregation
        pipeline = [
            {
                "$group": {
                    "_id": {"endpoint": "$endpoint", "method": "$method"},
                    "docs": {"$push": {"id": "$_id", "full_doc": "$$ROOT"}},
                    "count": {"$sum": 1}
                }
            },
            {"$match": {"count": {"$gt": 1}}}
        ]
        
        duplicates = list(self.db.permission.aggregate(pipeline))
        total_removed = 0
        
        for group in duplicates:
            docs = group["docs"]
            main_perm = docs[0]  # Оставляем первый
            duplicate_ids = [doc["id"] for doc in docs[1:]]
            
            logger.info(f"Объединение {len(docs)} дубликатов permission {group['_id']}")
            
            # Обновляем ссылки в Role.access
            self.db.role.update_many(
                {"access": {"$in": duplicate_ids}},
                {"$addToSet": {"access": main_perm["id"]}}
            )
            
            self.db.role.update_many(
                {"access": {"$in": duplicate_ids}},
                {"$pullAll": {"access": duplicate_ids}}
            )
            
            # Удаляем дубликаты
            result = self.db.permission.delete_many({"_id": {"$in": duplicate_ids}})
            total_removed += result.deleted_count
        
        return total_removed

    def _deduplicate_roles(self):
        """Дедупликация ролей по имени с объединением access"""
        logger.info("Дедупликация ролей...")
        
        # Поиск дубликатов через aggregation
        pipeline = [
            {
                "$group": {
                    "_id": "$name",
                    "docs": {"$push": {"id": "$_id", "access": {"$ifNull": ["$access", []]}}},
                    "count": {"$sum": 1}
                }
            },
            {"$match": {"count": {"$gt": 1}}}
        ]
        
        duplicates = list(self.db.role.aggregate(pipeline))
        total_removed = 0
        
        for group in duplicates:
            docs = group["docs"]
            main_role_id = docs[0]["id"]  # Оставляем первую роль
            duplicate_ids = [doc["id"] for doc in docs[1:]]
            
            # Объединяем все access
            all_access = set()
            for doc in docs:
                all_access.update(doc.get("access", []))
            
            logger.info(f"Объединение {len(docs)} дубликатов роли '{group['_id']}'")
            
            # Обновляем главную роль с объединенными правами
            self.db.role.update_one(
                {"_id": main_role_id},
                {"$set": {"access": list(all_access)}}
            )
            
            # Заменяем ссылки в User.roles и Service.roles одним запросом
            self.db.user.update_many(
                {"roles": {"$in": duplicate_ids}},
                {"$addToSet": {"roles": main_role_id}}
            )
            self.db.user.update_many(
                {"roles": {"$in": duplicate_ids}},
                {"$pullAll": {"roles": duplicate_ids}}
            )
            
            self.db.service.update_many(
                {"roles": {"$in": duplicate_ids}},
                {"$addToSet": {"roles": main_role_id}}
            )
            self.db.service.update_many(
                {"roles": {"$in": duplicate_ids}},
                {"$pullAll": {"roles": duplicate_ids}}
            )
            
            # Удаляем дубликаты
            result = self.db.role.delete_many({"_id": {"$in": duplicate_ids}})
            total_removed += result.deleted_count
        
        return total_removed

    def _cleanup_unused(self):
        """Очистка неиспользуемых ролей и permissions"""
        logger.info("Очистка неиспользуемых объектов...")
        
        # Сбор используемых ID через aggregation
        used_roles_pipeline = [
            {"$match": {"roles": {"$exists": True, "$ne": []}}},
            {"$unwind": "$roles"},
            {"$group": {"_id": None, "used": {"$addToSet": "$roles"}}}
        ]
        
        used_in_users = set()
        used_in_services = set()
        
        user_result = list(self.db.user.aggregate(used_roles_pipeline))
        if user_result:
            used_in_users = set(user_result[0]["used"])
            
        service_result = list(self.db.service.aggregate(used_roles_pipeline))
        if service_result:
            used_in_services = set(service_result[0]["used"])
        
        all_used_roles = used_in_users | used_in_services
        
        # Удаление неиспользуемых ролей
        roles_removed = 0
        if all_used_roles:
            result = self.db.role.delete_many({"_id": {"$nin": list(all_used_roles)}})
            roles_removed = result.deleted_count
        
        # Сбор используемых permissions
        used_perms_pipeline = [
            {"$match": {"access": {"$exists": True, "$ne": []}}},
            {"$unwind": "$access"},
            {"$group": {"_id": None, "used": {"$addToSet": "$access"}}}
        ]
        
        perm_result = list(self.db.role.aggregate(used_perms_pipeline))
        used_permissions = set()
        if perm_result:
            used_permissions = set(perm_result[0]["used"])
        
        # Удаление неиспользуемых permissions
        perms_removed = 0
        if used_permissions:
            result = self.db.permission.delete_many({"_id": {"$nin": list(used_permissions)}})
            perms_removed = result.deleted_count
        
        logger.info(f"Удалено неиспользуемых ролей: {roles_removed}, permissions: {perms_removed}")
        return {"roles": roles_removed, "permissions": perms_removed}

    def downgrade(self):
        """Откат не предусмотрен - операция необратима"""
        logger.warning("Откат миграции не поддерживается")
        pass
