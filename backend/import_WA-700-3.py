"""
KOMATSU WA-700-3 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "WA-700-3"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Техническое обслуживание через первые 250 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание через первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "4",
                "name": "Замена фильтрующего элемента масляного фильтра коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента масляного фильтра коробки передач после первых 250 м/ч",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "5",
                "name": "Замена фильтрующего элемента масляного фильтра гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента масляного фильтра гидробака после первых 250 м/ч",
                "parts": [
                    {"name": "Гидравлический фильтр гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "6",
                "name": "Замена масла в поддоне двигателя, замена патрона масляного фильтра двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена масла в поддоне двигателя и масляного фильтра ДВС после первых 250 м/ч",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "4",
                "name": "Проверка уровня электролита в аккумуляторной батарее",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня электролита в аккумуляторной батарее",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Проверка и регулировка натяжения ремня генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения ремня генератора",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Проверка и регулировка натяжения ремня компрессора кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения ремня компрессора кондиционера",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Проверка и затяжка ослабленных гаек ступицы колеса",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и затяжка гаек ступицы колеса (передняя и задняя оси)",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Очистка фильтра рециркулирующего воздуха кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтра рециркулирующего воздуха кондиционера",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Замена масла в поддоне двигателя, замена масляного фильтра (каждые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена масла в поддоне двигателя и масляного фильтра ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"},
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
        "title": "Техническое обслуживание через каждые 500 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "5",
                "name": "Замена патрона топливного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "6",
                "name": "Замена фильтрующего элемента масляного фильтра коробки передач (каждые 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента масляного фильтра КПП",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Смазка промежуточного ведущего вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка промежуточного ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "8",
                "name": "Проверка ремня вентилятора на износ",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка ремня вентилятора на износ",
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
        "title": "Техническое обслуживание через каждые 1000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "6",
                "name": "Замена масла в картере коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "7",
                "name": "Очистка сапуна картера коробки передач",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера коробки передач",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Смазка узлов и агрегатов (ТО-1000)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Смазка пальцев шарниров рамы, опор ведущего вала, универсальных шарниров и тяги стояночного тормоза",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "9",
                "name": "Проверка затяжки деталей турбо нагнетателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка затяжки деталей турбонагнетателя",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Очистка сетчатого топливного фильтра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сетчатого топливного фильтра",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Замена патрона предохранителя от коррозии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена патрона предохранителя от коррозии",
                "parts": [
                    {"name": "Предохранитель от коррозии", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Замена фильтрующего элемента воздухоочистителя двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента воздухоочистителя двигателя",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. Dastlabki 2000 soatlik ishlar (Техническое обслуживание через первые 2000 моточасов - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000-Dastlabki",
        "hour": 2000,
        "title": "Техническое обслуживание через первые 2000 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 5,
        "works": [
            {
                "item_number": "7",
                "name": "Проверка и регулировка рабочего давления форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверка и регулировка рабочего давления форсунки после первых 2000 м/ч",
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
        "title": "Техническое обслуживание через каждые 2000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "7",
                "name": "Замена масла в гидробаке",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидробаке",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 350.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "8",
                "name": "Замена элемента фильтра гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена элемента фильтра гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Замена сапуна гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидробака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "10",
                "name": "Замена масла переднего и заднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла переднего и заднего моста",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 200.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "11",
                "name": "Замена фильтрующего элемента рециркуляции и наружного воздуха кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента кондиционера",
                "parts": [
                    {"name": "Фильтр кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Очистка сетчатого фильтра контура PPC",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра контура PPC",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Очистка элемента сапуна двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка элемента сапуна двигателя",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Проверка генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка генератора",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Проверка стартера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Проверка и регулировка клапанного зазора зазора двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка клапанного зазора двигателя",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Проверка изношенности тормозного диска",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка изношенности тормозного диска",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Очистка и проверка турбо нагнетателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Очистка и проверка турбонагнетателя",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Очистка внутренних частей турбокомпрессора",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистка внутренних частей турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Проверка осевого, радиального биения ротора турбокомпрессора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка осевого и радиального биения ротора турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Проверка гидроаккумулятора PPC (работа)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка работы гидроаккумулятора PPC",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Проверка гидроаккумулятора PPC (давление)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления гидроаккумулятора PPC",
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
                "item_number": "8",
                "name": "Проверка водяного насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Проверка демпфера крутильных колебаний",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка демпфера крутильных колебаний",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Проверка шкива вентилятора и натяжного шкива",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка шкива вентилятора и натяжного шкива",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Проверка и регулировка компрессора кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка компрессора кондиционера",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_WA-700-3.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_WA-700-3.py --dry-run   -> faqat ko'rsatadi
#   python import_WA-700-3.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
