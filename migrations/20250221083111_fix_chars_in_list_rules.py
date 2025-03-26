from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        if "commercial_terms_rule" in self.db.list_collection_names():
            self.db.commercial_terms_rule.drop()

        self.db.create_collection("commercial_terms_rule")
        self.db.commercial_terms_rule.insert_many(
            [
                {
                    "name": "deferment_of_payment",
                    "title": "Планируемая стартовая отсрочка платежа, дней",
                    "min": 0,
                    "max": 1000,
                },
                {
                    "name": "goods",
                    "title": "Штраф за недопоставку, % от суммы недопоставленного товара",
                    "min": 0,
                    "max": 40,
                    "initial_value": 15,
                    "typical_condition_min": 10,
                    "typical_condition_max": 30,
                },
                {
                    "name": "promo",
                    "title": "Штраф за недопоставку на промо, % от суммы недопоставленного товара",
                    "min": 0,
                    "max": 50,
                    "initial_value": 30,
                    "typical_condition_min": 15,
                    "typical_condition_max": 50,
                },
                {
                    "name": "service_for_orders",
                    "title": "Согласованный уровень сервиса по заказам, %",
                    "min": 0,
                    "max": 100,
                    "initial_value": 98,
                    "typical_condition_min": 96,
                    "typical_condition_max": 100,
                },
                {
                    "name": "payment_premiums",
                    "title": "Штраф за нарушение поставщиком сроков выплаты согласованных Сторонами премий и услуг, "
                    "% от суммы задолженности за каждый день просрочки",
                    "min": 0,
                    "max": 5,
                    "initial_value": 0.1,
                    "typical_condition_min": 0.01,
                    "typical_condition_max": 5,
                },
                {
                    "name": "payment_goods",
                    "title": "Штраф за нарушение Покупателем сроков оплаты за товар, % от суммы задолженности за "
                    "каждый день просрочки",
                    "min": 0,
                    "max": 5,
                    "initial_value": 0.1,
                    "typical_condition_min": 0.01,
                    "typical_condition_max": 0.01,
                },
                {
                    "name": "shipment_alco",
                    "title": "Штраф за не уведомление Покупателя об отгрузке алкогольной продукции, рублей за "
                    "каждый случай нарушения",
                    "min": 500,
                    "max": 20000,
                    "initial_value": 10000,
                    "typical_condition_min": 500,
                    "typical_condition_max": 20000,
                },
                {
                    "name": "alco_warehouse",
                    "title": "Штраф за не уведомление или просрочку уведомления о складе алкогольной продукции, "
                    "рублей за каждый случай нарушения",
                    "min": 0,
                    "max": 30,
                    "typical_condition_min": 0,
                    "typical_condition_max": 30,
                },
                {
                    "name": "loaded_pallet",
                    "title": "Штраф в случае нарушения условий поставлять товары, загруженными на поддоны, рублей "
                    "за каждый случай нарушения",
                    "min": 0,
                    "max": 20000,
                    "initial_value": 10000,
                    "typical_condition_min": 1000,
                    "typical_condition_max": 20000,
                },
                {
                    "name": "wrong_data_supplier",
                    "title": "Штраф за недостоверные данные в карточке Поставщика, рублей за каждый случай нарушения",
                    "min": 0,
                    "max": 20000,
                    "initial_value": 10000,
                    "typical_condition_min": 10000,
                    "typical_condition_max": 20000,
                },
                {
                    "name": "wrong_data_goods",
                    "title": "Штраф за недостоверные данные в карточке товара, рублей за каждый случай нарушения",
                    "min": 0,
                    "max": 20000,
                    "initial_value": 10000,
                    "typical_condition_min": 10000,
                    "typical_condition_max": 20000,
                },
                {
                    "name": "forgery_goods",
                    "title": "Штраф за подлог товара, % от общего годового объема закупа товара",
                    "min": 0,
                    "max": 3,
                    "initial_value": 0,
                    "typical_condition_min": 0,
                    "typical_condition_max": 3,
                },
                {
                    "name": "price_fixing_period",
                    "title": "Сроки по договору поставки. Период фиксирования цен, календ.дней",
                    "min": 0,
                    "max": 90,
                    "typical_condition_min": 30,
                    "typical_condition_max": 90,
                },
                {
                    "name": "period_changes_goods_food",
                    "title": "Период уведомления об изменении ассортимента поставляемой продукции FOOD, календ.дней",
                    "min": 0,
                    "max": 90,
                    "typical_condition_min": 30,
                    "typical_condition_max": 90,
                },
                {
                    "name": "period_changes_goods_non_food",
                    "title": "Период уведомления об изменении ассортимента поставляемой продукции NONFOOD, "
                    "календ.дней",
                    "min": 0,
                    "max": 90,
                    "typical_condition_min": 60,
                    "typical_condition_max": 90,
                },
                {
                    "name": "period_termination_contract",
                    "title": "Период уведомления о расторжении договора Поставщиком, календ.дней",
                    "min": 0,
                    "max": 90,
                    "typical_condition_min": 30,
                    "typical_condition_max": 90,
                },
            ]
        )

    def downgrade(self):
        self.db.commercial_terms_rule.drop()
