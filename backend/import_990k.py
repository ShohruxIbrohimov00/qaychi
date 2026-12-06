"""
CAT 990K TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "990K"
CYCLE_HOURS = 4000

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
                "item_number": "20",
                "name": "Крутящий момент цангового штифта",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка крутящего момента цангового штифта (Начальные 250 м/ч)",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Охлаждающая жидкость системы охлаждения (уровень 2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб охлаждающей жидкости уровня 2 (Начальные 250 м/ч)",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Моторное масло (высокоскоростное) и фильтр масляный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла (высокоскоростного) и масляного фильтра (Начальные 250 м/ч)",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (Каждые 250 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "24",
                "name": "Аккумуляторная батарея (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка аккумуляторной батареи",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Аккумулятор или аккумуляторный кабель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр, замена аккумулятора или кабеля при необходимости",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Ремни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, замена приводных ремней при необходимости",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Тормозной аккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка тормозного аккумулятора",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Тест тормозной системы",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Уровень масла в дифференциале и бортовой передаче",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциале и бортовой передаче",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Моторное масло и фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и масляного фильтра",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Масло ДВС (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб масла ДВС",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Шлицевая линия приводного вала (по центру)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевой линии приводного вала по центру",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. Dastlabki 500 soatlik ishlar (Начальные 500 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Начальные 500 м/ч",
        "section_type": SectionType.INITIAL,
        "sort_order": 3,
        "works": [
            {
                "item_number": "33",
                "name": "Инжектор электронного блока",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка, регулировка инжектора электронного блока (Начальные 500 м/ч)",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Зазор рабочего поршня тормоза двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Осмотр, регулировка зазора рабочего поршня тормоза двигателя (Начальные 500 м/ч)",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Зазор клапана двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверка зазора клапана двигателя (Начальные 500 м/ч)",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Ротаторы клапанов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр ротаторов клапанов двигателя (Начальные 500 м/ч)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-500 (Каждые 500 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "37",
                "name": "Проба (уровень 1) охлаждающей жидкости системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 1 охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Дифференциал и бортовые редукторы (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых редукторов",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Рама и кузов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр рамы и кузова",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Фильтр топливный грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра грубой очистки",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "41",
                "name": "Фильтр топливный тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "42",
                "name": "Крышка топливного бака и сетчатый фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки топливного бака и сетчатого фильтра",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Шланги и хомуты",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замена шлангов и хомутов при необходимости",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Фильтр масляный гидросистемы (слив корпуса гидравлического вентилятора)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра слива корпуса гидравлического вентилятора",
                "parts": [
                    {"name": "Фильтр слива гидравлического вентилятора", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Фильтр масляный гидросистемы (пилот навесного оборудования)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра пилота навесного оборудования",
                "parts": [
                    {"name": "Фильтр пилота навесного оборудования", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Фильтр масляный гидросистемы (слив корпуса насоса навесного оборудования)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра слива корпуса насоса навесного оборудования",
                "parts": [
                    {"name": "Фильтр слива насоса навесного оборудования", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Фильтр масляный гидросистемы (навесное оборудование, гидравлический вентилятор)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра навесного оборудования и гидравлического вентилятора",
                "parts": [
                    {"name": "Фильтр гидравлической системы (навесное и вентилятор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "48",
                "name": "Фильтр масляный гидросистемы (рулевое управление и слив картера тормозного насоса)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления и слива картера тормозного насоса",
                "parts": [
                    {"name": "Фильтр слива тормозного насоса и РУ", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "49",
                "name": "Фильтр масляный гидросистемы (рулевой пилот)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого пилота",
                "parts": [
                    {"name": "Фильтр рулевого пилота", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "50",
                "name": "Фильтр масляный гидросистемы (рулевое управление, тормоз)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления и тормозов",
                "parts": [
                    {"name": "Фильтр рулевого управления и тормоза", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "51",
                "name": "Масло гидравлической системы (навесное оборудование, гидравлический вентилятор)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидросистемы (навесное оборудование, гидравлический вентилятор)",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Масло гидравлической системы (рулевое управление, тормоз)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидросистемы (рулевое управление, тормоз)",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Фильтр масляный трансмиссионный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного трансмиссионного фильтра",
                "parts": [
                    {"name": "Фильтр масляный КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Масло трансмиссионное (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб трансмиссионного масла",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-1000 (Каждые 1000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "55",
                "name": "Шарнирно-сочлененные подшипники",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шарнирно-сочлененных подшипников",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "56",
                "name": "Прижим батарея",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Затяжка прижима аккумуляторной батареи",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Подшипник опоры приводного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника опоры приводного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "58",
                "name": "Карданные шарниры приводного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка карданных шарниров приводного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "59",
                "name": "Конструкция защиты от опрокидывания (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр конструкции защиты от опрокидывания (ROPS)",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Масло трансмиссионное",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена трансмиссионного масла",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-1500 (Каждые 1500 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1500",
        "hour": 1500,
        "title": "Каждые 1500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "61",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-2000 (Каждые 2000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "62",
                "name": "Охлаждающая жидкость системы охлаждения (уровень-2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб уровня-2 охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Гаситель вибрации коленчатого вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр гасителя вибрации коленчатого вала",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Масло дифференциала и бортовой передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла дифференциала и бортовой передачи",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "65",
                "name": "Масло для насоса электропривода (лестница с электроприводом)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масла насоса электропривода лестницы",
                "parts": [
                    {"name": "Гидравлическое масло электропривода лестницы", "part_number": None, "brand": "CAT", "quantity": 3.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "66",
                "name": "Масло гидравлической системы (навесное оборудование, гидравлический вентилятор)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла гидравлической системы навесного оборудования и вентилятора",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "67",
                "name": "Масло гидравлической системы (рулевое управление, тормоз)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидравлической системы рулевого управления и тормоза",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "68",
                "name": "Предохранительный клапан гидравлического включателя бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана гидравлического включателя бака",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Платформа (лестница с электропроводом)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка платформы лестницы с электропроводом",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Ресивер-осушитель (хладагент)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена ресивера-осушителя кондиционера",
                "parts": [
                    {"name": "Ресивер-осушитель кондиционера", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "71",
                "name": "Индикатор износа рабочего тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка индикатора износа рабочего тормоза",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-3000 (Каждые 3000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "72",
                "name": "Инжектор электронного блока (3000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка, регулировка инжектора электронного блока",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Зазор рабочего поршня тормоза двигателя (3000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Осмотр, регулировка зазора рабочего поршня тормоза двигателя",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Опоры двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр опор двигателя",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Зазор клапана двигателя (3000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка зазора клапана двигателя",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Ротаторы клапанов двигателя (3000 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр ротаторов клапанов двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-6000 (Каждые 6000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Каждые 6000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "78",
                "name": "Генератор переменного тока",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр генератора переменного тока",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Удлинитель охлаждающей жидкости системы охлаждения (ELC)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Добавка удлинителя (экстендера) охлаждающей жидкости ELC",
                "parts": [
                    {"name": "Экстендер антифриза ELC", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "80",
                "name": "Водяной насос двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр водяного насоса двигателя",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Пусковой двигатель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр пускового двигателя (стартера)",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Турбокомпрессор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр турбокомпрессора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-8000 (Каждые 8000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Каждые 8000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "83",
                "name": "Компоненты двигателя (8000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 6.0,
                "description": "Восстановить - установить компоненты двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # XI. TXK-12000 (Каждые 12 000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-12000",
        "hour": 12000,
        "title": "Каждые 12 000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 11,
        "works": [
            {
                "item_number": "84",
                "name": "Охлаждающая жидкость системы охлаждения (ELC)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости с увеличенным сроком службы (ELC)",
                "parts": [
                    {"name": "Антифриз CAT ELC", "part_number": None, "brand": "CAT ELC", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "85",
                "name": "Топливопроводы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена топливопроводов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # XII. TXK-16000 (Каждые 16 000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-16000",
        "hour": 16000,
        "title": "Каждые 16 000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 12,
        "works": [
            {
                "item_number": "86",
                "name": "Компоненты двигателя (16000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 10.0,
                "description": "Восстановить, установить, ремонт, установить новые компоненты двигателя",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_990k.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_990k.py --dry-run   -> faqat ko'rsatadi
#   python import_990k.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
