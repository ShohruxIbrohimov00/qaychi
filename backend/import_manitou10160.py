"""
MANITOU MHT-X 10160 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "MANITOU"
MODEL = "MHT-X 10160"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "47",
                "name": "Уровень масла в дифференциале передней и задней осей",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в дифференциале передней и задней осей",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Уровень масла в редукторах передних и задних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в редукторах передних и задних колес",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Уровень масла в редукторе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в редукторе",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить состояние аккумуляторной батареи",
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
        "title": "Периодическое техническое обслуживание - каждые 500 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "51",
                "name": "Загрязнение гидравлического масла",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить степень загрязнения гидравлического масла",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Масляный фильтр гидростатического насоса (трансмиссии)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляный фильтр гидростатического насоса (трансмиссии)",
                "parts": [
                    {"name": "Фильтр гидростатического насоса", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "53",
                "name": "Картридж фильтра гидравлического масла (слив)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить картридж фильтра гидравлического масла (слив)",
                "parts": [
                    {"name": "Гидравлический фильтр слива", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Сапун гидравлического масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить сапун гидравлического масла",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Износ вилок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить износ вилок навесного оборудования",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Вентиляционные фильтры кабины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить вентиляционные фильтры кабины",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Моторное масло и фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить моторное масло и масляный фильтр ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "MANITOU", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Периодическое техническое обслуживание - каждые 1000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "58",
                "name": "Масла дифференциала передней и задней осей",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в дифференциалах передней и задней осей",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "MANITOU TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "59",
                "name": "Масла редуктора переднего и заднего колеса",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло редукторов переднего и заднего колеса",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора колеса", "part_number": None, "brand": "MANITOU TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "60",
                "name": "Масла редуктора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить масло редуктора",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "MANITOU TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "61",
                "name": "Патрон сухого воздушного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить патрон сухого воздушного фильтра",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "62",
                "name": "Топливный бак",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистить топливный бак",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Фильтр предварительной очистки топлива",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр предварительной очистки топлива",
                "parts": [
                    {"name": "Фильтр предварительной очистки топлива", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "64",
                "name": "Фильтр топливного насоса",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проверить и очистить фильтр топливного насоса",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтр тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "66",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить охлаждающую жидкость (антифриз)",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "MANITOU", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "67",
                "name": "Вентиляционные фильтры кабины (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить вентиляционные фильтры кабины",
                "parts": [
                    {"name": "Фильтр вентиляции кабины", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "68",
                "name": "Фильтр топливного насоса DEF",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр топливного насоса DEF (мочевины)",
                "parts": [
                    {"name": "Фильтр насоса DEF", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "69",
                "name": "Сапун бака DEF",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить сапун бака DEF",
                "parts": [
                    {"name": "Сапун бака DEF", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "70",
                "name": "Ремень безопасности",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверить ремень безопасности",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Бесшумный блок трехфазного двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить бесшумный блок двигателя",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Воздухозаборная система трехфазного двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить и отрегулировать воздухозаборную систему двигателя",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Шланги и трубы трехфазного двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние шлангов и труб двигателя",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Давление в тормозном контуре",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить давление в тормозном контуре",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Износ башмаков телескопической стрелы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить износ башмаков телескопической стрелы",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Состояние жгутов и кабелей",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние жгутов и кабелей электрооборудования",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Освещение и сигнализацию",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить освещение и сигнализацию",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Сигнализаторы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить сигнализаторы",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Состояние зеркал заднего вида",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверить состояние зеркал заднего вида",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Целостность конструкции кабины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить целостность конструкции кабины",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Целостность конструкции шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить целостность конструкции шасси",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Быстроразъемное соединение навесного оборудования",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить быстроразъемное соединение навесного оборудования",
                "parts": []
            },
            {
                "item_number": "83",
                "name": "Состояние навесного оборудования",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние навесного оборудования",
                "parts": []
            },
            {
                "item_number": "84",
                "name": "Рабочий и стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить рабочий и стояночный тормоз",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Периодическое техническое обслуживание - каждые 2000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "85",
                "name": "Давление в шинах и затяжку гаек колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить давление в шинах и затяжку гаек колес",
                "parts": []
            },
            {
                "item_number": "86",
                "name": "Гидравлическое масло (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Заменить гидравлическое масло",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "MANITOU HYDO", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "87",
                "name": "Картриджи впускных фильтров гидравлической системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить картриджи впускных фильтров гидравлической системы",
                "parts": []
            },
            {
                "item_number": "88",
                "name": "Радиатор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить радиатор",
                "parts": []
            },
            {
                "item_number": "89",
                "name": "Давление трансмиссии",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить давление в трансмиссии",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "Рулевое управление",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить рулевое управление",
                "parts": []
            },
            {
                "item_number": "91",
                "name": "Состояние стрелы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить общее состояние стрелы",
                "parts": []
            },
            {
                "item_number": "92",
                "name": "Подшипники и шарнирные кольца",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить подшипники и шарнирные кольца",
                "parts": []
            },
            {
                "item_number": "93",
                "name": "Состояние шлангов и труб",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние шлангов и труб",
                "parts": []
            },
            {
                "item_number": "94",
                "name": "Состояние цилиндров (течь, стержни)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние цилиндров на отсутствие утечек и повреждений стержней",
                "parts": []
            },
            {
                "item_number": "95",
                "name": "Давление гидравлических контуров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить давление в гидравлических контурах",
                "parts": []
            },
            {
                "item_number": "96",
                "name": "Подшипники и шарнирные кольца (повторно)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Дополнительная проверка подшипников и шарнирных колец",
                "parts": []
            },
            {
                "item_number": "97",
                "name": "Кондиционер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Очистить и проверить кондиционер",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-3000 (3000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Периодическое техническое обслуживание - каждые 3000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "98",
                "name": "Предохранительный картридж воздушного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить предохранительный картридж воздушного фильтра",
                "parts": [
                    {"name": "Предохранительный элемент воздуха", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "99",
                "name": "Ремень трехфазного двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить ремень трехфазного двигателя",
                "parts": [
                    {"name": "Ремень двигателя", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-4500 (4500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4500",
        "hour": 4500,
        "title": "Периодическое техническое обслуживание - каждые 4500 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "100",
                "name": "Сапун картера трехфазного двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить сапун картера трехфазного двигателя",
                "parts": []
            },
            {
                "item_number": "101",
                "name": "Фильтр картера сапуна двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр картера сапуна двигателя",
                "parts": [
                    {"name": "Сапун картера двигателя", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "102",
                "name": "Блок управления (ЭБУ), датчики и приводы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить блок управления (ЭБУ), датчики и приводы, связанные с трехфазным двигателем",
                "parts": []
            },
            {
                "item_number": "103",
                "name": "Турбокомпрессор с трехфазным двигателем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить турбокомпрессор трехфазного двигателя",
                "parts": []
            },
            {
                "item_number": "104",
                "name": "Клапан системы рециркуляции отработавших газов (EGR)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Проверить и очистить клапан EGR трехфазного двигателя",
                "parts": []
            },
            {
                "item_number": "105",
                "name": "Селективный каталитический восстановитель (SCR) / DOC",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить систему SCR / DOC трехфазного двигателя",
                "parts": []
            },
            {
                "item_number": "106",
                "name": "Инжектор трехфазного двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить и очистить инжектор трехфазного двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-6000 (6000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Периодическое техническое обслуживание - каждые 6000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "107",
                "name": "Дизельный сажевый фильтр (DPF) трехфазного двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить дизельный сажевый фильтр (DPF) трехфазного двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-9000 (9000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-9000",
        "hour": 9000,
        "title": "Периодическое техническое обслуживание - каждые 9000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "108",
                "name": "Дизельный сажевый фильтр (DPF) - Замена",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить дизельный сажевый фильтр (DPF) трехфазного двигателя",
                "parts": [
                    {"name": "Сажевый фильтр (DPF)", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "109",
                "name": "Селективный каталитический редуктор (SCR) - Замена",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить селективный каталитический редуктор (SCR) трехфазного двигателя",
                "parts": [
                    {"name": "Каталитический редуктор (SCR)", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_manitou10160.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_manitou10160.py --dry-run   -> faqat ko'rsatadi
#   python import_manitou10160.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
