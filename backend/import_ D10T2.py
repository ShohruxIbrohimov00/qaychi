"""
CAT D10T2 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "D10T2"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Начальные 250 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Начальное техническое обслуживание через первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "27",
                "name": "Электронные насос-форсунки (Начальные 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Осмотр и регулировка электронных насос-форсунок после первых 250 м/ч",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Вращатели клапанов двигателя (Начальные 250 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр вращателей клапанов двигателя после первых 250 м/ч",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Масляные фильтры силовой передачи (Начальные 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляных фильтров силовой передачи после первых 250 м/ч",
                "parts": [
                    {"name": "Фильтр силовой передачи", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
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
                "item_number": "15",
                "name": "Кондиционер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка кондиционера",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Ремень кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка, замена ремня кондиционера",
                "parts": [
                    {"name": "Ремень кондиционера", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "17",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка тормозной системы",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Патрон с присадкой к охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона с присадкой к охлаждающей жидкости",
                "parts": [
                    {"name": "Патрон с присадкой (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Моторное масло и масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла, фильтра ДВС и отбор проб",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Присадка к системе охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Введение присадки к системе охлаждения",
                "parts": [
                    {"name": "Охлаждающая присадка", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Масло ступицы вентилятора (регулируемого)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла ступицы вентилятора",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр элементов несущих конструкций шасси на наличие трещин",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Приводные ремни вентилятора и генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка приводных ремней вентилятора и генератора",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек и устранение утечек рукавов",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Момент затяжки резьбовых соединений ответственных узлов и агрегатов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Концевые пальцы балансирного бруса",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка концевых пальцев балансирного бруса",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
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
                "item_number": "30",
                "name": "Сапун картера ДВС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Подушки балансирного бруса",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена и осмотр подушек балансирного бруса",
                "parts": [
                    {"name": "Подушка балансирного бруса", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "32",
                "name": "Фильтр грубой очистки топлива",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка, осмотр, замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Фильтр тонкой очистки топлива",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Топливная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Прокачка топливной системы",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Заливная крышка и сетка топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка заливной крышки и сетки топливного бака",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Масляный фильтр гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "38",
                "name": "Масляный фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра КПП",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Фильтр лебедки и магнитный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена и очистка фильтра лебедки и магнитного фильтра",
                "parts": [
                    {"name": "Фильтр лебедки", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "40",
                "name": "Уровень масла в камере натяжной пружины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в камере натяжной пружины",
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
        "title": "Техническое обслуживание через каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "41",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач (КПП)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Масло в лебедке",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в лебедке",
                "parts": [
                    {"name": "Трансмиссионное масло лебедки", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "43",
                "name": "Подшипники вилки цилиндра подъема",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка подшипников вилки цилиндра подъема",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "45",
                "name": "Конструкция защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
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
                "item_number": "46",
                "name": "Масло в ступице вентилятора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масла в ступице вентилятора",
                "parts": [
                    {"name": "Моторное/трансмиссионное масло", "part_number": None, "brand": "CAT", "quantity": 3.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Масло в бортовых редукторах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в бортовых редукторах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "48",
                "name": "Масло в гидросистеме",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидравлической системе",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 180.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Рама гусеничных тележек",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр рамы гусеничных тележек",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Направляющие рам гусеничных тележек",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр направляющих рам гусеничных тележек",
                "parts": []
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
                "item_number": "51",
                "name": "Термостат системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Очистка и замена термостата системы охлаждения",
                "parts": [
                    {"name": "Термостат ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "52",
                "name": "Опоры ДВС и виброгаситель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр опор ДВС и виброгасителя",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Зазоры клапанов, вращатели клапанов ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка, осмотр, регулировка зазоров клапанов и вращателей клапанов ДВС",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Охлаждающая жидкость системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости в системе охлаждения",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "CAT ELC", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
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
                "item_number": "58",
                "name": "Зазоры клапанов ДВС, вращателей (4000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка и регулировка зазоров клапанов ДВС",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-5000 (5000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-5000",
        "hour": 5000,
        "title": "Техническое обслуживание через каждые 5000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "55",
                "name": "Генератор и стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Осмотр генератора и стартера",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Водяной насос ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр водяного насоса ДВС",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Охлаждающая жидкость с увеличенным сроком службы (ELC)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости с увеличенным сроком службы (ELC)",
                "parts": [
                    {"name": "Антифриз CAT ELC", "part_number": None, "brand": "CAT ELC", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "58",
                "name": "Турбонагнетатель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр турбонагнетателя",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_ D10T2.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_ D10T2.py --dry-run   -> faqat ko'rsatadi
#   python import_ D10T2.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
