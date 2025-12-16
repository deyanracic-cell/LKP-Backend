"""
Migration to add main_user field to existing users.

The main_user field indicates whether a user is the primary user for a company.
- main_user: true - first user who registered and completed the supplier form
- main_user: false - additional users who only registered
"""

from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Add main_user field to all users."""

    def upgrade(self):
        """Add main_user field with default value False to all existing users."""
        # Add main_user field to users who don't have it yet
        self.db["user"].update_many({"main_user": {"$exists": False}}, {"$set": {"main_user": False}})

        # Optional: Set main_user=True for users who already have completed forms
        # This logic finds the first user per INN+supplier combination who has a SENT form
        # and marks them as main_user

        # Get all forms that have been sent
        sent_forms = self.db["formsupplier"].find({"status": "sent"})

        processed_combinations = set()

        for form in sent_forms:
            user_login = form.get("user_login")
            if not user_login:
                continue

            # Get the user
            user = self.db["user"].find_one({"_id": user_login})
            if not user:
                continue

            inn = user.get("inn", "")
            suppliers = user.get("suppliers", [])

            if not inn or not suppliers:
                continue

            # Check each supplier
            for supplier in suppliers:
                supplier_code = supplier.get("supplier_code") if isinstance(supplier, dict) else None
                if not supplier_code:
                    continue

                combination_key = f"{inn}_{supplier_code}"

                # If this combination hasn't been processed yet, mark this user as main
                if combination_key not in processed_combinations:
                    self.db["user"].update_one({"_id": user_login}, {"$set": {"main_user": True}})
                    processed_combinations.add(combination_key)
                    # Only mark the first user per combination
                    break

    def downgrade(self):
        """Remove main_user field from all users."""
        self.db["user"].update_many({}, {"$unset": {"main_user": ""}})



