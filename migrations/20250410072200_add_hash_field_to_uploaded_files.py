from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        if "upload_file_form_supplier_history" in self.db.list_collection_names():
            self.db.upload_file_form_supplier_history.update_many(
                {"hash": {"$exists": False}},
                {"$set": {"hash": ""}}
            )

    def downgrade(self):
        if "upload_file_form_supplier_history" in self.db.list_collection_names():
            self.db.upload_file_form_supplier_history.update_many(
                {"hash": ""},
                {"$unset": {"hash": ""}}
            )
