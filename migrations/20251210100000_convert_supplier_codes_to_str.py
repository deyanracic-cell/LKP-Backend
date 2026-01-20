"""
Migration: Convert supplier_codes from int to str and rename 'id' to 'supplier_code'.

This migration normalizes supplier data in User.suppliers by:
1. Converting all supplier_code values from int to str
2. Renaming the legacy 'id' field to 'supplier_code'

Changelog:
- Converts User.suppliers[].supplier_code from int to str
- Renames User.suppliers[].id to User.suppliers[].supplier_code
- Idempotent: safe to run multiple times
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Convert supplier_codes to str and rename id to supplier_code in User.suppliers."""

    def upgrade(self) -> None:
        """Execute migration: convert int to str and rename id to supplier_code."""
        logger.info("Starting migration: convert supplier_codes to str and rename id to supplier_code...")

        stats = {
            "users_processed": 0,
            "suppliers_converted": 0,
            "ids_renamed": 0,
            "already_correct": 0,
            "errors": 0,
        }

        # Get all users with suppliers
        users = self.db.user.find({"suppliers": {"$exists": True, "$nin": [None, []]}})

        for user in users:
            stats["users_processed"] += 1
            user_id = user["_id"]
            suppliers = user.get("suppliers", [])

            if not suppliers or not isinstance(suppliers, list):
                continue

            updated_suppliers = []
            needs_update = False

            for supplier in suppliers:
                if not isinstance(supplier, dict):
                    updated_suppliers.append(supplier)
                    continue

                new_supplier = dict(supplier)

                # Step 1: Rename 'id' to 'supplier_code' if exists
                if "id" in new_supplier and "supplier_code" not in new_supplier:
                    new_supplier["supplier_code"] = new_supplier.pop("id")
                    stats["ids_renamed"] += 1
                    needs_update = True
                elif "id" in new_supplier and "supplier_code" in new_supplier:
                    # Remove duplicate 'id' field if supplier_code already exists
                    del new_supplier["id"]
                    needs_update = True

                # Step 2: Convert supplier_code to str if it's int
                if "supplier_code" in new_supplier:
                    code_val = new_supplier["supplier_code"]
                    if isinstance(code_val, int):
                        new_supplier["supplier_code"] = str(code_val)
                        stats["suppliers_converted"] += 1
                        needs_update = True
                    elif isinstance(code_val, str):
                        stats["already_correct"] += 1

                updated_suppliers.append(new_supplier)

            # Update user if changes were made
            if needs_update:
                try:
                    self.db.user.update_one(
                        {"_id": user_id},
                        {"$set": {"suppliers": updated_suppliers}},
                    )
                except Exception as e:  # noqa: BLE001
                    logger.error(f"Error updating user {user_id}: {e}")
                    stats["errors"] += 1

        logger.info(
            f"Migration completed. Users processed: {stats['users_processed']}, "
            f"suppliers converted to str: {stats['suppliers_converted']}, "
            f"'id' fields renamed: {stats['ids_renamed']}, "
            f"already correct: {stats['already_correct']}, "
            f"errors: {stats['errors']}"
        )

    def downgrade(self) -> None:
        """
        Rollback migration: convert supplier_code back to int.

        Note: This does NOT rename supplier_code back to id, as the new format is preferred.
        Only converts str back to int where possible.
        """
        logger.info("Rolling back migration: convert supplier_codes back to int...")

        stats = {"users_processed": 0, "suppliers_converted": 0, "errors": 0}

        users = self.db.user.find({"suppliers": {"$exists": True, "$nin": [None, []]}})

        for user in users:
            stats["users_processed"] += 1
            user_id = user["_id"]
            suppliers = user.get("suppliers", [])

            if not suppliers or not isinstance(suppliers, list):
                continue

            updated_suppliers = []
            needs_update = False

            for supplier in suppliers:
                if not isinstance(supplier, dict):
                    updated_suppliers.append(supplier)
                    continue

                new_supplier = dict(supplier)

                # Convert supplier_code back to int if possible
                if "supplier_code" in new_supplier:
                    code_val = new_supplier["supplier_code"]
                    if isinstance(code_val, str):
                        try:
                            new_supplier["supplier_code"] = int(code_val)
                            stats["suppliers_converted"] += 1
                            needs_update = True
                        except ValueError:
                            # Keep as str if can't convert to int
                            pass

                updated_suppliers.append(new_supplier)

            if needs_update:
                try:
                    self.db.user.update_one(
                        {"_id": user_id},
                        {"$set": {"suppliers": updated_suppliers}},
                    )
                except Exception as e:  # noqa: BLE001
                    logger.error(f"Error updating user {user_id}: {e}")
                    stats["errors"] += 1

        logger.info(
            f"Rollback completed. Users processed: {stats['users_processed']}, "
            f"suppliers converted to int: {stats['suppliers_converted']}, "
            f"errors: {stats['errors']}"
        )
