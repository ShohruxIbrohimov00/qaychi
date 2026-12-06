"""
HITACHI EH4000AC-3 karyer samosvali uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, TXK-3000, TXK-6000, TXK-8000, TXK-12000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: HITACHI EH4000AC-3 Foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "HITACHI"
MODELS_LIST = ["EH4000AC-3", "EH4000AC3"]
CYCLE_HOURS = 12000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через 250 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "11",
                "name": "Замена моторного масла ДВС и масляных фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить масло ДВС 260 литр и фильтр масляный 4 шт (РЭ стр. 7-23)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "Hitachi / Cummins", "quantity": 260.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Hitachi", "quantity": 4.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Колесные редукторы (уровень масла, фильтр, сапун)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Проверить уровень трансмиссионного масла в колесных редукторах. Заменить фильтр трансмиссионного масла колесных редукторов. Заменить сапун колесных редукторов (РЭ стр. 7-23)",
                "parts": [
                    {"name": "Фильтр трансмиссионный колесных редукторов", "part_number": None, "brand": "Hitachi", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Сапун колесных редукторов", "part_number": None, "brand": "Hitachi", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "13",
                "name": "Гидравлическая система (слив отстоя из гидробака)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слить отстой из гидробака (РЭ стр. 7-23)",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Топливная система (слив отстоя, замена фильтров грубой и тонкой очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Слить отстой из топливного бака. Заменить фильтр топливный грубой очистки. Заменить фильтр топливный тонкой очистки. Проверить топливные шланги на трещины и погнутость (РЭ стр. 7-23, 7-24)",
                "parts": [
                    {"name": "Топливный фильтр грубой очистки (сепаратор)", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Кондиционер (хладон, натяжение ремня, затяжка креплений)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить количество хладона. Проверить натяжение ремня привода компрессора. Проверить моменты затяжки крепления (РЭ стр. 7-26)",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Выключатель аварийного останова двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверить работоспособность выключателя аварийного останова двигателя (РЭ стр. 7-26)",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Слив отстоя из бака охлаждения задних тормозов",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слить отстой из масляного бака охлаждения задних тормозов (РЭ стр. 7-26)",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Подвеска, колеса и шины (смазка передних колес)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Проверить и произвести смазку передних колес (РЭ стр. 7-27)",
                "parts": [
                    {"name": "Пластичная смазка ступиц", "part_number": None, "brand": "Hitachi", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Протяжка крепежей, пожаротушение, АСУ ГТК/GPS и видеонаблюдение",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверить моменты затяжки болтов и гаек (РЭ 7-139). Провести техническое обслуживание системы автоматического пожаротушения (ANSUL, ССПБ, REACTON). Произвести ТО оборудования GPS, АСУ ГТК и видеонаблюдения",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Шланги и штуцеры (осмотр покрытия и наконечников)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить покрытые и наконечники шлангов и штуцеры (РЭ стр. 7-56)",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Гидролинии (сварные швы, стыки и хомуты)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить сварные швы, сварные поверхности стыков и хомуты гидролиний (РЭ стр. 7-57)",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Маслоохладитель (фланцевые соединения, хомуты и шланги)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить контактные поверхности фланцевых соединений, хомуты и шланги маслоохладителя (РЭ стр. 7-57)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через 500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "23",
                "name": "Очистка сапунов колесных редукторов (2 шт)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить сапун колесных редукторов. Кол-во 2 шт (РЭ стр. 7-24)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Очистка сердцевины маслоохладителя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистить сердцевину маслоохладителя от пыли и загрязнений (РЭ стр. 7-24)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Замена элемента полнопоточного фильтра гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить элемент полнопоточного фильтра гидравлической системы (РЭ стр. 7-24)",
                "parts": [
                    {"name": "Элемент полнопоточного фильтра гидросистемы", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "26",
                "name": "Очистка сапуна топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить сапун топливного бака (РЭ стр. 7-24)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Система охлаждения (присадка DCA4 и фильтры очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Проверить концентрацию присадки DCA4 в охлаждающей жидкости. Заменить фильтры очистки охлаждающей жидкости. Кол-во 2 шт (РЭ стр. 7-25)",
                "parts": [
                    {"name": "Фильтр очистки охлаждающей жидкости", "part_number": None, "brand": "Hitachi", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "28",
                "name": "Очистка сердцевины конденсатора кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить сердцевину конденсатора кондиционера (РЭ стр. 7-26)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Датчики гидроцилиндров подвески и угольные щетки генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить датчики давления в гидроцилиндрах подвески. Проверить и очистить угольные щетки генератора, в том числе контактирующие с карданным валом (РЭ стр. 7-26, 7-27)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Тормозная система, гидроаккумуляторы и маслоохладитель тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить работу рабочего и стояночного тормоза. Проверить гидроаккумуляторы. Очистить маслоохладитель задних тормозов (РЭ стр. 7-26)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Проверка цилиндров и шарниров подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить техническое состояние цилиндров и элементов подвески (РЭ стр. 7-27)",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Смазка насоса и карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Производить смазку насоса и карданного вала (РЭ стр. 7-28)",
                "parts": [
                    {"name": "Консистентная смазка", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через 1000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "33",
                "name": "Замена фильтров предварительной и тонкой очистки топлива",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить фильтр предварительной очистки топлива (1 шт). Заменить фильтр очистки топлива (РЭ стр. 7-25)",
                "parts": [
                    {"name": "Фильтр предварительной очистки топлива", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Передний мост и смазка подшипников передних колес",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 1.2,
                "description": "Проверить передний мост. Производить смазку подшипников передних колес (РЭ стр. 7-25)",
                "parts": [
                    {"name": "Смазка подшипников колес", "part_number": None, "brand": "Hitachi", "quantity": 3.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через 2000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "35",
                "name": "Замена масла и фильтра колесных редукторов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить трансмиссионное масло колесных редукторов (каждый редуктор по 150 л, итого 300 л). Заменить фильтр трансмиссионного масла (РЭ стр. 7-41)",
                "parts": [
                    {"name": "Трансмиссионное масло колесных редукторов", "part_number": None, "brand": "Hitachi", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр трансмиссионного масла", "part_number": None, "brand": "Hitachi", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Замена гидравлического масла, линейного фильтра и сапуна гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить элемент линейного фильтра (1 шт). Заменить рабочую жидкость гидросистемы (750 л). Заменить сапун гидробака (РЭ стр. 7-45)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Hitachi", "quantity": 750.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Элемент линейного фильтра гидросистемы", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "37",
                "name": "Замена сапуна топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить сапун топливного бака (РЭ стр. 7-63)",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "38",
                "name": "Замена масла охлаждения задних тормозов и фильтров контура",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Заменить охлаждающую жидкость (масло) задних тормозов (250 л). Заменить всасывающий фильтр (1 шт). Заменить элемент линейного фильтра (1 шт) (РЭ стр. 7-121)",
                "parts": [
                    {"name": "Масло охлаждения тормозов", "part_number": None, "brand": "Hitachi", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Всасывающий фильтр контура тормозов", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Линейный фильтр контура тормозов", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Замена смазки передних колес (по 17.5 л на колесо)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить смазку передних колес (каждое колесо по 17,5 л, итого 35 л) (РЭ стр. 7-133)",
                "parts": [
                    {"name": "Консистентная смазка ступиц передних колес", "part_number": None, "brand": "Hitachi", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "40",
                "name": "Смазка электродвигателя привода колеса",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Производить смазку электродвигателя привода колеса (РЭ стр. 7-28)",
                "parts": [
                    {"name": "Смазка тяговых электродвигателей", "part_number": None, "brand": "Hitachi", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-3000 (Har 3000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через 3000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "41",
                "name": "Смазка тягового генератора переменного тока (AC)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Производить смазку тягового генератора переменного тока (АС) (РЭ стр. 7-28)",
                "parts": [
                    {"name": "Смазка тягового генератора", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-6000 (Har 6000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание через 6000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "42",
                "name": "Замена датчика давления в системе рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить датчик давления в системе рулевого управления (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Датчик давления рулевого управления", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "43",
                "name": "Замена клапана «ИЛИ» гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить клапан «ИЛИ» гидравлической системы (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Клапан «ИЛИ» гидросистемы", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-8000 (Har 8000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание через 8000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "44",
                "name": "Замена топливного шланга ВД и шланга обогревателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Заменить топливный шланг высокого давления (от бака на насос). Заменить шланг обогревателя (от обогревателя на двигатель) (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Топливный шланг ВД", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Шланг подогревателя двигателя", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "45",
                "name": "Тормозная система (уплотнения, шланги, электромагнитный клапан)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить уплотнения клапана управления тормоза. Заменить уплотнения суппортов рабочего и стояночного тормоза. Заменить тормозные шланги рабочего и стояночного тормоза. Заменить электромагнитный клапан стояночного тормоза и соединение проводов (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Ремкомплект уплотнений тормозных суппортов", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Комплект тормозных шлангов", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Электромагнитный клапан стояночного тормоза", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "46",
                "name": "Рулевая система (шланг рулевого управления и уплотнения гидроцилиндров)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить шланг рулевого управления. Заменить уплотнения гидроцилиндров рулевого управления (резиновые детали). Заменить резиновые детали клапана рулевого управления (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Комплект шлангов рулевого управления", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Ремкомплект уплотнений гидроцилиндров рулевого управления", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "47",
                "name": "Гидравлическая система (всасывающий, нагнетательный шланги и гидролинии)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить всасывающий и нагнетательный шланги насоса. Заменить шланг гидроаккумулятора. Заменить шланг гидролинии подъема кузова (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Комплект основных шлангов гидросистемы (всасывающий, нагнетательный, подъема)", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-12000 (Har 12000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-12000",
        "hour": 12000,
        "title": "Техническое обслуживание через 12000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "48",
                "name": "Электрическая система (замена датчиков подвески, кузова, тормозов и аварийного останова)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить датчик давления в подвеске. Заменить датчик угла наклона кузова. Заменить датчик положения кузова. Заменить датчик в тормозной системе. Заменить выключатель аварийного останова двигателя (РЭ стр. 7-20)",
                "parts": [
                    {"name": "Датчик давления в подвеске", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Датчик угла наклона кузова", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Датчик положения кузова", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Датчик тормозной системы", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Выключатель аварийного останова двигателя", "part_number": None, "brand": "Hitachi", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_hitachi_eh4000.py             -> yangi ishlarni qo'shadi
#   python import_hitachi_eh4000.py --dry-run   -> faqat ko'rsatadi
#   python import_hitachi_eh4000.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)