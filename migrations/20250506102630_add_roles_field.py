from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        self.db["banner"].update_many(
            {"roles": {"$exists": False}},
            {"$set": {"roles": []}}
        )

    def downgrade(self):
        pass
