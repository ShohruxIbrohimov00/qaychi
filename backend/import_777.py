"""
CAT 777 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "777"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Каждые 250 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "31",
                "name": "Моторное масло и фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и масляного фильтра двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "32",
                "name": "GPS, АСУ ГТК и системы видеонаблюдения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить и обслуживать GPS, АСУ ГТК и системы видеонаблюдения",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Система автоматического пожаротушения (при наличии)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить и обслуживать систему автоматического пожаротушения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. Dastlabki 500 soatlik ishlar (Начальные 500 м/ч & После первых 500 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Начальное техническое обслуживание через первые 500 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 2,
        "works": [
            {
                "item_number": "34",
                "name": "Опорные подушки кузова и рамы (Начальные 500 м/ч)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Осмотр и очистка опорных подушек кузова и рамы",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Проба охлаждающей жидкости системы охлаждения (уровень 2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 2 охлаждающей жидкости (для новых, повторно заполненных и преобразованных гидросистем)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (Каждые 500 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "36",
                "name": "Проба (уровень 1) охлаждающей жидкости системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы (уровень 1) охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Дифференциал и бортовые редукторы (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых редукторов",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Пробы моторного масла в двигателе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб моторного масла в двигателе",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Проба масла переднего колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ступиц переднего колеса",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Проба масла из бака подъемника и тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла из объединенного бака подъемника и тормозов",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Масла системы рулевого управления (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Масла гидротрансформатора и коробки передач (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидротрансформатора и коробки передач",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Аккумулятор (предварительная зарядка)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Предварительная зарядка/проверка аккумулятора",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Фильтр воздушный кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка и замена воздушного фильтра кабины",
                "parts": [
                    {"name": "Фильтр кабины воздушный", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Масла дифференциала и бортового редуктора (осмотр)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр уровня и состояния масла дифференциала и бортового редуктора",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Подшипник привода вентилятора и натяжной шкив ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника привода вентилятора и натяжного шкива ремня",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Масло переднего колеса (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла ступиц переднего колеса",
                "parts": [
                    {"name": "Трансмиссионное масло ступиц", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "50",
                "name": "Масло переднего колеса (осмотр)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр масла переднего колеса",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Уровень масла переднего колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла переднего колеса",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Фильтр грубой очистки (водоотделителя) топливной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра грубой очистки (водоотделителя) топливной системы",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива (сепаратор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "53",
                "name": "Фильтр тонкой очистки топливной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра тонкой очистки топливной системы",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Крышка и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка и осмотр крышки и сетчатого фильтра топливного бака",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Магнитная пробка (дифференциал)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка магнитной пробки дифференциала",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Магнитный сетчатый фильтр коробки передач",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка магнитного сетчатого фильтра коробки передач",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Гидроцилиндр подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка гидроцилиндра подвески",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (Каждые 1000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "58",
                "name": "Аккумуляторная батарея или кабель аккумуляторной батареи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замена аккумуляторной батареи или кабеля при необходимости",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Сапун дифференциала и бортового редуктора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сапунов дифференциала и бортового редуктора",
                "parts": [
                    {"name": "Сапун бортовой передачи", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "60",
                "name": "Сапун бак подъемника и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна бака подъемника и тормозов",
                "parts": [
                    {"name": "Сапун бака подъема и тормозов", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "61",
                "name": "Сапун гидротрансформатора и коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидротрансформатора и коробки передач",
                "parts": [
                    {"name": "Сапун ГТ и КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "62",
                "name": "Опорные подушки кузова и рамы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистка и осмотр опорных подушек кузова и рамы",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Масляный фильтр контура зарядки тормозной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра контура зарядки тормозной системы",
                "parts": [
                    {"name": "Фильтр зарядки тормозной системы", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "64",
                "name": "Фильтр масляный системы охлаждения тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра системы охлаждения тормозов",
                "parts": [
                    {"name": "Фильтр охлаждения тормозов", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "65",
                "name": "Фильтр масляный силовой передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра силовой передачи",
                "parts": [
                    {"name": "Фильтр силовой передачи", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "66",
                "name": "Фильтр масляный рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "67",
                "name": "Конструкция защиты при опрокидывании (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Подвеска сиденья",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Осмотр и смазка подвески сиденья",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Рулевой привод",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр рулевого привода",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Масло гидротрансформатора и коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидротрансформатора и коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло ГТ и КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (Каждые 2000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "72",
                "name": "Зазор пальца упора дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка зазора пальца упора дифференциала",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Масло в маслобаке подъемника и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в объединенном маслобаке подъемника и тормозов",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "74",
                "name": "Осевой зазор картера заднего моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Регулировка осевого зазора картера заднего моста",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Масла системы рулевого управления (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла системы рулевого управления",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (Каждые 3000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "86",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Масляный фильтр (слив из корпуса насоса рулевого управления)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра слива из корпуса насоса рулевого управления",
                "parts": [
                    {"name": "Фильтр слива насоса рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "88",
                "name": "Сердцевина радиатора и охладитель надувочного воздуха",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка сердцевины радиатора и охладителя надувочного воздуха",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-4000 (Каждые 4000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "90",
                "name": "Масло в дифференциала и бортового редуктора (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в дифференциалах и бортовых редукторах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-6000 (Каждые 6000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание каждые 6000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "91",
                "name": "Аккумулятор (разряд)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка/разряд аккумулятора",
                "parts": []
            },
            {
                "item_number": "92",
                "name": "Термостат системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена термостата системы охлаждения",
                "parts": [
                    {"name": "Термостат ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-10000 (Каждые 10 000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-10000",
        "hour": 10000,
        "title": "Техническое обслуживание каждые 10 000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "93",
                "name": "Шаровой палец рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена шарового пальца рулевого управления",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-12000 (Каждые 12 000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-12000",
        "hour": 12000,
        "title": "Техническое обслуживание каждые 12 000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "94",
                "name": "Охлаждающая жидкость системы охлаждения (ELC)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости с увеличенным сроком службы (ELC)",
                "parts": [
                    {"name": "Антифриз CAT ELC", "part_number": None, "brand": "CAT ELC", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_777.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_777.py --dry-run   -> faqat ko'rsatadi
#   python import_777.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
