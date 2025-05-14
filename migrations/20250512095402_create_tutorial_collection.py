from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        if "tutorial" not in self.db.list_collection_names():
            self.db.create_collection("tutorial")

    def downgrade(self):
        pass
