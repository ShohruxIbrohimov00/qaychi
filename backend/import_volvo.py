"""
VOLVO (L90, L90B, L150, L180, L180E) TXK reglamentlarini (faqat 250 m/ч va undan yuqori) 
va Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "VOLVO"
MODELS_LIST = ["L90", "L180-F", "L150", "L180", "L180E"]
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "21",
                "name": "Моторное масло и фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и фильтра двигателя, отбор проб",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Volvo", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Volvo", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Приводные ремни",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка или замена ремней генератора/кондиционера",
                "parts": []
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
                "name": "Уровень масла в мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в мостах",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Комплексная смазка",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Комплексная смазка узлов по схеме №1",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Volvo", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (500 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "26",
                "name": "Фильтр гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра гидравлической системы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Volvo", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "27",
                "name": "Масло трансмиссионное",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в коробке передач и очистка/замена фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание каждые 1000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "28",
                "name": "Масло в мостах (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла переднего и заднего мостов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Фильтр гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра гидробака",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Volvo", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Сапун бака гидравлики",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна бака гидравлики",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Volvo", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание каждые 2000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "31",
                "name": "Масло гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидросистеме",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Volvo HYDO", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "32",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "Volvo", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_volvo.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_volvo.py --dry-run   -> faqat ko'rsatadi
#   python import_volvo.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)
