"""
К-703МА-12-ОП / К-702МБА-01-БКУ TXK reglamentlarini (faqat 50 m/ч va undan yuqori moto/soat asosida)
va Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "К-702"
MODELS_LIST = ["МБА-01- БКУ-03", "МБА-01-БКУ","БКУ"]
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-50 (50 moto/soat - Dastlabki)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50",
        "hour": 50,
        "title": "Техническое обслуживание № 1 (125 моточасов)", # Hujjatda 125 deb ko'rsatilgan
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Фильтр центробежной очистки масла",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, промывка центрифуги",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Система смазки ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Масло в бак гидросистем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Масло в КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Масло в мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Воздушный баллон",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слить конденсат из воздушных баллонов",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Топливный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Слить отстой из топливных фильтров",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Приводные ремни",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить, отрегулировать натяжение приводных ремней",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Тормозная система",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверить, отрегулировать ход штоков тормозных камер",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка уровня и плотности электролита",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Воздушные фильтры",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить фильтрующие элементы, при необходимости обслужить",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Смазочные работы",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Смазка пальцев гидроцилиндров, рулевого управления и др.",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "13",
                "name": "Крепление колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и подтяжка крепления колес",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Крепление ведущих мостов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и подтяжка гаек стремянок крепления ведущих мостов",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Карданный вал",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и подтяжка крепления фланцев карданных валов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "16",
                "name": "Воздушный фильтр (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена воздушных фильтров",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "ЯМЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "17",
                "name": "Масло трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "18",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра КПП",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "ЯМЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "19",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла гидросистемы, очистка фильтров",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "20",
                "name": "Масло мостов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в переднем и заднем мостах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_K703.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_K703.py --dry-run   -> faqat ko'rsatadi
#   python import_K703.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)
