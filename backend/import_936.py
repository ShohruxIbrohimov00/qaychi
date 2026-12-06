"""
CAT 936, 936E TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "936"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Начальные 250 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Начальное техническое обслуживание через первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "18",
                "name": "Клапана ДВС, вращатели клапанов, насос форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Регулировка, замер и осмотр клапанов ДВС, вращателей клапанов и насос-форсунок",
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
        "title": "Техническое обслуживание через каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "19",
                "name": "Ремни вентилятора и генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка, замена ремней вентилятора и генератора",
                "parts": [
                    {"name": "Приводной ремень", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "20",
                "name": "Присадка к охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Добавка присадки к охлаждающей жидкости",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Кондиционер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр и проверка кондиционера",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Срединный подшипник",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка срединного подшипника",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "23",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка тормозной системы",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Шлицевые соединения ведущего вала и универсальные шарниры",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шлицевых соединений ведущего вала и универсальных шарниров",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "25",
                "name": "Насос системы смазки",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Заполнение бочки системы смазки",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 5.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "26",
                "name": "Моторное масло и масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и масляного фильтра ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "27",
                "name": "Масло ДВС, охлаждающая жидкость (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ДВС и охлаждающей жидкости",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Цапфа задних полуосей",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка цапф задних полуосей",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Давление в шинах, высота протектора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шин",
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
                "name": "Подшипник вентилятора и шкив натяжения ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника вентилятора и шкива натяжения ремня",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание через каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "32",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, осмотр рамы",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Фильтр КПП и ГТ",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка фильтра КПП и ГТ",
                "parts": [
                    {"name": "Фильтр КПП и ГТ", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Фильтр пилотного маслопотока",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра пилотного маслопотока",
                "parts": [
                    {"name": "Фильтр пилотного контура", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Фильтр грубой очистки топливной системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка, осмотр, замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "37",
                "name": "Крышка заливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки заливной горловины и сетчатого фильтра топливного бака",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Масла с отсеков рулевого управления, тормозов, КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла с отсеков рулевого управления, тормозов, КПП",
                "parts": []
            },
            {
                "item_number": "40",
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
    # IV. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "41",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, осмотр рамы",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Конструкция защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр, проверка работы рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Подшипник опоры насоса",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника опоры насоса",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "45",
                "name": "Подшипник шарниров рамы",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка подшипников шарниров рамы",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.4, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Привод переднего насоса",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в приводе переднего насоса",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "CAT TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в КПП",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание через каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "48",
                "name": "Зазор клапанов ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Замер, регулировка зазоров клапанов ДВС",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в дифференциалах и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "50",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидравлической системе",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Масло в гидравлической системе (общий контур)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидравлической системе (дублирующий пункт заменяемого объема)",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Шарнирные пальцы и перемычка наклона ковша",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шарнирных пальцев и перемычки наклона ковша",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.4, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "53",
                "name": "Масло в системе рулевого управления и тормозной системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в системе рулевого управления и тормозной системе",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (3000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "54",
                "name": "Охлаждающая жидкость системы охлаждения, термостат",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена охлаждающей жидкости и термостата",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "CAT ELC", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Термостат ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Предохранительный клапан системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана системы охлаждения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "56",
                "name": "Зазоры клапанов ДВС, вращателей",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Осмотр, проверка замер, регулировка зазоров клапанов и вращателей ДВС",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_936.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_936.py --dry-run   -> faqat ko'rsatadi
#   python import_936.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
