"""
KOMATSU WA900-8R TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "WA900-8R"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Техническое обслуживание первые 250 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание первые 250 м/ч",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "30",
                "name": "Фильтр масляный КПП (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замените патрон масляного фильтра коробки передач после первых 250 м/ч",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Фильтр гидробака (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтрующий элемент гидробака после первых 250 м/ч",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "32",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня электролита аккумуляторной батареи",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Ремень генератора и кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка приводного ремня генератора и компрессора кондиционера",
                "parts": [
                    {"name": "Приводной ремень", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "34",
                "name": "Ступицы колеса",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка плотности затяжки болтов ступицы колеса",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка работы гидроаккумулятора тормозной системы и проверка работы стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Фильтр воздуха кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтров наружного рециркулирующего воздуха кондиционера",
                "parts": [
                    {"name": "Фильтр кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "37",
                "name": "Двигатель (масло и масляный фильтр)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена масла в поддоне картера двигателя и замена патрона масляного фильтра двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "38",
                "name": "Двигатель (патрон топливного фильтра грубой очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра грубой очистки",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Коробка передач (патрон фильтра)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона фильтра масла коробки передач",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "40",
                "name": "Центрального приводного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка центрального приводного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "41",
                "name": "Тормозная система (фильтр охлаждения)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона масляного фильтра системы охлаждения тормозов",
                "parts": [
                    {"name": "Фильтр охлаждения тормозов", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "42",
                "name": "Фильтр топливный главный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона главного топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена элемента сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "44",
                "name": "Коробка передач (замена масла и очистка сапунов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в картере коробки передач, очистка сетчатого фильтра и сапуна коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "45",
                "name": "Палец центрального шарнира",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца центрального шарнира",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Центральная опора ведущего вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка центральной опоры ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Трубопровод двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить все точки затяжки хомутов впускного трубопровода двигателя",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Навес ROPS",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить крепежные болты Навеса ROPS",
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
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "49",
                "name": "Гидравлическая система (замена масла и фильтра)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Замена масла в гидробаке, замена элементов масляного фильтра и сапуна гидробака, очистка сетчатого фильтра",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 400.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "53",
                "name": "Мост (замена масла в кожухе)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в кожухе моста",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Фильтр воздуха кондиционера (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтров наружного и рециркулирующего воздуха кондиционера",
                "parts": [
                    {"name": "Фильтр кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Тормозная система (проверка диска)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка тормозного диска на износ",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Фильтр контура PPC",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра контура PPC",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "63",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "Komatsu", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "64",
                "name": "Ведущий вал (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазка ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "65",
                "name": "Водяной насос",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Компрессор кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка компрессора кондиционера",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-8000 (8000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание каждые 8000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "70",
                "name": "Хомуты топливопровода высокого давления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена хомутов топливопровода высокого давления двигателя",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Защитные колпачки топливопровода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Замена и осмотр защитных колпачков топливопровода",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Стартер и генератор (капитальный ремонт)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Капитальный ремонт стартера и генератора",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Генератор (капитальный ремонт)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Капитальный ремонт генератора",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_WA-900-8R.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_WA-900-8R.py --dry-run   -> faqat ko'rsatadi
#   python import_WA-900-8R.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
