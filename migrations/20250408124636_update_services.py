from mongodb_migrations.base import BaseMigration
from bson import ObjectId


class Migration(BaseMigration):
    def upgrade(self):
        # 1. Преобразуем строковые ID ролей в ObjectId для всех сервисов
        services = list(self.db.service.find({}))
        for service in services:
            roles = service.get('roles', [])
            updated_roles = []
            
            for role in roles:
                if isinstance(role, ObjectId):
                    updated_roles.append(role)
                else:
                    updated_roles.append(ObjectId(role))
            
            self.db.service.update_one(
                {'_id': service['_id']},
                {'$set': {'roles': updated_roles}}
            )
        
        # 2. Добавляем недостающие роли пользователям из их сервисов
        users = list(self.db.user.find({}))
        for user in users:
            user_roles = set(user.get('roles', []))
            user_services = user.get('services', [])
            
            if not isinstance(user_services, list):
                continue
                
            # Для каждого сервиса получаем его роли и добавляем в список ролей пользователя
            roles_to_add = set()
            for service_info in user_services:
                if isinstance(service_info, str):
                    service_id = service_info
                elif isinstance(service_info, dict) and '_id' in service_info:
                    service_id = service_info['_id']
                else:
                    continue
                
                # Ищем сервис в коллекции
                service = self.db.service.find_one({'_id': service_id})
                if service and 'roles' in service:
                    for role in service['roles']:
                        roles_to_add.add(role)
            
            
            updated_roles = list(user_roles.union(roles_to_add))
            
            
            if len(updated_roles) > len(user_roles):
                self.db.user.update_one(
                    {'_id': user['_id']},
                    {'$set': {'roles': updated_roles}}
                )

    def downgrade(self):
        # Преобразуем ObjectId ролей обратно в строки для всех сервисов
        services = list(self.db.service.find({}))
        for service in services:
            roles = service.get('roles', [])
            # Преобразуем ObjectId в строки
            updated_roles = []
            for role in roles:
                if isinstance(role, ObjectId):
                    updated_roles.append(str(role))
                else:
                    updated_roles.append(role)
            
            self.db.service.update_one(
                {'_id': service['_id']},
                {'$set': {'roles': updated_roles}}
            )
        
