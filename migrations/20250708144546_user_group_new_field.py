from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        self.db["user"].update_many(
            {"group": {"$exists": False}},
            {"$set": {"group": ""}}
        )

    def downgrade(self):
        pass
