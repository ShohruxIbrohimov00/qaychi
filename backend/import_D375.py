"""
KOMATSU D375A-6R TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "D375A-6R"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (ТЕХОБСЛУЖИВАНИЕ ЧЕРЕЗ ПЕРВЫЕ 250 МОТОЧАСОВ)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание через первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масляный фильтрующий элемент коробки передач и гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтрующего элемента КПП и гидротрансформатора",
                "parts": [
                    {"name": "Фильтр КПП и ГТ", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масло силовой передачи и очистка сетчатого фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла силовой передачи, очистка сетчатого фильтра насоса силовой передачи",
                "parts": [
                    {"name": "Трансмиссионное масло силовой передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Масло гидросистемы, очистка фильтра гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в гидросистеме и очистка сетчатого фильтра гидробака",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масло конечной передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла конечной передачи",
                "parts": [
                    {"name": "Трансмиссионное масло бортовых/конечных передач", "part_number": None, "brand": "Komatsu TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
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
                "item_number": "5",
                "name": "Смазка шарниров и точек сочленений шасси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Шприцевание опорной вилки, шарнирных сочленений рукояти отвала, рыхлителя, балансирной балки",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "6",
                "name": "Уровень электролита в аккумуляторной батарее",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и плотности электролита в АКБ",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Работоспособность тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка эффективности тормозной системы",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Уровень масла в картер демпфера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в картере демпфера",
                "parts": []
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
                "item_number": "9",
                "name": "Масло в поддоне двигателя и масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Отбор проб и замена масла в поддоне двигателя, замена масляного фильтра",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu", "quantity": 55.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "10",
                "name": "Патрон топливного фильтра грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "11",
                "name": "Патрон главного топливного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона главного топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Фильтрующий элемент масляного коробки передач и гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента КПП и гидротрансформатора",
                "parts": [
                    {"name": "Фильтр КПП и ГТ", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "13",
                "name": "Масла в картере конечной передачи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и доливка масла в картере конечной передачи",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Приводной ремень генератора и кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка и замена приводного ремня генератора и кондиционера",
                "parts": [
                    {"name": "Приводной ремень", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "15",
                "name": "Воздушный фильтр кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка воздушного фильтра кондиционера",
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
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "16",
                "name": "Масла в картере силовой передачи, очистка сетчатых фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в силовой передаче, промывка сетчатых фильтров насоса",
                "parts": [
                    {"name": "Трансмиссионное масло силовой передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "17",
                "name": "Сетчатого топливного фильтра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проверка и очистка сетчатого топливного фильтра",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Сапуна в корпусе муфты рулевого механизма",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна в корпусе муфты рулевого механизма",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Уровня масла в корпусе натяжной пружины, рубашке вспомогательного цилиндра",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и доливка уровня масла",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Крепежных болтов конструкции ROPS",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и подтяжка крепежных болтов защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Сапун гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидробака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Затяжка хомутов выхлопной трубы двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка затяжки хомутов между воздушным фильтром, турбонагнетателем и двигателем",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Натяжного шкива приводного ремня генератора и компрессора кондиционера",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Проверка и смазка натяжного шкива",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.1, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "25",
                "name": "Масла в гидробаке, масляного фильтра гидросистемы, сетчатого фильтра гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Замена масла в гидробаке, масляного фильтра гидросистемы и очистка сетчатого фильтра",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидравлического бака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "26",
                "name": "Масла в картере конечной передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере конечной передачи",
                "parts": [
                    {"name": "Трансмиссионное масло бортовой передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "27",
                "name": "Масла в картере демпфера, сапуна демпфера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в картере демпфера, очистка сапуна демпфера",
                "parts": [
                    {"name": "Моторное/трансмиссионное масло демпфера", "part_number": None, "brand": "Komatsu", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Масла в шарнирной опоре",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и доливка масла в шарнирной опоре",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Зазор клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка зазоров клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Давления зарядки азота в гидроаккумуляторе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка давления зарядки азота в гидроаккумуляторе контура управления",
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
                "item_number": "31",
                "name": "Гидроаккумулятор (для контура управления) - Замена",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена гидроаккумулятора для контура управления",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Водяного насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка водяного насоса ДВС",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Рамы ходовой части, рабочего оборудования",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка рамы ходовой части и рабочего оборудования (отвала, рыхлителя) на трещины",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Хомутов трубопроводов высокого давления, затвердевание резины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка хомутов РВД высокого давления, проверка на затвердевание резины",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Защитных колпачков топливопроводов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка защитных колпачков топливопроводов высокого давления",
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
                "item_number": "36",
                "name": "Хомуты трубопровода высокого давления (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена хомутов трубопровода высокого давления",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Защитный колпачок топливопровода",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Обслуживание и смазка защитных колпачков топливопровода",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_D375.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_D375.py --dry-run   -> faqat ko'rsatadi
#   python import_D375.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
