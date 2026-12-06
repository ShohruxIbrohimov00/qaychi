"""
UzXCMG XS203J TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "UzXCMG"
MODEL = "XS203J"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 50 soatlik ishlar (Первоначальный 50 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50-Dastlabki",
        "hour": 50,
        "title": "Первоначальное техническое обслуживание (50 м/ч)",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "11",
                "name": "Заменить топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить топливный фильтр после первых 50 моточасов",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Заменить моторное масло и фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в поддоне картера двигателя и масляного фильтра",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 16.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "13",
                "name": "Заменить масловодоотделитель",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масловодоотделитель (сепаратор топлива)",
                "parts": [
                    {"name": "Фильтр масловодоотделителя", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "14",
                "name": "Заменить фильтр гидравлического масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить фильтр гидравлического масла",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Замена смазочного масла КПП и фильтроэлемента",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена смазочного масла коробки передач и фильтроэлемента ее фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "16",
                "name": "Заменить смазочное масло ведущего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить смазочное масло ведущего моста",
                "parts": [
                    {"name": "Трансмиссионное масло моста", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-50 (Каждые 50 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50",
        "hour": 50,
        "title": "Техническое обслуживание каждые 50 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "17",
                "name": "Проверить и почистить воздушный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проверить и почистить воздушный фильтр",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Смазка шарнирного механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарнирного механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Смазка поворотного цилиндра и передаточного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка поворотного цилиндра и части передаточного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "20",
                "name": "Смазка подшипника выключения",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника выключения",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Проверить давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить давление в шинах",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Проверить уровень масла в коробке передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла в коробке передач и смазочном масле",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-250 (Каждые 250 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "23",
                "name": "Колеса (уровень масла переднего вальца)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла переднего колеса (вальца)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Амортизационные блоки переднего колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить резиновые амортизационные блоки переднего вальца",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Ведущий мост (уровень масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла ведущего моста",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Радиатор",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Проверить и почистить радиатор охлаждения",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Впускной патрубок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить впускной патрубок двигателя",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить работу тормозной системы",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Кондиционер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Техническое обслуживание кондиционера",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Заменить моторное масло и фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить моторное масло и масляный фильтр ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "XCMG", "quantity": 16.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Заменить дизельный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр тонкой очистки топлива",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "32",
                "name": "Заменить масловодоотделитель",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр масловодоотделителя (грубой очистки)",
                "parts": [
                    {"name": "Фильтр масловодоотделителя", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-500 (Каждые 500 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "33",
                "name": "Заменить фильтр гидравлического масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра гидравлического масла",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Смазка шарнира заднего капота и других деталей",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шарнира заднего капота и других деталей",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Заменить смазочное масло ведущего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить смазочное масло ведущего моста",
                "parts": [
                    {"name": "Трансмиссионное масло моста", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "36",
                "name": "Техническое обслуживание аккумуляторов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Техническое обслуживание аккумуляторов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-1000 (Каждые 1000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "37",
                "name": "Гидравлическая система (конденсат и осадки)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Выпустить конденсат и осадки из гидравлического бака",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Бак топливный (конденсат и осадки)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Выпустить конденсат и осадки из дизельного бака",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Сброс воздуха от топливной системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Сброс воздуха от топливной системы",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Проверить зазор клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверить и отрегулировать зазор клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Проверить степень натяжения ремня двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Проверить степень натяжения ремня двигателя",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Заменить воздушный фильтр (главный и защитный)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить главный фильтрующий элемент воздушного фильтра и защитный фильтрующий элемент",
                "parts": [
                    {"name": "Воздушный фильтр (основной/безопасности)", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Замена смазочного масла КПП и фильтроэлемента",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена смазочного масла коробки передач и фильтроэлемента ее фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр КПП", "part_number": None, "brand": "XCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-2000 (Каждые 2000 м/ч - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "44",
                "name": "Заменить гидравлическое масло",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить гидравлическое масло в гидросистеме",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "XCMG HYDO", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "45",
                "name": "Замена смазки переднего колеса (вальца)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла/смазки в камере вибрационного вальца",
                "parts": [
                    {"name": "Трансмиссионное/вибро-масло вальца", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Зазор фрикционного диска тормоза приводного моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверить и регулировать зазор фрикционного диска тормоза приводного моста",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Замена тормозной жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена тормозной жидкости в тормозной системе",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_XS203J.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_XS203J.py --dry-run   -> faqat ko'rsatadi
#   python import_XS203J.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
