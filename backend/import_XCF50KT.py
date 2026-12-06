"""
XCMG TY 160 (XCF50KT) TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "UzXCMG"
MODEL = "XCF50KT"
CYCLE_HOURS = 1000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Техническое обслуживание через первые 250 моточасов - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание через первые 250 моточасов работы бульдозера",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масло ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в двигателе после первых 250 моточасов",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 24.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтрующие элементы ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент тонкой и грубой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой/грубой очистки", "part_number": None, "brand": "XCMG", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в силовой коробке передач (включая гидротрансформатор) и промыть фильтр грубой очистки",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Фильтр поворота",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Промывать фильтр грубой очистки устройства поворотного сцепления (включая конусную коробку передач)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Масло и фильтр гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить масло рабочего бака гидросистемы и заменить фильтрующие элементы",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 85.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидравлического бака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов работы бульдозера",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "7",
                "name": "Замена масла бортового редуктора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить уровень масла бортового редуктора, при необходимости долить",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Масло гидросистемы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в гидробаке, при необходимости долить до уровня",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Смазка бульдозера",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Заправить консистентной смазкой: вильчатую опору цилиндра (4 места), поперечный вал цилиндра (2 места), откидное основание поршневого стержня, подкос",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "10",
                "name": "Замена масла ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Слить масло при температуре около 60°С для полного удаления загрязнений",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 24.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "11",
                "name": "Масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтрующие элементы ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Проверка напряжение аккумуляторных батарей",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Подключить массу, проверить напряжение АКБ (25±1)В, проверить контрольные приборы",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Натяжение ремня генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Проверить и отрегулировать натяжение ремня генератора",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтрующий элемент фильтра силовой коробки передач",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Болты гусеница",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и затянуть ослабленные болты гусениц",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Топливных фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент тонкой и грубой очистки, промыть сетку топливного бака",
                "parts": [
                    {"name": "Топливный фильтр тонкой/грубой очистки", "part_number": None, "brand": "XCMG", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "17",
                "name": "Фильтр поворота",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтр грубой очистки устройства поворотного сцепления, заменить фильтропакет",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Воздушный фильтр",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить, очистить и при необходимости заменить воздушный фильтр",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "19",
                "name": "Радиаторов системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить надежность крепления радиаторов, при необходимости подтянуть соединения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов работы бульдозера",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "20",
                "name": "Аэрационной установки корпуса КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить техническое состояние, промыть системы аэрации корпуса КПП",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Аэрационной установки поворотного сцепления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить техническое состояние, промыть системы аэрации поворотного сцепления",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Аэрационной установки корпуса окончательной КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить техническое состояние, промыть системы аэрации конечной КПП",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 моточасов работы бульдозера",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "23",
                "name": "Смазка бульдозера (ТО-1000)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Заправить консистентной смазкой: упорный подшипник полувала (2 места), карданный вал (2 места)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "24",
                "name": "Силовой коробки передачи",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Промывать корпуса силовой коробки передачи (включая корпус ГТ) и грубый фильтр",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Масло кожуха поворотного сцепления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло кожуха поворотного сцепления (включая конусную коробку передач) и промыть грубый фильтр",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "26",
                "name": "Масло в корпусе окончательного редуктора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в корпусе окончательного редуктора",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "27",
                "name": "Масло и фильтр гидросистемы (ТО-1000)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить масло рабочего бака гидросистемы и заменить фильтрующий элемент",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 85.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидробака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "28",
                "name": "Масло ходовой установки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Контролировать уровни и состояние масел в различных частях ходовой установки",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_XCF50KT.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_XCF50KT.py --dry-run   -> faqat ko'rsatadi
#   python import_XCF50KT.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
