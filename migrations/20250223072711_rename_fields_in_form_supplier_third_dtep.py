from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        if "form_supplier" not in self.db.list_collection_names():
            return

        old_fields_names = (
            "under_supply_goods",
            "under_supply_promo",
            "penalty_payment_premiums",
            "penalty_payment_goods",
            "penalty_shipment_alco",
            "penalty_alco_warehouse",
            "penalty_loaded_pallet",
            "penalty_wrong_data_supplier",
            "penalty_wrong_data_goods",
            "penalty_forgery_goods",
        )
        new_fields_names = (
            "goods",
            "promo",
            "payment_premiums",
            "payment_goods",
            "shipment_alco",
            "alco_warehouse",
            "loaded_pallet",
            "wrong_data_supplier",
            "wrong_data_goods",
            "forgery_goods",
        )

        update_doc = {
            f"third_step.{old}": f"third_step.{new}"
            for old, new in zip(old_fields_names, new_fields_names)
        }
        update = {
            "$rename": update_doc,
        }

        # Найдём все документы, где third_step == null и заменим null на пустой объект
        self.db.form_supplier.update_many(
            {"third_step": None},
            {"$set": {"third_step": {}}}
        )

        self.db.form_supplier.update_many({}, update)

    def downgrade(self):
        if "form_supplier" not in self.db.list_collection_names():
            return

        new_fields_names = (
            "under_supply_goods",
            "under_supply_promo",
            "penalty_payment_premiums",
            "penalty_payment_goods",
            "penalty_shipment_alco",
            "penalty_alco_warehouse",
            "penalty_loaded_pallet",
            "penalty_wrong_data_supplier",
            "penalty_wrong_data_goods",
            "penalty_forgery_goods",
        )
        old_fields_names = (
            "goods",
            "payment_premiums",
            "payment_goods",
            "shipment_alco",
            "alco_warehouse",
            "loaded_pallet",
            "wrong_data_supplier",
            "wrong_data_goods",
            "forgery_goods",
        )

        update_doc = {
            f"third_step.{old}": f"third_step.{new}"
            for old, new in zip(old_fields_names, new_fields_names)
        }
        update = {
            "$rename": update_doc,
        }
        self.db.form_supplier.update_many({}, update)

