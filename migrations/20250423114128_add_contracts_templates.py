from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        if "commercialofferfile" not in self.db.list_collection_names():
            self.db.create_collection("commercialofferfile")

        if "standardformcontract" not in self.db.list_collection_names():
            self.db.create_collection("standardformcontract")

        count = self.db.commercialofferfile.count_documents({})

        if count == 0:
            items = [
                {"code": "0", "title": "Прайс-лист", "title_template": "", "link_template": "", "required": True},
                {
                    "code": "1",
                    "title": "Свидетельство о государственной регистрации физического лица в качестве "
                    "индивидуального предпринимателя (ОГРНИП)",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "2",
                    "title": "Свидетельство о постановке на учёт в налоговом органе (ИНН)",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "3",
                    "title": "Паспорт индивидуального предпринимателя (2,3 и 5 страницы)",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "4",
                    "title": "Действующий договор аренды нежилого помещения / свидетельство о праве собственности на "
                    "нежилое помещение (на офис, стоимость по договору можно ретушировать)",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "5",
                    "title": "Банковские реквизиты поставщика по форме банка",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "6",
                    "title": "Действующая лицензия на продажу алкогольной продукции (обязателен к предоставлению, "
                    "если стоит галка в поле «Наличие алкогольной лицензии» - да)",
                    "title_template": "",
                    "link_template": "",
                    "required": False,
                },
                {
                    "code": "7",
                    "title": "Документы, подтверждающие статус официального дистрибьютора от производителя, "
                    "если поставщик не является производителем",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "8",
                    "title": "Доверенность на лицо, подписывающее договор (если договор подписывает не "
                    "Директор юр.лица)",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "9",
                    "title": "Декларация по НДС за последний период / Письмо-подтверждение о системе налогообложения "
                    "Поставщика от ФНС",
                    "title_template": "",
                    "link_template": "",
                    "required": True,
                },
                {
                    "code": "10",
                    "title": "Действующий договор аренды нежилого помещения / свидетельство о праве собственности "
                    "на нежилое помещение (на складские / производственные помещения, стоимость по договору "
                    "можно ретушировать)",
                    "title_template": "",
                    "link_template": "",
                    "required": False,
                },
            ]
            self.db.commercialofferfile.insert_many(items)

    def downgrade(self):
        pass
