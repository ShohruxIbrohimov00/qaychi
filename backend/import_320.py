"""
XCMG TY 320 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "XCMG"
MODEL = "TY 320"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Техническое обслуживание через первые 250 моточасов)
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
                "name": "Замена масло ДВС (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Слить масло при температуре около 60°С для полного удаления загрязнений после первых 250 м/ч",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масляный фильтр ДВС (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляный фильтрующий элемент ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Топливных фильтров (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент тонкой и грубой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой/грубой очистки", "part_number": None, "brand": "XCMG", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масло КПП (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в коробке заднего вала (включая трансформатор и коробку передач)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Фильтр ГТ (после 250 м/ч)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтр гидравлического трансформатора",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Фильтр поворота (после 250 м/ч)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтр грубой очистки устройства поворота переключения скоростей",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Масло и фильтр гидросистемы (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить масла рабочего бака гидросистемы и заменить фильтрующий элемент",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидробака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "8",
                "name": "Масло конечной передачи (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить масла на корпусе конечной передачи",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "9",
                "name": "Форсунка и зазор клапанов (после 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверить и отрегулировать регулировочный болт форсунки, закрепить установочные винты, проверить зазор воздушного клапана двигателя",
                "parts": []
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
                "item_number": "10",
                "name": "Масло конечной передачи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла на корпусе конечной передачи, при необходимости заправить",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Масло гидросистемы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в рабочем баке гидросистемы",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Масла шкив вентилятора",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Заправить масла в шкив вентилятора (одно место)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Смазка бульдозера",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Заправить консистентной смазкой натяжное колесо, кронштейны, фундамент бака, шарнирный шарнир наклоняемого топливного бака, горловины рыхлителя (18 мест)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "14",
                "name": "Масло плечо кронштейна наклона",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Заправить маслом в плечо кронштейна наклона (1 или 2 места)",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Замена масла ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в поддоне двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "16",
                "name": "Проверка напряжение аккумуляторных батарей",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Подключить массу, проверить напряжение АКБ (25±1)В, проверить исправность приборов контроля",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Вентилятор коленчатого вала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить или заменить вентилятор коленчатого вала",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Натяжение ленты генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Проверить и отрегулировать натяжение ленты генератора",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтрующий элемент фильтра тонкой очистки в коробке заднего вала",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Болты грунтозацепа",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить и затянуть ослабленные болты грунтозацепа",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляный фильтрующий элемент ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Топливных фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент тонкой и грубой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой/грубой очистки", "part_number": None, "brand": "XCMG", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Воздушный фильтр",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить, очистить и при необходимости заменить воздушный фильтр",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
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
                "item_number": "24",
                "name": "Вентиляционное отверстие КПП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить вентиляционное отверстие коробки заднего вала",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Вентиляционное отверстие конечной передачи",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить вентиляционное отверстие на корпусе конечной передачи",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Масло опорное колесо",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить смазочное масло в опорном колесе, поясном ремне и направляющем колесе",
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
                "item_number": "27",
                "name": "Смазка бульдозера (ТО-1000)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Заправить гнездо полувкладышей, карданный вал (8 мест), тяга направляющего колеса, вал рычага управления",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Охлаждающие ребра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Проверить и очистить охлаждающие ребра радиатора",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Масло КПП (замена на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в коробке заднего вала (включая трансформатор и КПП)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "30",
                "name": "Фильтр ГТ",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтр гидравлического трансформатора",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Фильтр поворота",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтр грубой очистки устройства поворота переключения скоростей",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Масло и фильтр гидросистемы (ТО-1000)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить масло рабочего бака гидросистемы и заменить фильтрующий элемент",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидробака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "33",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить генератор и запустить устройство",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Амортизатор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить амортизатор двигателя",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Форсунка и зазор клапанов (ТО-1000)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверить/отрегулировать болт форсунки, закрепить винты, отрегулировать зазор воздушного клапана",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Охлаждающая жидкость (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить охлаждающую воду/антифриз (два раза в год или через каждые 1000 часов)",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Tosol/Antifreeze", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов работы бульдозера",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "37",
                "name": "Смазка бульдозера (ТО-2000)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Заправить консистентной смазкой: ось балансирной балки, вал дроссельной педали, вал рычага КПП, вал тормозной педали (6 мест)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 моточасов работы бульдозера",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "38",
                "name": "Трубопровод газа",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Закрепить входной трубопровод воздуха и трубопровод выхлопного газа",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Форсунки (ТО-4000)",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Очистить, проверить и отрегулировать форсунки",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Нагнетатель турбины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить и отрегулировать зазор между роторами нагнетателя турбины",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Насос РТ",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить и отрегулировать насос РТ",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Фильтра РТ",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить магнит и фильтрующую сетку насоса-фильтра РТ",
                "parts": [
                    {"name": "Фильтрующая сетка насоса-фильтра РТ", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Зазор коленчатого вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить и отрегулировать зазор на хвостовом торце коленчатого вала",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Водяной насос",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить водяной насос",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_320.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_320.py --dry-run   -> faqat ko'rsatadi
#   python import_320.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
