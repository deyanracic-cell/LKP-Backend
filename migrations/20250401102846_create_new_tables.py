from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        collections = [
            "access_group",
            "form_supplier_history",
            "form_supplier",
            "notifications",
            "order_history",
            "provider_edo",
            "standard_form_contract",
            "upload_file_form_supplier_history",
        ]

        for collection in collections:
            if collection not in self.db.list_collection_names():
                self.db.create_collection(collection)

    def downgrade(self):
        # According to requirements, we should not delete collections on downgrade
        pass
