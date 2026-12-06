"""
KOMATSU GD 825A-2 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "GD 825A-2"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Двигатель (масло и масляный фильтр)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена масла в поддоне картера двигателя и патрона в масляном фильтре",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Коробка передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла. При необходимости долить",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Конечная передача",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла. При необходимости долить",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Раздаточная коробка",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла. При необходимости долить",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Обратный поворотный круг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла. При необходимости долить",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Гидравлическая система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в гидробаке, при необходимости долить",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня электролита аккумуляторной батареи",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Шарнир",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка зазоры шарового шарнира",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Колесная ступица",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и затяжка гайки и болта колесной ступицы",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Ремень вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка натяжения ремня вентилятора",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Ремень генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения ремня генератора",
                "parts": [
                    {"name": "Ремень генератора", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "12",
                "name": "Ремень кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка ремня кондиционера",
                "parts": [
                    {"name": "Ремень кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "13",
                "name": "Тормозная система (ТО-250)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и регулировка ножного тормоза",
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
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "1",
                "name": "Фильтр топливный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Радиатор охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Проверка и очистка ребер радиатора",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Поворотный круг",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и регулировка зазора направляющей поворотного круга",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Тормозная система (ход рычага)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка ход рычага стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Механизм поворотного отвала",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка нагрузки начала проскальзывания муфты сухого типа",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "1",
                "name": "Ведущий вал (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Шкив вентилятора и натяжного",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкива вентилятора и натяжного шкива",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Коробка передач (замена масла и фильтра)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена элемента масляного фильтра, замена масла в картере коробки передач, очистка сетчатого фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Конечная передача (замена масла и очистка)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере конечной передач, и очистка сетчатого фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Гидравлическая система (замена фильтра и масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена элемента фильтра обратной магистрали, очистка сетчатого фильтра в гидробаке, замена масла в гидробаке",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "6",
                "name": "Шарниры и пальцы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка люфта в переднем шаровом шарнире и шаровом пальце тяги",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Колеса (схождение и люфт)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверка и регулировка схождения колес, проверка и регулировка люфта в подшипнике переднего колеса",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Патрон предохранителя от коррозии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена патрона предохранителя от коррозии",
                "parts": [
                    {"name": "Предохранитель от коррозии", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Конструкция ROPS",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка затяжки болтов крепления конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Поглотитель влаги",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена влагопоглотителя",
                "parts": [
                    {"name": "Влагопоглотитель", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "1",
                "name": "Передняя колеса (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Замена смазки в подшипнике переднего колеса",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Обратный поворотный круг",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в картере механизма обратного поворотного круга",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "Komatsu TO-4", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Раздаточная коробка (замена масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в картере раздаточной коробки",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "Komatsu TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "4",
                "name": "Сапун двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка элемента сапуна двигателя",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Сапун общий",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапунов",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Потенциометрический датчик точного управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Очистка и проверка датчика",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Генератор (2000 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка генератора",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Стартер (2000 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Газораспределительный механизм",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка клапанных зазоров двигателя",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Турбонагнетатель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка затяжки деталей, люфта ротора и очистка турбонагнетателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-4000 (4000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "1",
                "name": "Водяной насос",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Демпфер колебаний",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка демпфера колебаний коленвала",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Шкив вентилятора, натяжной шкив",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка шкива вентилятора и натяжного шкива",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_GD825.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_GD825.py --dry-run   -> faqat ko'rsatadi
#   python import_GD825.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
