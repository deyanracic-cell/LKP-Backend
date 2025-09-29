from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        collection_name = "document_code_mapping"
        if collection_name not in self.db.list_collection_names():
            self.db.create_collection(collection_name)

        self.db[collection_name].drop()
        self.db.create_collection(collection_name)

        individual_farming_docs = [
            {"document_name": "Прайс-лист", "web_code": 0, "sed_code": 0, "organization_type": "INDIVIDUAL"},
            {"document_name": "ОГРНИП", "web_code": 1, "sed_code": 1, "organization_type": "INDIVIDUAL"},
            {
                "document_name": "Свидетельство о постановке на учёт физ. лица в нал. орг.",
                "web_code": 2,
                "sed_code": 2,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Паспорт индивидуального предпринимателя",
                "web_code": 3,
                "sed_code": 3,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Действующий договор аренды нежилого помещения или свидетельство о праве "
                "собственности на нежилое помещение (это офис)",
                "web_code": 4,
                "sed_code": 4,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Банковские реквизиты поставщика",
                "web_code": 5,
                "sed_code": 5,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Действующая лицензия на продажу алкогольной продукции",
                "web_code": 6,
                "sed_code": 6,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Документы, подтверждающие статус официального дистрибьютора",
                "web_code": 7,
                "sed_code": 7,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Нотариально заверенная доверенность на лицо, подписывающее договор",
                "web_code": 8,
                "sed_code": 8,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Письмо-подтверждение о системе налогообложения Поставщика",
                "web_code": 9,
                "sed_code": 9,
                "organization_type": "INDIVIDUAL",
            },
            {
                "document_name": "Действующий договор аренды нежилого помещения или свидетельство о праве "
                "собственности на нежилое помещение (склад)",
                "web_code": 10,
                "sed_code": 10,
                "organization_type": "INDIVIDUAL",
            },
        ]

        farming_docs = []
        for doc in individual_farming_docs:
            farming_doc = doc.copy()
            farming_doc["organization_type"] = "FARMING"
            farming_docs.append(farming_doc)

        person_docs = [
            {"document_name": "Прайс-лист", "web_code": 0, "sed_code": 0, "organization_type": "PERSON"},
            {"document_name": "ОГРНИП", "web_code": 15, "sed_code": 1, "organization_type": "PERSON"},
            {
                "document_name": "Свидетельство о постановке на учёт физ. лица в нал. орг.",
                "web_code": 2,
                "sed_code": 2,
                "organization_type": "PERSON",
            },
            {
                "document_name": "Паспорт индивидуального предпринимателя",
                "web_code": 3,
                "sed_code": 3,
                "organization_type": "PERSON",
            },
            {
                "document_name": "Действующий договор аренды нежилого помещения или свидетельство о праве "
                "собственности на нежилое помещение (это офис)",
                "web_code": 4,
                "sed_code": 4,
                "organization_type": "PERSON",
            },
            {
                "document_name": "Банковские реквизиты поставщика",
                "web_code": 5,
                "sed_code": 5,
                "organization_type": "PERSON",
            },
            {
                "document_name": "Документы, подтверждающие статус официального дистрибьютора",
                "web_code": 7,
                "sed_code": 7,
                "organization_type": "PERSON",
            },
            {
                "document_name": "Действующий договор аренды нежилого помещения или свидетельство о праве "
                "собственности на нежилое помещение (склад)",
                "web_code": 10,
                "sed_code": 10,
                "organization_type": "PERSON",
            },
        ]

        legal_docs = [
            {"document_name": "Прайс-лист", "web_code": 0, "sed_code": 0, "organization_type": "LEGAL"},
            {"document_name": "ОГРН", "web_code": 11, "sed_code": 1, "organization_type": "LEGAL"},
            {
                "document_name": "Свидетельство о постановке на учёт в налоговом органе по месту нахождения "
                "на территории РФ",
                "web_code": 12,
                "sed_code": 2,
                "organization_type": "LEGAL",
            },
            {"document_name": "Устав организации", "web_code": 13, "sed_code": 3, "organization_type": "LEGAL"},
            {"document_name": "Решение учредителя", "web_code": 14, "sed_code": 4, "organization_type": "LEGAL"},
            {
                "document_name": "Действующий договор аренды нежилого помещения (офис)",
                "web_code": 4,
                "sed_code": 5,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Банковские реквизиты Покупателя",
                "web_code": 5,
                "sed_code": 6,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Действующая лицензия на продажу алкогольной продукции",
                "web_code": 6,
                "sed_code": 7,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Документы, подтверждающие статус официального дистрибьютора",
                "web_code": 7,
                "sed_code": 8,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Нотариально заверенная доверенность на лицо, подписывающее договор",
                "web_code": 8,
                "sed_code": 9,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Паспорт Директора юр. лица",
                "web_code": 3,
                "sed_code": 10,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Письмо-подтверждение о системе налогообложения Поставщика",
                "web_code": 9,
                "sed_code": 11,
                "organization_type": "LEGAL",
            },
            {
                "document_name": "Действующий договор аренды нежилого помещения (склад)",
                "web_code": 10,
                "sed_code": 12,
                "organization_type": "LEGAL",
            },
        ]

        all_docs = individual_farming_docs + farming_docs + person_docs + legal_docs
        if all_docs:
            self.db[collection_name].insert_many(all_docs)

    def downgrade(self):
        collection_name = "document_code_mapping"
        if collection_name in self.db.list_collection_names():
            self.db[collection_name].drop()
