from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    permissions_data = [
        {"_id": "61e611e1e88fb173c5eaa374", "endpoint": "user_handlers", "method": "PUT"},
        {"_id": "61f9f65c35df545fcc9e3a8d", "endpoint": "invoices", "method": "GET"},
        {"_id": "61f9f66d35df545fcc9e3a8e", "endpoint": "invoices", "method": "POST"},
        {"_id": "61fb83706ba71495d8536413", "endpoint": "services", "method": "GET"},
        {"_id": "61fb83796ba71495d8536414", "endpoint": "services", "method": "POST"},
        {"_id": "6203329dec1308ef0dc8f21e", "endpoint": "admin", "method": "DELETE"},
        {"_id": "6232aa86db04889814742104", "endpoint": "invoices", "method": "PUT"},
        {"_id": "6232aa8ddb04889814742105", "endpoint": "invoices", "method": "DELETE"},
        {"_id": "60ae38b0b957c8c10489c3fe", "endpoint": "admin", "method": "GET"},
        {"_id": "60ae38c2b957c8c10489c3ff", "endpoint": "admin", "method": "POST"},
        {"_id": "60ae38cdb957c8c10489c400", "endpoint": "admin", "method": "PUT"},
        {"_id": "60ae38d7b957c8c10489c401", "endpoint": "admin", "method": "DELETE"},
        {"_id": "60ae38e5b957c8c10489c402", "endpoint": "comm", "method": "GET"},
        {"_id": "60ae38ebb957c8c10489c403", "endpoint": "comm", "method": "POST"},
        {"_id": "60ae38f4b957c8c10489c404", "endpoint": "comm", "method": "DELETE"},
        {"_id": "60ae38feb957c8c10489c405", "endpoint": "comm", "method": "PUT"},
        {"_id": "60ae3c0eb957c8c10489c409", "endpoint": "promo", "method": "GET"},
        {"_id": "60ae3c12b957c8c10489c40a", "endpoint": "promo", "method": "POST"},
        {"_id": "60ae3c18b957c8c10489c40b", "endpoint": "promo", "method": "DELETE"},
        {"_id": "60ae3c1cb957c8c10489c40c", "endpoint": "promo", "method": "PUT"},
        {"_id": "611c7389d97deeada3b56291", "endpoint": "undersupply", "method": "GET"},
        {"_id": "611c738ed97deeada3b56292", "endpoint": "undersupply", "method": "POST"},
        {"_id": "611c7394d97deeada3b56293", "endpoint": "undersupply", "method": "DELETE"},
        {"_id": "611c7399d97deeada3b56294", "endpoint": "undersupply", "method": "PUT"},
        {"_id": "62049e299a7906652285bcfe", "endpoint": "user_handlers", "method": "POST"},
        {"_id": "62049e2f9a7906652285bcff", "endpoint": "user_handlers", "method": "PUT"},
        {"_id": "620aed0bc3e4d5d2204fdedc", "endpoint": "schedule_delivery", "method": "GET"},
        {"_id": "620aed10f279ccb398fe6175", "endpoint": "schedule_delivery", "method": "POST"},
        {"_id": "620aed14a3cec7ef3627401d", "endpoint": "schedule_delivery", "method": "DELETE"},
        {"_id": "620aed18f279ccb398fe6176", "endpoint": "schedule_delivery", "method": "PUT"},
        {"_id": "6294b9bfe51e3ee42fe9d39b", "endpoint": "price_change", "method": "GET"},
        {"_id": "6294b9c5e51e3ee42fe9d39c", "endpoint": "price_change", "method": "POST"},
        {"_id": "6294b9cae51e3ee42fe9d39d", "endpoint": "price_change", "method": "DELETE"},
        {"_id": "6294b9cee51e3ee42fe9d39e", "endpoint": "price_change", "method": "PUT"},
        {"_id": "6374665e19f14f2d133c7284", "endpoint": "merchandisers", "method": "GET"},
        {"_id": "637466647a1bc644afd68968", "endpoint": "merchandisers", "method": "POST"},
        {"_id": "637466707a1bc644afd68969", "endpoint": "merchandisers", "method": "PUT"},
        {"_id": "6385cb1d1a822d8c21fad9ef", "endpoint": "wares", "method": "GET"},
        {"_id": "6385cb241a822d8c21fad9f0", "endpoint": "wares", "method": "POST"},
        {"_id": "6385cb2b1a822d8c21fad9f1", "endpoint": "wares", "method": "DELETE"},
        {"_id": "6385cb331a822d8c21fad9f2", "endpoint": "wares", "method": "PUT"},
        {"_id": "648833581c0af6a7e22cb428", "endpoint": "outsourcing", "method": "GET"},
        {"_id": "6488336a0a354c6993e8d4d9", "endpoint": "outsourcing", "method": "POST"},
        {"_id": "648833731c0af6a7e22cb429", "endpoint": "outsourcing", "method": "DELETE"},
        {"_id": "6488337c1c0af6a7e22cb42a", "endpoint": "outsourcing", "method": "PUT"},
        {"_id": "653b5eed685d5f08c0c40cac", "endpoint": "form_supplier", "method": "GET"},
        {"_id": "653b5efd685d5f08c0c40cad", "endpoint": "form_supplier", "method": "POST"},
        {"_id": "653b5f02685d5f08c0c40cae", "endpoint": "form_supplier", "method": "PUT"},
        {"_id": "6551d478bd04174dc7bcadc2", "endpoint": "form_supplier", "method": "DELETE"},
        {"_id": "6678f33021736a85eb8817d3", "endpoint": "admin", "method": "GET"},
        {"_id": "6678f33021736a85eb8817d4", "endpoint": "admin", "method": "POST"},
        {"_id": "6678f33021736a85eb8817d5", "endpoint": "admin", "method": "PUT"},
        {"_id": "6678f33021736a85eb8817d6", "endpoint": "admin", "method": "DELETE"},
        {"_id": "6678f33021736a85eb8817d7", "endpoint": "comm", "method": "GET"},
        {"_id": "6678f33021736a85eb8817d8", "endpoint": "comm", "method": "POST"},
        {"_id": "6678f33021736a85eb8817d9", "endpoint": "comm", "method": "PUT"},
        {"_id": "6678f33021736a85eb8817da", "endpoint": "comm", "method": "DELETE"},
        {"_id": "667b4e7781a4d35cf5c753ad", "endpoint": "admin", "method": "GET"},
        {"_id": "667b4e7781a4d35cf5c753ae", "endpoint": "admin", "method": "POST"},
        {"_id": "667b4e7781a4d35cf5c753af", "endpoint": "admin", "method": "PUT"},
        {"_id": "667b4e7781a4d35cf5c753b0", "endpoint": "admin", "method": "DELETE"},
        {"_id": "667b4e7781a4d35cf5c753b1", "endpoint": "comm", "method": "GET"},
        {"_id": "667b4e7781a4d35cf5c753b2", "endpoint": "comm", "method": "POST"},
        {"_id": "667b4e7781a4d35cf5c753b3", "endpoint": "comm", "method": "PUT"},
        {"_id": "667b4e7781a4d35cf5c753b4", "endpoint": "comm", "method": "DELETE"},
        {"_id": "66eb88b59675d79e1e4640c6", "endpoint": "admin", "method": "GET"},
        {"_id": "66eb88b59675d79e1e4640c7", "endpoint": "admin", "method": "POST"},
        {"_id": "66eb88b59675d79e1e4640c8", "endpoint": "admin", "method": "PUT"},
        {"_id": "66eb88b59675d79e1e4640c9", "endpoint": "admin", "method": "DELETE"},
        {"_id": "66eb88b59675d79e1e4640ca", "endpoint": "comm", "method": "GET"},
        {"_id": "66eb88b59675d79e1e4640cb", "endpoint": "comm", "method": "POST"},
        {"_id": "66eb88b59675d79e1e4640cc", "endpoint": "comm", "method": "PUT"},
        {"_id": "66eb88b59675d79e1e4640cd", "endpoint": "comm", "method": "DELETE"},
        {"_id": "66ecf5bb64ec057327bf9198", "endpoint": "outsourcing", "method": "PATCH"},
        {"_id": "674fe483f69025889cb1b4db", "endpoint": "admin", "method": "GET"},
        {"_id": "674fe483f69025889cb1b4dc", "endpoint": "admin", "method": "POST"},
        {"_id": "674fe483f69025889cb1b4dd", "endpoint": "admin", "method": "PUT"},
        {"_id": "674fe483f69025889cb1b4de", "endpoint": "admin", "method": "DELETE"},
        {"_id": "674fe483f69025889cb1b4df", "endpoint": "comm", "method": "GET"},
        {"_id": "674fe483f69025889cb1b4e0", "endpoint": "comm", "method": "POST"},
        {"_id": "674fe483f69025889cb1b4e1", "endpoint": "comm", "method": "PUT"},
        {"_id": "674fe483f69025889cb1b4e2", "endpoint": "comm", "method": "DELETE"},
        {"_id": "674fe62bdf0dc01eefa0cd5c", "endpoint": "admin", "method": "GET"},
        {"_id": "674fe62bdf0dc01eefa0cd5d", "endpoint": "admin", "method": "POST"},
        {"_id": "674fe62bdf0dc01eefa0cd5e", "endpoint": "admin", "method": "PUT"},
        {"_id": "674fe62bdf0dc01eefa0cd5f", "endpoint": "admin", "method": "DELETE"},
        {"_id": "674fe62bdf0dc01eefa0cd60", "endpoint": "comm", "method": "GET"},
        {"_id": "674fe62bdf0dc01eefa0cd61", "endpoint": "comm", "method": "POST"},
        {"_id": "674fe62bdf0dc01eefa0cd62", "endpoint": "comm", "method": "PUT"},
        {"_id": "674fe62bdf0dc01eefa0cd63", "endpoint": "comm", "method": "DELETE"},
        {"_id": "674febef8bccdb77e6b67a0f", "endpoint": "admin", "method": "GET"},
        {"_id": "674febef8bccdb77e6b67a10", "endpoint": "admin", "method": "POST"},
        {"_id": "674febef8bccdb77e6b67a11", "endpoint": "admin", "method": "PUT"},
        {"_id": "674febef8bccdb77e6b67a12", "endpoint": "admin", "method": "DELETE"},
        {"_id": "674febef8bccdb77e6b67a13", "endpoint": "comm", "method": "GET"},
        {"_id": "674febef8bccdb77e6b67a14", "endpoint": "comm", "method": "POST"},
        {"_id": "674febef8bccdb77e6b67a15", "endpoint": "comm", "method": "PUT"},
        {"_id": "674febef8bccdb77e6b67a16", "endpoint": "comm", "method": "DELETE"},
        {"_id": "676924a146c39a6df6ea7f06", "endpoint": "notifications", "method": "GET"},
        {"_id": "676924b5d8474d2c2dee3f51", "endpoint": "notifications", "method": "POST"},
        {"_id": "676924bc9e8520f9b9d41705", "endpoint": "notifications", "method": "PATCH"}
    ]

    def upgrade(self):
        if "permission" not in self.db.list_collection_names():
            self.db.create_collection("permission")
        
        for permission in self.permissions_data:
            existing = self.db.permission.find_one({"_id": permission["_id"]})
            
            if existing:
                self.db.permission.update_one(
                    {"_id": permission["_id"]},
                    {"$set": permission}
                )
            else:
                self.db.permission.insert_one(permission)

    def downgrade(self):
        if "permission" in self.db.list_collection_names():
            permission_ids = [permission["_id"] for permission in self.permissions_data]
            self.db.permission.delete_many({"_id": {"$in": permission_ids}})
