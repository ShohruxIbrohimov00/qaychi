"""
CAT-773Е TXK reglamenti (faqat moto/soat va obkatka asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "773Е"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 10 soatlik ishlar (Первые 10 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-10-Dastlabki",
        "hour": 10,
        "title": "Первое техническое обслуживание после первых 10 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масляный фильтр (растормаживание стояночного тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза (первые 10 м/ч)",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масляный фильтр (силовая передача)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра силовой передачи (первые 10 м/ч)",
                "parts": [
                    {"name": "Фильтр силовой передачи", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Масляный фильтр (рулевое управление)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления (первые 10 м/ч)",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. Dastlabki 250 soatlik ishlar (Начальные 250 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание на первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 2,
        "works": [
            {
                "item_number": "30",
                "name": "Зазоры клапанов двигателя и траверса",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка зазоров клапанов двигателя и траверсы после первых 250 м/ч",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Вращатели клапанов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр вращателей клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Рама и кузовные подушки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы и кузовных подушек",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "33",
                "name": "Моторное масло",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и отбор проб",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра двигателя",
                "parts": [
                    {"name": "Фильтр масляный ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр элементов несущих конструкций шасси на наличие трещин",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Измерение высоты штоков в цилиндрах подвесок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Замер высоты штоков в цилиндрах подвесок",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек и устранение утечек рукавов",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Момент затяжки резьбовых соединений ответственных узлов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Визуальное определение радиальных перемещений реактивных тяг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и замер радиальных перемещений реактивных тяг, балок и гидроцилиндров",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. Dastlabki 500 soatlik ishlar (Начальные 500 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Техническое обслуживание после первых 500 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 4,
        "works": [
            {
                "item_number": "40",
                "name": "Электронные насос-форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Осмотр и регулировка электронных насос-форсунок (после первых 500 м/ч)",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Проба (уровень 2) охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 2 охлаждающей жидкости системы охлаждения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "42",
                "name": "Проба (уровень 1) охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 1 охлаждающей жидкости",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых передач",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Уровень масла бортовых передач / мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить масло",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Масло ступиц передних колёс (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла ступиц передних колес",
                "parts": [
                    {"name": "Трансмиссионное масло ступиц", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Масло ступиц передних колёс (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ступиц передних колес",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Масло ступиц передних колёс (уровень)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр, проверка уровня и доливка масла ступиц передних колес",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Масло в объединенном баке систем механизма подъема и тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла объединенного бака систем подъема и тормозов",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Масло системы рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Масло ГТ и КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидротрансформатора и КПП",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Осушитель воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка осушителя воздуха",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Ремни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка и замена ремней",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Шлицевое соединение карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Подшипник привода вентилятора и шкив натяжения ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника привода вентилятора и шкива натяжения ремня",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "56",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Фильтр грубой очистки топлива (влагоотделитель)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра грубой очистки топлива (влагоотделителя)",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива (сепаратор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "58",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "59",
                "name": "Крышки наливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышек наливной горловины и сетчатого фильтра",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Масляный фильтр (растормаживание стояночного тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "61",
                "name": "Масляный фильтр (силовая передача)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра силовой передачи",
                "parts": [
                    {"name": "Фильтр силовой передачи", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "62",
                "name": "Масляный фильтр (рулевое управление)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "63",
                "name": "Сетчатый фильтр (коробка передач)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра коробки передач",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Цилиндры подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка цилиндров подвески",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "65",
                "name": "Влагопоглотитель воздухоосушителя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена влагопоглотителя воздухоосушителя",
                "parts": [
                    {"name": "Влагопоглотитель осушителя", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "66",
                "name": "Сапун (пневмо/гидроцилиндр)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна пневмо/гидроцилиндра",
                "parts": [
                    {"name": "Сапун гидроцилиндра", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "67",
                "name": "Сапун (бак подъемника и тормозов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна бака подъемника и тормозов",
                "parts": [
                    {"name": "Сапун бака тормозов", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "68",
                "name": "Сапун (ГТ и КПП)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидротрансформатора и КПП",
                "parts": [
                    {"name": "Сапун ГТ и КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "69",
                "name": "Рама и кузов (осмотр)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр рамы и кузова",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Рама, кузовные подушки, кузов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Очистка и осмотр рамы, кузовных подушек и кузова",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Масло в объединенном баке гидравлических систем механизма подъема и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в объединенном баке гидросистем подъема кузова и тормозов",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "72",
                "name": "Конструкция для защиты оператора при опрокидывании (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Подвеска сиденья",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Осмотр и смазка подвески сиденья",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр и проверка работы рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Рычажный механизм рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замер рычажного механизма рулевого управления",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Масло гидравлической системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидравлической системы рулевого управления",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "77",
                "name": "Масло ГТ и КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидротрансформатора и КПП",
                "parts": [
                    {"name": "Трансмиссионное масло ГТ и КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "78",
                "name": "Сапун дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сапуна дифференциала и бортовых передач",
                "parts": [
                    {"name": "Сапун бортовой передачи", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "79",
                "name": "Зазор пальца упора дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка зазора пальца упора дифференциала",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-3000 (3000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "82",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения",
                "parts": []
            },
            {
                "item_number": "83",
                "name": "Зазор клапанов двигателя и траверса",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка зазора клапанов двигателя и траверсы",
                "parts": []
            },
            {
                "item_number": "84",
                "name": "Вращатели клапанов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр вращателей клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "85",
                "name": "Электронные насос-форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Осмотр и регулировка электронных насос-форсунок",
                "parts": []
            },
            {
                "item_number": "86",
                "name": "Масляный фильтр (рулевого управления)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "87",
                "name": "Сердцевина радиатора",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка сердцевины радиатора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "88",
                "name": "Масло в дифференциалах и бортовых передачах (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в дифференциалах и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-6000 (6000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание через каждые 6000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "89",
                "name": "Экстендер (присадка) для охлаждающей жидкости ELC",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Добавка экстендера для охлаждающей жидкости ELC",
                "parts": [
                    {"name": "Экстендер антифриза ELC", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_773E.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_773E.py --dry-run   -> faqat ko'rsatadi
#   python import_773E.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
