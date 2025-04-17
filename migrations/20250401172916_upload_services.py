from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    # Data from service.json
    services_data = [
        {
            "_id": "supplier-undersupply",
            "roles": [
                "60ae394ab957c8c10489c407",
                "611c73bad97deeada3b56295"
            ],
            "code": "undersupply",
            "partner_view": True,
            "title": "Недопоставки",
            "description": "Позволяет увидеть уровень логистического сервиса по заказам от магазинов"
        },
        {
            "_id": "admin",
            "roles": [
                "60ae393db957c8c10489c406",
                "60ae394ab957c8c10489c407",
                "60aeff7e9efb72d55bce4a47",
                "611c73bad97deeada3b56295",
                "620af037a3cec7ef3627401e",
                "620b0450315c624f312794b4",
                "6294b85072204eee4eab4fc3",
                "6488338e0a354c6993e8d4da",
                "653b5f20685d5f08c0c40caf"
            ]
        },
        {
            "_id": "supplier-pricelist",
            "roles": [
                "60ae394ab957c8c10489c407",
                "6294b85072204eee4eab4fc3"
            ],
            "code": "pricelist",
            "partner_view": True,
            "title": "Изменение цен прайса",
            "description": "Позволяет подавать заявки на изменение цен в прайс-листе"
        },
        {
            "_id": "supplier-promotions",
            "roles": [
                "60ae394ab957c8c10489c407",
                "60aeff7e9efb72d55bce4a47"
            ],
            "code": "promotions",
            "partner_view": False,
            "title": "Промо-акции",
            "description": ("Позволяет узнать, по каким товарам планируется промо в "
                            "магазинах и подать заявку на включение в промо товара из "
                            "текущего прайс-листа")
        },
        {
            "_id": "supplier-schedule_delivery",
            "roles": [
                "60ae394ab957c8c10489c407",
                "620b0450315c624f312794b4"
            ],
            "code": "schedule_delivery",
            "description": "Позволяет поставщикам сформировать и увидеть согласованный график поставки товаров",
            "partner_view": True,
            "title": "График поставки"
        },
        {
            "_id": "supplier-invoice",
            "roles": [
                "60ae394ab957c8c10489c407",
                "620af037a3cec7ef3627401e"
            ],
            "code": "invoice",
            "description": ("Позволяет отслеживать документы на контроле, даты принятия документов бухгалтером, "
                            "просматривать описание ошибок в документах и формировать реестр документов для "
                            "передачи в бухгалтерию."),
            "partner_view": True,
            "title": "Диспетчер документов"
        },
        {
            "_id": "supplier-merchandisers",
            "roles": [
                "6374667c19f14f2d133c7285"
            ],
            "code": "merchandisers",
            "description": "Позволяет зарегистрировать мерчендайзеров и настроить для них графики посещения магазинов",
            "partner_view": True,
            "title": "Мерчендайзинг"
        },
        {
            "_id": "supplier-outsourcing",
            "roles": [
                "60ae394ab957c8c10489c407",
                "6488338e0a354c6993e8d4da"
            ],
            "code": "outsourcing",
            "description": "Позволяет зарегистрировать сотрудников аутсорса и назначать сотрудников на заявки",
            "partner_view": True,
            "title": "Аутсорсинг"
        },
        {
            "_id": "supplier-",
            "roles": []
        },
        {
            "_id": "supplier-wares",
            "code": "wares",
            "description": "Позволяет подать заявку на включение в прайс-лист новых товарных позиций",
            "partner_view": True,
            "roles": [
                "60ae394ab957c8c10489c407",
                "6385cb561a822d8c21fad9f3"
            ],
            "title": "Формирование номенклатуры"
        },
        {
            "_id": "supplier-assortment_matrix",
            "code": "assortment_matrix",
            "description": "Позволяет увидеть активные к заказу позиции прайс-листа в разрезе магазинов",
            "partner_view": True,
            "roles": [
                "60ae394ab957c8c10489c407"
            ],
            "title": "Ассортиментная матрица"
        },
        {
            "_id": "supplier_form",
            "code": "supplier_form",
            "description": "",
            "partner_view": True,
            "roles": [
                "653b5f20685d5f08c0c40caf"
            ],
            "title": "Регистрация"
        }
    ]

    def upgrade(self):
        if "service" not in self.db.list_collection_names():
            self.db.create_collection("service")

        for service in self.services_data:
            existing = self.db.service.find_one({"_id": service["_id"]})
            if existing:
                self.db.service.update_one(
                    {"_id": service["_id"]},
                    {"$set": service}
                )
            else:
                self.db.service.insert_one(service)

    def downgrade(self):
        # Do nothing on downgrade as per requirements
        pass
