from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        self.db.create_collection("wares_group")
        self.db.wares_group.insert_many([
            {
                "code": 99879,
                "deferral": 10,
                "groupcode": None,
                "name": "120 КОНДИТЕРСКИЕ ИЗДЕЛИЯ ТЕМПЕРАТУРНОГО РЕЖИМА ХРАНЕНИЯ ПРИВОЗНЫЕ",
                "number": "120",
                "segment_id": "9f05b0a6-3afe-11dc-8137-00115bb26e8e"
            },
            {
                "code": 99443,
                "deferral": 120,
                "groupcode": None,
                "name": "310 МАЛАЯ И СРЕДНЯЯ БЫТОВАЯ ТЕХНИКА               ",
                "number": "310",
                "segment_id": "6bd3c1b6-3a3f-11dc-843c-00115bb26e8e"
            },
            {
                "code": 291228,
                "deferral": 0,
                "groupcode": None,
                "name": "Товар–Сырье для рыбопереработки",
                "number": "Тов",
                "segment_id": "747b673e-33f0-11e5-8463-00505691702c"
            },
            {
                "code": 124509,
                "deferral": 40,
                "groupcode": None,
                "name": "192 ОРЕХИ И СУХОФРУКТЫ",
                "number": "192",
                "segment_id": "2f657d27-d053-11dc-8521-00188b8143a0"
            },
            {
                "code": 237780,
                "deferral": 120,
                "groupcode": None,
                "name": "391 ДЕКОРАТИВНАЯ КОСМЕТИКА, ПАРФЮМЕРИЯ, АКСЕССУАРЫ ДЛЯ ВОЛОС",
                "number": "391",
                "segment_id": "70402136-3556-11e3-85f2-000c2989cc5b"
            },
            {
                "code": 131304,
                "deferral": 40,
                "groupcode": None,
                "name": "237 СПЕЦИАЛИЗИРОВАННОЕ И ЗДОРОВОЕ ПИТАНИЕ",
                "number": "237",
                "segment_id": "4a005873-2c2d-11dd-8738-00188b8143a0"
            },
            {
                "code": 158741,
                "deferral": 25,
                "groupcode": None,
                "name": "177 КОЛБАСНЫЕ ИЗДЕЛИЯ ПРИЛАВОК",
                "number": "177",
                "segment_id": "1beeec2c-00a1-11df-8805-00188bf8ab79"
            },
            {
                "code": 100102,
                "deferral": 40,
                "groupcode": None,
                "name": "200 КОНФЕТЫ ШОКОЛАДНЫЕ, КАРАМЕЛЬ, ИРИС",
                "number": "200",
                "segment_id": "0e178aa4-3b0e-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100229,
                "deferral": 40,
                "groupcode": None,
                "name": "250 КОНДИТЕРСКИЕ ИЗДЕЛИЯ ШОКОЛАДНЫЕ И САХАРИСТЫЕ",
                "number": "250",
                "segment_id": "a107d3fb-3b23-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100295,
                "deferral": 120,
                "groupcode": None,
                "name": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ",
                "number": "325",
                "segment_id": "1bfee979-3b2b-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100330,
                "deferral": 120,
                "groupcode": None,
                "name": "330 ХОЗЯЙСТВЕННЫЕ ПРИНАДЛЕЖНОСТИ, ТОВАРЫ ДЛЯ УБОРКИ, СТИРКИ",
                "number": "330",
                "segment_id": "1bfee988-3b2b-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100355,
                "deferral": 120,
                "groupcode": None,
                "name": "335 КУХОННЫЕ ПРИНАДЛЕЖНОСТИ, ПОСУДА, СЕРВИРОВКА",
                "number": "335",
                "segment_id": "1bfee998-3b2b-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100324,
                "deferral": 120,
                "groupcode": None,
                "name": "415 ИЗДЕЛИЯ ЧУЛОЧНО-НОСОЧНЫЕ ЖЕНСКИЕ",
                "number": "415",
                "segment_id": "445edb64-3b2c-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100413,
                "deferral": 60,
                "groupcode": None,
                "name": "300 ТОВАРЫ ДЛЯ ЖИВОТНЫХ",
                "number": "300",
                "segment_id": "ed03b159-3b2c-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100565,
                "deferral": 40,
                "groupcode": None,
                "name": "215 ПРИПРАВЫ, ПРЯНОСТИ, СОЛЬ, СУБЛИМАЦИЯ (ПБП)",
                "number": "215",
                "segment_id": "ed03b186-3b2c-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100656,
                "deferral": 120,
                "groupcode": None,
                "name": "373 ТОВАРЫ ДЛЯ СПОРТА И ОТДЫХА НА ОТКРЫТОМ ВОЗДУХЕ",
                "number": "373",
                "segment_id": "1f54850b-3b3c-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100749,
                "deferral": 120,
                "groupcode": None,
                "name": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА",
                "number": "390",
                "segment_id": "1f54853c-3b3c-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100789,
                "deferral": 40,
                "groupcode": None,
                "name": "220 МАСЛО РАСТИТЕЛЬНОЕ, УКСУС, СОУСЫ, КЕТЧУП, ТОМАТНАЯ ПАСТА",
                "number": "220",
                "segment_id": "f2e8ac60-3b46-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100815,
                "deferral": 40,
                "groupcode": None,
                "name": "235 ДЕСЕРТЫ, ЗАВТРАКИ, КОНСЕРВАЦИЯ СЛАДКАЯ",
                "number": "235",
                "segment_id": "f2e8ac7a-3b46-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100869,
                "deferral": 40,
                "groupcode": None,
                "name": "240 МУКА, КУЛИНАРНЫЕ ДОБАВКИ, САХАР",
                "number": "240",
                "segment_id": "995c701e-3b51-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100880,
                "deferral": 120,
                "groupcode": None,
                "name": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ",
                "number": "395",
                "segment_id": "eb458f67-3bc4-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100895,
                "deferral": 120,
                "groupcode": None,
                "name": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ",
                "number": "400",
                "segment_id": "eb458f76-3bc4-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 100925,
                "deferral": 120,
                "groupcode": None,
                "name": "385 диски, двд, сд, мп3, игры, обучающие удален",
                "number": "385",
                "segment_id": "eb458f8f-3bc4-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 101001,
                "deferral": 40,
                "groupcode": None,
                "name": "245 КОНСЕРВАЦИЯ МЯСНАЯ, РЫБНАЯ, ОВОЩНАЯ, ПРОЧАЯ",
                "number": "245",
                "segment_id": "e1e6cf2f-3bed-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 101092,
                "deferral": 40,
                "groupcode": None,
                "name": "285 ДЕТСКОЕ ПИТАНИЕ",
                "number": "285",
                "segment_id": "0cc835fa-3bf4-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 101201,
                "deferral": 120,
                "groupcode": None,
                "name": "340 УЮТ, ИНТЕРЬЕРНЫЕ РЕШЕНИЯ, ТЕКСТИЛЬ, ХРАНЕНИЕ И УХОД ЗА ОДЕЖДОЙ",
                "number": "340",
                "segment_id": "b8454aa4-3e20-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 101281,
                "deferral": 120,
                "groupcode": None,
                "name": "360 ТОВАРЫ ДЛЯ НОВОГО ГОДА, ПРАЗДНИЧНАЯ УПАКОВКА И СЕРВИРОВКА",
                "number": "360",
                "segment_id": "8ec91311-3e31-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 101695,
                "deferral": 40,
                "groupcode": None,
                "name": "150 МОРОЖЕНОЕ, ЛЁД",
                "number": "150",
                "segment_id": "9b75dddb-3e6f-11dc-8a40-0015c5fb63b2"
            },
            {
                "code": 229,
                "deferral": 40,
                "groupcode": None,
                "name": "280 ПИВО, НАПИТКИ СЛАБОАЛКОГОЛЬНЫЕ",
                "number": "280",
                "segment_id": "9bc1e494-68bd-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 6649,
                "deferral": 40,
                "groupcode": None,
                "name": "130 МАСЛО, МАРГАРИН, МАЙОНЕЗЫ",
                "number": "130",
                "segment_id": "27c8dbf6-68bf-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 7916,
                "deferral": 25,
                "groupcode": None,
                "name": "185 ФРУКТЫ, ЯГОДЫ",
                "number": "185",
                "segment_id": "703dd372-68bf-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 9627,
                "deferral": 40,
                "groupcode": None,
                "name": "225 СНЕКИ",
                "number": "225",
                "segment_id": "cc2c1fc7-68bf-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 10238,
                "deferral": 40,
                "groupcode": None,
                "name": "265 ВОДА, НАПИТКИ БЕЗАЛКОГОЛЬНЫЕ",
                "number": "265",
                "segment_id": "f44ff6f0-68bf-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 10649,
                "deferral": 40,
                "groupcode": None,
                "name": "270 СОКИ, НЕКТАРЫ, МОРСЫ, КОМПОТЫ-НАПИТКИ, СОКОСОДЕРЖАЩИЕ НАПИТКИ",
                "number": "270",
                "segment_id": "0cc73821-68c0-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 11701,
                "deferral": 40,
                "groupcode": None,
                "name": "230 ЧАЙ, КОФЕ, КАКАО",
                "number": "230",
                "segment_id": "38abe371-68c0-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 20341,
                "deferral": 120,
                "groupcode": None,
                "name": "375 КАНЦЕЛЯРСКИЕ ТОВАРЫ И ТОВАРЫ ДЛЯ ПРАЗДНИКА",
                "number": "375",
                "segment_id": "f6624080-68c1-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 20589,
                "deferral": 120,
                "groupcode": None,
                "name": "355 ТОВАРЫ ДЛЯ САДА И ОГОРОДА",
                "number": "355",
                "segment_id": "05822b28-68c2-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 30544,
                "deferral": 14,
                "groupcode": None,
                "name": "275 ТАБАЧНЫЕ ИЗДЕЛИЯ,ЗАЖИГАЛКИ",
                "number": "275",
                "segment_id": "65bef596-68c4-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 34859,
                "deferral": 40,
                "groupcode": None,
                "name": "260 ВИНО",
                "number": "260",
                "segment_id": "7bcad36b-68c5-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 36176,
                "deferral": 40,
                "groupcode": None,
                "name": "255 НАПИТКИ АЛКОГОЛЬНЫЕ КРЕПКИЕ",
                "number": "255",
                "segment_id": "bde10201-68c5-11db-8c00-00142a4b4ec7"
            },
            {
                "code": 159015,
                "deferral": 120,
                "groupcode": None,
                "name": "422 НОСКИ МУЖСКИЕ",
                "number": "422",
                "segment_id": "5dfb73df-0579-11df-8f2e-00188bf8ab79"
            },
            {
                "code": 159255,
                "deferral": 25,
                "groupcode": None,
                "name": "105 МЯСО ОХЛАЖДЕННОЕ, П/Ф ИЗ МЯСА, РЫБЫ И МОРЕПРОДУКТОВ/ СП",
                "number": "105",
                "segment_id": "cfd91666-0aef-11df-8f2e-00188bf8ab79"
            },
            {
                "code": 98673,
                "deferral": 120,
                "groupcode": None,
                "name": "315 АУДИОТЕХНИКА И АКСЕССУАРЫ ДЛЯ АУДИО,ФОТО,ВИДЕО",
                "number": "315",
                "segment_id": "f8d85ad9-3662-11dc-9092-00115bb26e8e"
            },
            {
                "code": 98966,
                "deferral": 120,
                "groupcode": None,
                "name": "380 ИГРЫ, ИГРУШКИ, ДЕТСКАЯ ЛИТЕРАТУРА",
                "number": "380",
                "segment_id": "c980f479-38a5-11dc-9092-00115bb26e8e"
            },
            {
                "code": 171456,
                "deferral": 40,
                "groupcode": None,
                "name": "252 КОНДИТЕРСКИЕ ИЗДЕЛИЯ МУЧНЫЕ/ ПРИВОЗНЫЕ",
                "number": "252",
                "segment_id": "837cc086-da77-11df-910e-00188bf8ab79"
            },
            {
                "code": 171467,
                "deferral": 25,
                "groupcode": None,
                "name": "147 ЯЙЦО",
                "number": "147",
                "segment_id": "416d424b-da79-11df-910e-00188bf8ab79"
            },
            {
                "code": 308899,
                "deferral": 10,
                "groupcode": None,
                "name": "900 СПЕЦОДЕЖДА",
                "number": "900",
                "segment_id": "f834fb75-faba-11e5-9495-00505691702c"
            },
            {
                "code": 102241,
                "deferral": 40,
                "groupcode": None,
                "name": "170 СЫР ПРИЛАВОК",
                "number": "170",
                "segment_id": "06543865-40cd-11dc-96b4-0015c5fb63b2"
            },
            {
                "code": 136421,
                "deferral": 120,
                "groupcode": None,
                "name": "345 ТОВАРЫ ДЛЯ МЕЛКОГО РЕМОНТА",
                "number": "345",
                "segment_id": "076ba190-934e-11dd-972d-00188b8143a0"
            },
            {
                "code": 238318,
                "deferral": 25,
                "groupcode": None,
                "name": "184 ЦВЕТЫ ЖИВЫЕ, РАССАДА",
                "number": "184",
                "segment_id": "385257e3-39e6-11e3-974c-000c2989cc5b"
            },
            {
                "code": 238400,
                "deferral": 25,
                "groupcode": None,
                "name": "277 НАПИТКИ В РОЗЛИВ",
                "number": "277",
                "segment_id": "7d63fe4e-3a09-11e3-974c-000c2989cc5b"
            },
            {
                "code": 85541,
                "deferral": 120,
                "groupcode": None,
                "name": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА",
                "number": "327",
                "segment_id": "0a6200c5-c26c-11db-9b3a-003048831826"
            },
            {
                "code": 98111,
                "deferral": 40,
                "groupcode": None,
                "name": "165 РЫБА, МОРЕПРОДУКТЫ ЗАМОРОЖЕННЫЕ",
                "number": "165",
                "segment_id": "b1d875c7-34be-11dc-9f4b-00115bb26e8e"
            },
            {
                "code": 98293,
                "deferral": 120,
                "groupcode": None,
                "name": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ",
                "number": "290",
                "segment_id": "940ecc0a-34e4-11dc-a224-00115bb26e8e"
            },
            {
                "code": 98498,
                "deferral": 120,
                "groupcode": None,
                "name": "305 ТОВАРЫ ДЛЯ АВТОЛЮБИТЕЛЕЙ",
                "number": "305",
                "segment_id": "4c601a52-35a5-11dc-a224-00115bb26e8e"
            },
            {
                "code": 104489,
                "deferral": 120,
                "groupcode": None,
                "name": "320 ЭЛЕКТРОТОВАРЫ",
                "number": "320",
                "segment_id": "02906ce9-4a0d-11dc-a920-00123fffe885"
            },
            {
                "code": 99918,
                "deferral": 120,
                "groupcode": None,
                "name": "427 ОДЕЖДА МУЖСКАЯ ЖЕНСКАЯ, АКСЕССУАРЫ",
                "number": "427",
                "segment_id": "b777b87c-3b07-11dc-ab8e-00115bb26e8e"
            },
            {
                "code": 102372,
                "deferral": 40,
                "groupcode": None,
                "name": "180 РЫБНАЯ ГАСТРОНОМИЯ",
                "number": "180",
                "segment_id": "ce2833a3-4144-11dc-ac24-00123fffe885"
            },
            {
                "code": 102381,
                "deferral": 25,
                "groupcode": None,
                "name": "205 КУЛИНАРИЯ, САЛАТЫ, ПОЛУФАБРИКАТЫ, ГОТОВЫЕ БЛЮДА / ПРИВОЗНАЯ",
                "number": "205",
                "segment_id": "ce2833aa-4144-11dc-ac24-00123fffe885"
            },
            {
                "code": 102392,
                "deferral": 25,
                "groupcode": None,
                "name": "135 МОЛОЧНЫЕ ПРОДУКТЫ",
                "number": "135",
                "segment_id": "65b67f92-4174-11dc-ac24-00123fffe885"
            },
            {
                "code": 102450,
                "deferral": 40,
                "groupcode": None,
                "name": "140 СЫР П/П",
                "number": "140",
                "segment_id": "65b67fad-4174-11dc-ac24-00123fffe885"
            },
            {
                "code": 102467,
                "deferral": 25,
                "groupcode": None,
                "name": "175 КОЛБАСНЫЕ ИЗДЕЛИЯ П\\П",
                "number": "175",
                "segment_id": "65b67fb9-4174-11dc-ac24-00123fffe885"
            },
            {
                "code": 216008,
                "deferral": 120,
                "groupcode": None,
                "name": "435 ДЕТСКОЕ НИЖНЕЕ БЕЛЬЕ И ЧУЛОЧНО-НОСОЧНЫЕ ИЗДЕЛИЯ",
                "number": "435",
                "segment_id": "e81bb894-3d13-11e2-ac72-2c768a4f5c97"
            },
            {
                "code": 103912,
                "deferral": 120,
                "groupcode": None,
                "name": "410 БЕЛЬЕ НИЖНЕЕ ЖЕНСКОЕ",
                "number": "410",
                "segment_id": "ad2b2aea-46c6-11dc-af92-00123fffe885"
            },
            {
                "code": 99549,
                "deferral": 25,
                "groupcode": None,
                "name": "155 ПТИЦА ОХЛАЖДЕННАЯ",
                "number": "155",
                "segment_id": "48e62aea-3a56-11dc-afd8-00115bb26e8e"
            },
            {
                "code": 99638,
                "deferral": 25,
                "groupcode": None,
                "name": "107 МЯСО И МЯСНЫЕ П/Ф ОХЛАЖДЕННЫЕ ПРИВОЗНЫЕ",
                "number": "107",
                "segment_id": "48e62afb-3a56-11dc-afd8-00115bb26e8e"
            },
            {
                "code": 99820,
                "deferral": 40,
                "groupcode": None,
                "name": "160 МЯСО ЗАМОРОЖЕННОЕ",
                "number": "160",
                "segment_id": "c775f6fb-3a7b-11dc-afd8-00115bb26e8e"
            },
            {
                "code": 99841,
                "deferral": 10,
                "groupcode": None,
                "name": "110 ХЛЕБ ПРИВОЗНОЙ",
                "number": "110",
                "segment_id": "b1f90a34-3a8d-11dc-afd8-00115bb26e8e"
            },
            {
                "code": 133793,
                "deferral": 120,
                "groupcode": None,
                "name": "377 ПЕРИОДИЧЕСКИЕ ПЕЧАТНЫЕ ИЗДАНИЯ",
                "number": "377",
                "segment_id": "65a470ec-56ce-11dd-b385-00188b8143a0"
            },
            {
                "code": 133795,
                "deferral": 120,
                "groupcode": None,
                "name": "450 УПАКОВКА ДЛЯ ПОКУПОК",
                "number": "450",
                "segment_id": "65a470f0-56ce-11dd-b385-00188b8143a0"
            },
            {
                "code": 97296,
                "deferral": 120,
                "groupcode": None,
                "name": "425 БЕЛЬЕ НИЖНЕЕ МУЖСКОЕ",
                "number": "425",
                "segment_id": "904c5b73-3101-11dc-b736-00115bb26e8e"
            },
            {
                "code": 97433,
                "deferral": 25,
                "groupcode": None,
                "name": "190 ОВОЩИ, ЗЕЛЕНЬ, СОЛЕНИЯ",
                "number": "190",
                "segment_id": "f32e540b-332f-11dc-b736-00115bb26e8e"
            },
            {
                "code": 97480,
                "deferral": 120,
                "groupcode": None,
                "name": "430 ДЕТСКАЯ ОДЕЖДА, ОБУВЬ, АКСЕССУАРЫ К ОДЕЖДЕ",
                "number": "430",
                "segment_id": "3630ad85-3351-11dc-b736-00115bb26e8e"
            },
            {
                "code": 132699,
                "deferral": 40,
                "groupcode": None,
                "name": "152 КУЛИНАРНЫЕ ПОЛУФАБРИКАТЫ ЗАМОРОЖЕННЫЕ",
                "number": "152",
                "segment_id": "8182241e-3db7-11dd-b8af-00188b8143a0"
            },
            {
                "code": 135605,
                "deferral": 40,
                "groupcode": None,
                "name": "162 ПТИЦА ЗАМОРОЖЕННАЯ",
                "number": "162",
                "segment_id": "00743ca3-7ec9-11dd-bb47-00188b8143a0"
            },
            {
                "code": 135611,
                "deferral": 10,
                "groupcode": None,
                "name": "167 РЫБА ОХЛАЖДЕННАЯ",
                "number": "167",
                "segment_id": "00743ca6-7ec9-11dd-bb47-00188b8143a0"
            },
            {
                "code": 135639,
                "deferral": 40,
                "groupcode": None,
                "name": "217 МАКАРОНЫ, КРУПЫ, ГАРНИРЫ",
                "number": "217",
                "segment_id": "00743ccb-7ec9-11dd-bb47-00188b8143a0"
            },
            {
                "code": 105033,
                "deferral": 120,
                "groupcode": None,
                "name": "445 ОБУВЬ МУЖСКАЯ И ЖЕНСКАЯ",
                "number": "445",
                "segment_id": "d59eeacc-4ac9-11dc-bf29-00123fffe885"
            }
        ])

    def downgrade(self):
        self.db.wares_group.drop()
