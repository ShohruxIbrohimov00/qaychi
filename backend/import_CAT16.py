"""
CAT 16G, 16H, 143H TXK reglamentlarini (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODELS_LIST = ["16G", "16H", "143H"]
CYCLE_HOURS = 3000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Начальные 250 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Начальные 250 м/ч",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "34",
                "name": "Клапана ДВС (Начальные 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Регулировка клапанов ДВС после первых 250 моточасов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (250 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "20",
                "name": "Система охлаждения (присадка)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Дополнительное введение присадки в систему охлаждения",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Гидроцилиндр смещения центра рамы",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка гидроцилиндра смещения центра рамы",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "22",
                "name": "Гидроцилиндр подъема отвала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка гидроцилиндра подъема отвала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "23",
                "name": "Моторное масло и фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и масляного фильтра ДВС, отбор проб",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "24",
                "name": "Картеры сдвоенного привода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка картеров сдвоенного привода",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Картер КПП и дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла и отбор проб картера КПП и дифференциала",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка работы тормозов",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка, корректировка давления в шинах",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр на наличие трещин в элементах несущих конструкций шасси",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Приводные ремни вентилятора и генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка приводных ремней вентилятора и генератора",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек, устранение утечек рукавов",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Момент затяжки резьбовых соединений ответственных узлов и агрегатов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверка, затяжка резьбовых соединений крепления ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Осушитель воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка осушителя воздуха",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Визуальное определение радиальных перемещений реактивных тяг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, замер радиальных перемещений реактивных тяг, поперечных балок и гидроцилиндров в шарнирных соединениях",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "35",
                "name": "Масляные и сетчатые фильтры КПП и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляных фильтров и очистка сетчатых фильтров КПП и дифференциала",
                "parts": [
                    {"name": "Фильтр масляный КПП и дифференциала", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Гидросистема (замена масляного фильтра)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидросистемы",
                "parts": [
                    {"name": "Фильтр масляный гидросистемы", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "37",
                "name": "Рама",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, осмотр рамы",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Топливная система (фильтры)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена, очистка топливных фильтров",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Колпачок и сетчатый фильтр заливной горловины топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка колпачка и сетчатого фильтра заливной горловины топливного бака",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Сапун картера ДВС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера ДВС",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Приводной вал гидронасоса",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка приводного вала гидронасоса",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Подшипники осей передних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла подшипников осей передних колес",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "43",
                "name": "Масло КПП и дифференциале",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла КПП и в дифференциале",
                "parts": [
                    {"name": "Трансмиссионное масло КПП и дифференциала", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "44",
                "name": "Осушитель воздуха (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена влагопоглотителя осушителя воздуха, закачка",
                "parts": [
                    {"name": "Влагопоглотитель осушителя воздуха", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Конструкция защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр конструкции защиты при опрокидывании машины",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "46",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла гидросистемы",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Масло в картере сдвоенного привода",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере сдвоенного привода (тандема)",
                "parts": [
                    {"name": "Трансмиссионное масло сдвоенного привода", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "48",
                "name": "Масло в картере привода поворотного круга",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в картере привода поворотного круга",
                "parts": [
                    {"name": "Трансмиссионное масло поворотного круга", "part_number": None, "brand": "CAT TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Зазор клапанов ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Регулировка зазора клапанов ДВС",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Вращатели клапанов ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка вращателей клапанов ДВС",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (3000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "51",
                "name": "Охлаждающая жидкость системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена охлаждающей жидкости системы охлаждения",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "CAT ELC", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_CAT16.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_CAT16.py --dry-run   -> faqat ko'rsatadi
#   python import_CAT16.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)
