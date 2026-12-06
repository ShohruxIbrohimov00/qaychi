"""
CAT 992C, 992D, 992K TXK reglamentlarini (faqat 250 m/ч va undan yuqori)
va Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

MANUFACTURER = "CAT"
CYCLE_HOURS = 4000

# ═════════════════════════════════════════════════════════════════
# UMUMIY REGLAMENT MA'LUMOTlari (Rasmdagi jadval asosida)
# ═════════════════════════════════════════════════════════════════
SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "14",
                "name": "Ремни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка, замена приводных ремней",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Присадка к охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Добавка присадки к охлаждающей жидкости",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "16",
                "name": "Осушитель кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр осушителя кондиционера",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Подшипники вентилятора и шкив натяжения ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка 2 фитингов подшипников вентилятора и шкива натяжения ремня",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "18",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка тормозной системы",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Уровень масла в дифференциалах и бортовых передачах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциалах и бортовых передачах",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Шлицевые соединения карданных валов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевых соединений карданных валов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Моторное масло и масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и масляного фильтра ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Масло ДВС, охлаждающая жидкость (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ДВС и охлаждающей жидкости",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Цапфа задних полуосей",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка 2 фитингов цапф задних полуосей",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "24",
                "name": "Давление в шинах, высота протектора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шин",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек, устранение утечек рукавов",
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
        "title": "Техническое обслуживание через каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "26",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и отбор проб масла дифференциала и бортовых передач",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, осмотр рамы",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Фильтр масляный гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "29",
                "name": "Фильтр грубой очистки топливной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка, осмотр, замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Крышка заливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки заливной горловины и сетчатого фильтра топливного бака",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Шлицы центрального привода вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицев центрального привода вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "33",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Масла с отсеков рулевого управления, тормозов, КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла с отсеков рулевого управления, тормозов, КПП",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Сетчатый фильтр клапана гидравлического вентилятора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сетчатого фильтра клапана гидравлического вентилятора",
                "parts": [
                    {"name": "Сетчатый фильтр гидравлического вентилятора", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Шлицевые соединения карданных валов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевых соединений карданных валов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание через каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "37",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Конструкция защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр конструкции защиты при опрокидывании машины (ROPS)",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр, проверка работы рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Подшипники шарнирного сочленения",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка подшипников шарнирного сочленения",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "41",
                "name": "Упоры ковша",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр упоров ковша",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Опорный подшипник карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка опорного подшипника карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "43",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач (КПП)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "44",
                "name": "Гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка гидроаккумулятора",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Зазор упорного штифта дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, замер зазора упорного штифта дифференциала",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Осушитель кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена осушителя кондиционера",
                "parts": [
                    {"name": "Осушитель кондиционера", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Масло дифференциала и бортовых передачах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в дифференциалах и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "48",
                "name": "Предохранительный клапан маслобака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана маслобака",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Масло в гидравлической системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидравлической системе",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 220.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "50",
                "name": "Шлицы центрального привода вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицев центрального привода вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Масло в системе рулевого управления и тормозной системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в системе рулевого управления и тормозной системе",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-3000 (3000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "52",
                "name": "Охлаждающая жидкость системы охлаждения, термостат",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена охлаждающей жидкости и термостата",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "CAT ELC", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Термостат ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "53",
                "name": "Экстендер для охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Добавка экстендера для охлаждающей жидкости",
                "parts": [
                    {"name": "Экстендер антифриза ELC", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Предохранительный клапан системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана системы охлаждения",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Виброгаситель коленвала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр виброгасителя коленвала",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Масло пальцев шарнира гидроцилиндра наклона",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Замена масла / смазка пальцев шарнира гидроцилиндра наклона",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Опоры ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр опор ДВС",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-4000 (4000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "59",
                "name": "Зазоры клапанов ДВС, вращателей",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Осмотр, проверка замер, регулировка зазоров клапанов и вращателей ДВС",
                "parts": []
            }
        ]
    }
]

MODELS_LIST = ["992C", "992D", "992K"]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_992D-C-K.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_992D-C-K.py --dry-run   -> faqat ko'rsatadi
#   python import_992D-C-K.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)
