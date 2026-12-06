"""
XCMG ZL50GN TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "XCMG"
MODEL = "ZL50GN"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 50 soatlik ishlar (Техническое обслуживание после первых 50 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50-Dastlabki",
        "hour": 50,
        "title": "Техническое обслуживание после первых 50 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масло ДВС (первые 50 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла ДВС (для обслуживания двигателя WEICHAI во время первоначального обслуживания)",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масляный фильтр ДВС (первые 50 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтрующие элементы ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-50 (50 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50",
        "hour": 50,
        "title": "Техническое обслуживание через каждые 50 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "3",
                "name": "Топливный бак (осадки и вода)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Ослабьте пробку сливного отверстия в нижней части топливного бака, слейте осадки и воду",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Болты крепления передних и задних валов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и закрепление соединенных болтов передних и задних валов",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Уровень масла передних и задних мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в переднем и заднем мостах, при необходимости долить",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Смазка (каждые 50 м/ч)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Согласно схеме смазки заправить приводной вал, центральные штифты, кабину, поворотный палец смазкой",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "7",
                "name": "Очистка фильтров дыхательных аппаратов",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить фильтрующие элементы дыхательных аппаратов топливного бака, КПП, форсажного цилиндра",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Фильтр кондиционера (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить фильтровальную сетку кондиционера",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. Dastlabki 100 soatlik ishlar (Техническое обслуживание после первых 100 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-100-Dastlabki",
        "hour": 100,
        "title": "Техническое обслуживание после первых 100 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 3,
        "works": [
            {
                "item_number": "9",
                "name": "Масло ДВС (для двигателя SHANGCHAI)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла ДВС (для обслуживания двигателя SHANGCHAI)",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "10",
                "name": "Масляный фильтр ДВС (после 100 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтрующие элементы ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "11",
                "name": "Масло КПП (после 100 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла КПП",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "12",
                "name": "Фильтр КПП (после 100 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляный фильтр КПП",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-100 (100 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-100",
        "hour": 100,
        "title": "Техническое обслуживание через каждые 100 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "13",
                "name": "Уровень масла передних и задних мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в переднем и заднем мостах, при необходимости долить",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Воздушный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистите фильтрующий элемент воздушного фильтра",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Фильтр топливный бак",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистите фильтр заливной горловины топливного бака",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Болты крепления ободьев и тормозных дисков",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и затяните болты крепления ободьев и тормозных дисков",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Давление в пневматике",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить давление в пневматике (передние 0.38-0.40MPa, задние 0.32-0.34MPa)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. Dastlabki 250 soatlik ishlar (Техническое обслуживание после первых 250 моточасов работы)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание после первых 250 моточасов работы",
        "section_type": SectionType.INITIAL,
        "sort_order": 5,
        "works": [
            {
                "item_number": "18",
                "name": "Масло передних и задних мостов (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло переднего и заднего мостов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "19",
                "name": "Натяжной ремень вентилятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения ремня вентилятора (гибкость 10-12mm)",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Масло ДВС (каждые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Масляный фильтр ДВС (каждые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтрующие элементы ДВС",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Фильтр топливный грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент грубой очистки, промыть сетку бака",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "24",
                "name": "Фильтр топливный тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтрующий элемент тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "25",
                "name": "Болты соединения мостов, двигателя, КПП с рамой",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверьте и затяните соединительные болты мостов, двигателя и КПП с рамой",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Фильтр кондиционера (выбираемый)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить откачивающую фильтровальную сетку кондиционера",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. Dastlabki 500 soatlik ishlar (Техническое обслуживание после первых 500 моточасов работы)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Техническое обслуживание после первых 500 моточасов работы",
        "section_type": SectionType.INITIAL,
        "sort_order": 7,
        "works": [
            {
                "item_number": "27",
                "name": "Фильтр гидросистемы (после 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить откачивающий фильтр гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "28",
                "name": "Фильтр кондиционера (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Заменить откачивающую фильтровальную бумагу кондиционера",
                "parts": [
                    {"name": "Фильтр кондиционера", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "29",
                "name": "Фильтр гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтрующий элемент дыхательного аппарата гидробака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Тормозная система (регулировка зазора)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить зазор между тормозным диском и накладками стояночного тормоза, заменить при необходимости",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Масло передних и задних мостов (каждые 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло переднего и заднего мостов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "32",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние износа и ситуацию крепления стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Тормозной механизм",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить регулирование зазора тормоза",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Болты соединения мостов, двигателя, КПП с рамой (ТО-500)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и затяните соединительные болты мостов, двигателя и КПП с рамой",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-600 (600 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-600",
        "hour": 600,
        "title": "Техническое обслуживание через каждые 600 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "35",
                "name": "Масло КПП (планетарная КПП)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла планетарной КПП",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "36",
                "name": "Фильтр КПП (очистка поддона)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить фильтрующий элемент КПП, очистить поддон картера",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "37",
                "name": "Масло КПП (коробка с неподвижным валом)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла КПП коробки с неподвижным валом",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "38",
                "name": "Фильтр КПП (очистка поддона на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить фильтрующий элемент КПП, очистить поддон картера",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Сетчатый фильтр топливный бак",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить сетчатый фильтр топливного бака",
                "parts": [
                    {"name": "Сетчатый фильтр топливного бака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "40",
                "name": "Фильтрующий элемент топливный бак",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить откачивающий фильтрующий элемент топливного бака",
                "parts": [
                    {"name": "Откачивающий фильтр топливного бака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "41",
                "name": "Масло передних и задних мостов (каждые 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло переднего и заднего мостов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Топливный бак (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистить топливный бак",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Тормозное масло (ассистор тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить масло ассистора тормоза",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "44",
                "name": "Зазор шарниров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить зазор между шарнирными точками и втулкой и ситуацию износа",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Фильтр гидравлика",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить откачивающий фильтр гидромасла",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # XI. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 11,
        "works": [
            {
                "item_number": "46",
                "name": "Масло гидросистемы и очистка гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла гидросистемы, очистка гидробака, замена откачивающего фильтра",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Откачивающий фильтр гидробака", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить охлаждающую жидкость агрегата радиаторов",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Tosol/Antifreeze", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "48",
                "name": "Эксплуатационные характеристики ДВС, КПП, мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить эксплуатационные характеристики двигателя, КПП, переднего и заднего мостов",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Поворотное устройство",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка поворотного устройства разборкой и корректировка угла поворота",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Гидросистема и рабочий цилиндр",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка многоходового клапана, герметичности рабочего цилиндра и измерение давления в системе",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Сварочные швы всех мест рамы",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить рабочее устройство, сварочные швы на всех местах рамы и крепление болтов/гаек",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Сварочные швы и места усилия обода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить сварочный шов и места усилия обода, скорректировать деформацию",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_ZL50GN.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_ZL50GN.py --dry-run   -> faqat ko'rsatadi
#   python import_ZL50GN.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
