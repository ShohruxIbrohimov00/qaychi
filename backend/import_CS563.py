"""
Виброкатки (cs-573c, cs-583c, cs-563) TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida)
va Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "CS563"  # Yoki umumiy model nomi
CYCLE_HOURS = 3000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Первые 250 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-Dastlabki-250",
        "hour": 250,
        "title": "Первое техническое обслуживание после первых 250 мото/часов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "11",
                "name": "Фильтр гидросистемы (Первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра гидросистемы после первых 250 м/ч",
                "parts": [
                    {"name": "Фильтр гидросистемы", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Дифференциал (Первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале после первых 250 м/ч",
                "parts": [
                    {"name": "Трансмиссионное масло дифференциала", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Редуктор заднего моста (Первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе заднего моста после первых 250 м/ч",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора", "part_number": None, "brand": "CAT TO-4", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "14",
                "name": "Редуктор вальца (Первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе вальца после первых 250 м/ч",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора вальца", "part_number": None, "brand": "CAT TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 Takroriy (Каждые 250 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "15",
                "name": "Картер, опора вальца",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и отбор проб масла картера, опоры вальца",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Масло, фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и фильтра двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 18.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр масляный ДВС", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "17",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и корректировка давления в шинах",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и регулировка элементов несущих конструкций шасси",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Приводные ремни вентилятора и генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр и регулировка приводных ремней вентилятора и генератора",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, выявление утечек и их устранение",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Момент затяжки резьбовых соединений ответственных узлов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Топливная система",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Очистка и замена фильтров топливной системы",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Дифференциал",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла дифференциала",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Маслобак подшипника вибрационной системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в маслобаке подшипника вибросистемы",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Редуктор заднего моста",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в редукторе заднего моста",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Редуктор передних передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в редукторе передних передач",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "27",
                "name": "Система охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Добавить присадку в систему охлаждения",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "28",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в гидросистеме (пункт 28)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Сапун картера ДВС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Крышка топливного бака и сетка наливной горловины",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка и замена крышки топливного бака и сетки",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Масло гидросистемы (Повторная замена / дубль)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла гидросистемы (пункт 31)",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Сапун гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидравлического бака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "33",
                "name": "Масло картера опоры вальца",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в картере опоры вальца",
                "parts": [
                    {"name": "Трансмиссионное масло опоры вальца", "part_number": None, "brand": "CAT TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Маслобак подшипника вибрационной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в маслобаке подшипника вибрационной системы",
                "parts": [
                    {"name": "Масло для вибросистемы", "part_number": None, "brand": "CAT", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Конструкция для защиты оператора при опрокидывании (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Штанга синхронизации насосов движения",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка штанги синхронизации насосов движения",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Свободный ход поворотного шкворня",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и регулировка свободного хода поворотного шкворня",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Шарнирный палец",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Регулировка шарнирного пальца",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Дифференциал",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в дифференциале",
                "parts": [
                    {"name": "Трансмиссионное масло дифференциала", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "40",
                "name": "Редуктор заднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в редукторе заднего моста",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора", "part_number": None, "brand": "CAT TO-4", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "41",
                "name": "Редуктор вальца",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в редукторе вальца",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора вальца", "part_number": None, "brand": "CAT TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "42",
                "name": "Зазор клапанов ДВС, насос-форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Регулировка зазоров клапанов ДВС и насос-форсунок",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Регулятор ДВС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и замена сетки регулятора ДВС",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (3000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "44",
                "name": "Охлаждающая жидкость системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости в системе охлаждения",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "CAT ELC", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_CS563.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_CS563.py --dry-run   -> faqat ko'rsatadi
#   python import_CS563.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
