"""
CAT IT28G TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "IT28G"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масло и масляный фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и масляного фильтра двигателя. Отбор проб масла",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Уровень электролита в аккумуляторе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка, доливка при необходимости. Очистка поверхности аккумулятора, смазка всех соединений вазелином",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Передний и задний мосты и их кронштейны",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка отсутствия слабины или трещин сварных швов, а также всех крепежных изделий рабочего оборудования",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка степени износа стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Натяжение приводного ремня вентилятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения приводного ремня вентилятора (нормальное отклонение при нажатии 6 кг — прибл. 10 см). Затянуть крепежные болты",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Смазка штоков и шарниров рабочих цилиндров",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Осмотр и смазка консистентной смазкой зеркал штоков рабочих цилиндров ковша, рычагов ковша и рулевого управления",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "8",
                "name": "Зазор воздухозаборника двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка зазора воздухозаборника двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (500 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "9",
                "name": "Фильтр гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра гидравлического бака",
                "parts": [
                    {"name": "Фильтр гидробака", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "10",
                "name": "Фильтр гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра гидравлической системы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "11",
                "name": "Фильтр рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра коробки передач",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "13",
                "name": "Крепление болтов переднего и заднего моста и рамы агрегата",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Протяжка крепежных болтов переднего и заднего моста и рамы агрегата",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Зазор стояночного тормоза",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка зазора стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Тормозные диски основного и стояночного тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка степени износа тормозных дисков основного и стояночного тормоза",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "16",
                "name": "Фильтр водяной",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена водяного фильтра (фильтра охлаждающей жидкости)",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости (водяной)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "17",
                "name": "Масло КПП и фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла КПП и фильтра коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "18",
                "name": "Усилитель тормозной системы и тормозная жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Проверка, очистка усилителя тормозной системы, замена тормозной жидкости",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "CAT", "quantity": 4.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Топливный бак и фильтрующие элементы топливной системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.2,
                "description": "Очистка, промывка топливного бака и фильтрующих элементов топливной системы",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Зазор резьбовых соединений системы турбонаддува",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Регулировка и протяжка резьбовых соединений системы турбонаддува",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "21",
                "name": "Фильтр кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить фильтр кабины",
                "parts": [
                    {"name": "Фильтр кабины воздушный", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Диагностика двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.5,
                "description": "Диагностика двигателя в соответствии с его инструкцией по эксплуатации",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Диагностика коробки передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Диагностика коробки передач",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Диагностика переднего и заднего моста, дифференциалов и редукторов ступиц",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка переднего и заднего моста, дифференциалов и редукторов ступиц по отдельности",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Диагностика рулевого управления и рулевого клапана",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Диагностика рулевого управления и рулевого клапана, регулировка угла поворота",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Проверка герметичности многоцелевых клапанов и рабочих цилиндров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверка герметичности многоцелевых клапанов и рабочих цилиндров при опускании под собственной тяжестью, измерение рабочего давления",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Проверка трещин на рабочем приспособлении и сварных швах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка трещин на рабочем приспособлении и сварных швах, проверка затяжки всех крепежных изделий",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Масло дифференциала и бортовых редукторов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла дифференциала и бортовых редукторов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Масло гидравлическое",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена гидравлического масла",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_28g.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_28g.py --dry-run   -> faqat ko'rsatadi
#   python import_28g.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
