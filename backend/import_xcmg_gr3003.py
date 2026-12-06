"""
XCMG GR3003 оg'ir avtogreyderi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию «Автогрейдера GR3003»» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "XCMG"
MODELS_LIST = ["GR3003", "GR-3003"]
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "23",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замените топливный фильтрующий элемент (РЭ стр. 2)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "24",
                "name": "Масляный фильтр ускорителя (КПП)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замените масляный фильтр ускорителя (РЭ стр. 2)",
                "parts": [
                    {"name": "Масляный фильтр ускорителя/трансмиссии", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "25",
                "name": "Выпуск воздуха ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте и при необходимости отрегулируйте выпуск воздуха для двигателя (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Фильтр для смазочного масла",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистите фильтры для смазочного масла. Дизельное топливо и масло ускорителя (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте электролит батареи, при необходимости пополните его большим количеством и очистите поверхность. Аккумулятор примените вазелин к каждому соединению (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Рама (трещины в сварных соединениях)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверьте, нет ли ослабления или трещин в сварных положениях или всех крепежных винтах рабочего механизма, передней и задней рамы, передней и задней оси. Закрепите болты на колесных дисках (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния стояночного тормоза (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Ремень вентилятора (регулировка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Отрегулируйте натяжение ремня вентилятора. Нажмите центральную точку между шкивом двигателя и шкивом вентилятора (сила около 6кг). Нормальная гибкость натяжения ремня составляет около 10мм (РЭ стр. 2)",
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
        "title": "Техническое обслуживание через каждые 500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "32",
                "name": "Крепежные работы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Закрепите крепежные болты на передней и задней оси и раме машины (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Ручной тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и отрегулировать зазор ручного тормоза (РЭ стр. 2)",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Масло ДВС (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замените смазочное масло ДВС (РЭ стр. 2)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "XCMG", "quantity": 42.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Тормозная система (износ)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте состояние износа тормозного устройства (РЭ стр. 2)",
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
        "title": "Техническое обслуживание через каждые 1000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "37",
                "name": "Масло трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените гидравлическое масло трансмиссии и очистите масляный фильтр (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП TO-4", "part_number": None, "brand": "XCMG", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "38",
                "name": "Масло переднего и заднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замените трансмиссионное масло переднего и заднего моста, для колес с червячным колесом (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "XCMG", "quantity": 75.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "39",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замените гидравлическое масло для гидравлической системы и очистите масляный фильтр, очистите вентиляционное отверстие спидометра и гидротрансформатора (РЭ стр. 3)",
                "parts": [
                    {"name": "Гидравлическое масло HO46-HM", "part_number": None, "brand": "XCMG", "quantity": 290.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидравлический", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "40",
                "name": "Тормозное устройство",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте тормозное устройство (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Топливный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистите фильтр бака дизельного масла (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Цепь коробки баланса",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверьте эластичность цепи коробки баланса, при необходимости отрегулируйте (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Зазор вращения (лезвие и петли вращения)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверьте ориентированный зазор лезвия и петли вращения, при необходимости отрегулируйте (РЭ стр. 3)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "45",
                "name": "Двигатель (диагностика и ТО)",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.5,
                "description": "Провести проверку и техническое обслуживание двигателя в соответствии с инструкцией по эксплуатации двигателя (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Ускоритель и коробка передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.0,
                "description": "Провести проверку и техническое обслуживание для ускорителя и коробки передач (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Передняя и задняя ось",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.8,
                "description": "Проверьте в разрезе переднюю и заднюю ось (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Рабочие цилиндры",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверьте состояние уплотнения для многоходовых клапанов и рабочих цилиндров в соответствии с естественным падением количества рабочих цилиндров. А также измерьте рабочее давление в системе (РЭ стр. 3)",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Рама (трещины и крепления)",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверьте, есть ли какой-либо механизм работы трещины и сварное положение рамы. А также проверку крепления всех винтов и болтов. Проверьте колесные диски, положение сварки и загруженные детали, и почините их, если они деформированы (РЭ стр. 3)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_xcmg_gr3003.py             -> yangi ishlarni qo'shadi
#   python import_xcmg_gr3003.py --dry-run   -> faqat ko'rsatadi
#   python import_xcmg_gr3003.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)