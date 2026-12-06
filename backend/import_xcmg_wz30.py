"""
XCMG WZ30-25 ekskavator-pogruzchigi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию «ЭКСКОВАТОР ПОГРУЗЧИК XCMG WZ30-25»» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "XCMG"
MODELS_LIST = ["WZ30-25", "WZ30", "WZ-30-25"]
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Фильтр топливный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтрующий элемент топливной системы (РЭ)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Фильтр масляный КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтрующий элемент коробки переключения передач (КПП) (РЭ)",
                "parts": [
                    {"name": "Масляный фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Заслонки двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверить и отрегулировать зазоры заслонок двигателя (РЭ)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Моторное масло и фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Заменить моторное масло двигателя и фильтрующий элемент моторного масла (РЭ)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "XCMG", "quantity": 14.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "5",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Измерить и заправить жидкость аккумулятора, очистить поверхность, смазать наконечники тонким слоем вазелина (РЭ)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Передняя и задняя рама, рабочее оборудование",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить на наличие трещин и ослабления рабочее устройство, переднюю и заднюю рамы, несущие сварочные швы вспомогательной рамы, крепежные болты; закрепить гайки ступицы (РЭ)",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Барабан стояночного тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние износа барабана стояночного тормоза (РЭ)",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Шкив вентилятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Отрегулировать степень натяжения шкива вентилятора (прогиб нормального ремня при нажатии посередине — прибл. 10 мм) (РЭ)",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Смазка шарниров и цилиндров рабочего устройства",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Заправить смазочные точки рабочего устройства и гидроцилиндров консистентной смазкой (РЭ)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "10",
                "name": "Электрическая часть",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить звуковой сигнал, световые приборы и электрооборудование кабины (РЭ)",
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
        "title": "Техническое обслуживание после первых 500 м/ч (каждые 500 м/ч)",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "1",
                "name": "Масло КПП (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Заменить масло в коробке передач (КПП) (РЭ)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП TO-4", "part_number": None, "brand": "XCMG", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Передняя и задняя рама (соединительные болты)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Закрепить соединительные болты передней и задней рамы (РЭ)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Ручной (стояночный) тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и отрегулировать зазор ручного тормоза (РЭ)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Смазка карданных валов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смазывание: заправить смазочные точки главного приводного вала, передних и задних приводных валов смазкой (РЭ)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "XCMG", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Тормозной диск",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить износ дискового тормоза и остаточную толщину тормозной шайбы (РЭ)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "1",
                "name": "Масло переднего и заднего мостов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Заменить трансмиссионное масло переднего и заднего мостов (РЭ)",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "XCMG", "quantity": 32.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Гидравлическое масло и вентиляция КПП/гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.2,
                "description": "Заменить масло гидросистемы, очистить вентиляционное отверстие КПП и гидротрансформатора (РЭ)",
                "parts": [
                    {"name": "Гидравлическое масло HO46-HM", "part_number": None, "brand": "XCMG", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Гидравлический масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить гидравлический фильтр гидросистемы (РЭ)",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Тормозное масло",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Очистить и проверить форсаж тормоза, заменить тормозное масло; поднять раму домкратом, вращать колеса, проверить тормоза (РЭ)",
                "parts": [
                    {"name": "Тормозная жидкость / масло", "part_number": None, "brand": "XCMG", "quantity": 4.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Шарнирные штифты и приводные валы (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смазывание: заправить шарнирные штифты, передний и задний приводные валы, главный приводной вал тавотом (РЭ)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "XCMG", "quantity": 0.8, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "6",
                "name": "Турбинный нагнетатель (турбокомпрессор)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Отрегулировать зазор крыльчаток турбинного нагнетателя, закрепить все крепежные детали (РЭ)",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Воздушный фильтр (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить воздушный фильтр двигателя в сборе (элементы) (РЭ)",
                "parts": [
                    {"name": "Элемент воздушного фильтра ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "1",
                "name": "Двигатель (проверка и ремонт по РЭ YC4A110-T310)",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.5,
                "description": "Проверить и отремонтировать двигатель в соответствии с руководством по эксплуатации дизельного двигателя YC4A110-T310 (РЭ)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "КПП и гидравлический трансформатор",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.0,
                "description": "Проверить и отремонтировать коробку передач и гидротрансформатор (РЭ)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Передний и задний мосты, дифференциал, бортовой редуктор",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.0,
                "description": "Проверить передний и задний мост, дифференциал, бортовой редуктор (РЭ)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Рабочий цилиндр (герметичность)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "С помощью естественного спада рабочего цилиндра проверить герметичность многоканального клапана цилиндра (РЭ)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Рамы и сварочные швы",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить, имеются ли трещины сварочных швов рабочего устройства, рамы, проверить затяжку болтов и гаек (РЭ)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Диски колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить сварочные швы обода колеса и скорректировать деформацию (РЭ)",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить рабочее состояние генератора (РЭ)",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить рабочее состояние стартера (РЭ)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_xcmg_wz30.py             -> yangi ishlarni qo'shadi
#   python import_xcmg_wz30.py --dry-run   -> faqat ko'rsatadi
#   python import_xcmg_wz30.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)