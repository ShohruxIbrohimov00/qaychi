"""
DRESSTA TD-40E TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "DRESSTA"
MODEL = "TD-40E"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 50 soatlik ishlar (Выполнять только после первых 50 часов работы)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50-Dastlabki",
        "hour": 50,
        "title": "Техническое обслуживание только после первых 50 часов работы",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "21",
                "name": "Заменить возвратные фильтры рабочей, гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена возвратных фильтров рабочей гидравлической системы (после первых 50 ч)",
                "parts": [
                    {"name": "Возвратный фильтр гидросистемы", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Заменить напорные фильтры трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена напорных фильтров трансмиссии (системы движения)",
                "parts": [
                    {"name": "Напорный фильтр трансмиссии", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Очистить всасывающий фильтр трансмиссии",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить всасывающий фильтр трансмиссии (системы движения)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Заменить фильтр в системе сервоуправления рабочей, гидравлической системой",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра в системе сервоуправления рабочей гидравлической системой",
                "parts": [
                    {"name": "Фильтр сервоуправления", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "25",
                "name": "Заменить фильтр в гидравлическом приводе вентилятора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра в гидравлическом приводе вентилятора",
                "parts": [
                    {"name": "Фильтр привода вентилятора", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 50 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "14",
                "name": "Очистить сердцевины радиатора и всех охладителей",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистка сердцевин радиатора и всех охладителей",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Проверить уровень масла в главной раме",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в главной раме",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Проверить и отрегулировать натяжение гусеничных цепей",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и при необходимости отрегулировать натяжение гусеничных цепей",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Проверить герметичность соединений системы впуска воздуха в двигатель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка герметичности соединений системы впуска воздуха в двигатель (шланги, стяжные хомуты)",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Смазать шаровые соединения штоков гидроцилиндров подъема отвала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шаровых соединений штоков гидроцилиндров подъема отвала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Смазать шаровые соединения штоков гидроцилиндров рыхлителя",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шаровых соединений штоков гидроцилиндров рыхлителя",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "20",
                "name": "Смазать шкворневое соединение (ось) балансирной балки с рамой",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворневого соединения балансирной балки с рамой",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "26",
                "name": "Проверить содержание DCA-4 в охлаждающей жидкости и заменить фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Проверить содержание DCA-4 и заменить фильтр охлаждающей жидкости",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости (присадка)", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "27",
                "name": "Проверить и при необходимости очистить шланги системы вентиляции масляного поддона ДВС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Проверить и при необходимости очистить шланги системы вентиляции масляного поддона двигателя",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Проверить натяжение ремня привода генератора и компрессора кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить натяжение ремня привода генератора и компрессора кондиционера",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Проверить состояние вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Визуально проверить состояние вентилятора",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Проверить уровень масла в бортовых передачах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в бортовых передачах",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Визуально проверить состояние приводных ремней",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Визуально проверить состояние приводных ремней",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Спустить отстой из топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слить отстой из топливного бака",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Заменить фильтрующий элемент фильтра предварительной очистки топлива",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтрующий элемент фильтра предварительной очистки топлива",
                "parts": [
                    {"name": "Фильтр предварительной очистки топлива", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Смазать шарнирные соединения верхних распорок",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазать соединения верхних распорок",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Смазать шарнирные соединения поперечных распорок",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазать соединения диагональных / поперечных распорок",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "36",
                "name": "Смазать шарниры ярма подвески гидроцилиндров подъема отвала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазать шарниры ярма подвески гидроцилиндров подъема отвала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "37",
                "name": "Заменить масло в системе смазки двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла в системе смазки двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu/Dressta", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "38",
                "name": "Заменить масляные фильтры в системе смазки двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляных фильтров в системе смазки двигателя",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Dressta", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Заменить топливные фильтры тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливных фильтров тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Dressta", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "40",
                "name": "Проверить уровень масла в корпусах осей рам гусениц",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в корпусах осей рам гусениц",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "41",
                "name": "Проверить величину момента затяжки и подтянуть болты крепления цепных колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить момент затяжки и подтянуть болты крепления цепных колес",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Дополнить смазку в подшипники поперечной трубы ярма цилиндров подъема отвала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Дополнить смазку в подшипники поперечной трубы ярма цилиндров подъема отвала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Dressta", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "43",
                "name": "Очистить фильтр клапана-сапуна бака рабочей гидравлической системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить фильтр клапана-сапуна бака рабочей гидравлической системы",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Заменить сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Очистить всасывающий фильтр трансмиссии",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить всасывающий фильтр трансмиссии",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Заменить напорные фильтры трансмиссии (на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена напорных фильтров трансмиссии",
                "parts": [
                    {"name": "Напорный фильтр трансмиссии", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Очистить сетчатый фильтр откачки масла из коробки передач",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить сетчатый фильтр откачки масла из коробки передач",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Заменить масло в главной раме",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в главной раме",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "CAT TO-4", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Заменить сапун в главной раме",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна в главной раме",
                "parts": [
                    {"name": "Сапун главной рамы", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "50",
                "name": "Заменить масло в бортовых редукторах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в бортовых редукторах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Заменить возвратные фильтры рабочей, гидравлической системы (на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена возвратных фильтров рабочей гидравлической системы",
                "parts": [
                    {"name": "Возвратный фильтр гидросистемы", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "52",
                "name": "Заменить фильтр в гидросистеме привода вентилятора (на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра в гидросистеме привода вентилятора",
                "parts": [
                    {"name": "Фильтр привода вентилятора", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-1500 (1500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1500",
        "hour": 1500,
        "title": "Техническое обслуживание через каждые 1500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "71",
                "name": "Проверить состояние электрических проводов электрооборудования двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние электропроводов электрооборудования двигателя",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Проверить состояние автоматического натяжителя приводных ремней двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние автонатяжителя ремней двигателя",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Проверить состояние соединений в системах впуска воздуха и выпуска газов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить соединения (шланги, хомуты) в системах впуска воздуха и выпуска газов",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Заменить фильтр охлаждающей жидкости в системе охлаждения двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра охлаждающей жидкости двигателя",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 2000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "75",
                "name": "Заменить фильтр в системе сервоуправления рабочей гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра в системе сервоуправления",
                "parts": [
                    {"name": "Фильтр сервоуправления", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "76",
                "name": "Заменить гидравлическое масло в баке рабочей гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Замена гидравлического масла в баке рабочей системы",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Dressta HYDO", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "77",
                "name": "Очистить сетчатый всасывающий фильтр в баке гидросистемы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить сетчатый всасывающий фильтр в баке рабочей гидравлической системы",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Осмотр и ревизия ходовой части путем снятия защитного корпуса",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.5,
                "description": "Ревизия ходовой части на наличие повышенного износа и утечек масла",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-6000 (6000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание через каждые 6000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "79",
                "name": "Очистить двигатель",
                "work_type": WorkType.CLEAN,
                "norm_hours": 2.0,
                "description": "Глубокая очистка двигателя",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Подтянуть болты, крепящие двигатель",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверить момент затяжки и подтянуть болты крепления двигателя",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Проверить состояние гасителя крутильных колебаний коленчатого вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить состояние гасителя крутильных колебаний коленчатого вала двигателя",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Проверить состояние шлангов и герметичность соединений в системах двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить шланги и герметичность соединений в системах двигателя",
                "parts": []
            },
            {
                "item_number": "83",
                "name": "Очистить трубку вентиляции и заменить сапун картера двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Очистить трубку вентиляции и заменить сапун картера двигателя",
                "parts": [
                    {"name": "Сапун картера двигателя", "part_number": None, "brand": "Dressta", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "84",
                "name": "Произвести регулировку зазоров клапанов и форсунок двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Регулировка зазоров клапанов и форсунок двигателя",
                "parts": []
            },
            {
                "item_number": "85",
                "name": "Заменить охлаждающую жидкость в системе охлаждения двигателя (на 6000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости в системе охлаждения двигателя",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Dressta ELC", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_TD-40Е.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_TD-40Е.py --dry-run   -> faqat ko'rsatadi
#   python import_TD-40Е.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
