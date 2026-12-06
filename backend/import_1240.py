"""
BRENNER 1240 TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "BRENNER"
MODEL = "1240"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 50 soatlik ishlar (Техническое обслуживание после первых 50 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50-Dastlabki",
        "hour": 50,
        "title": "Техническое обслуживание после первых 50 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "КПП и гидросистемы (после 50 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить и прочистить воздуховыпускные отверстия КПП и бака гидравлической жидкости, проверить фильтр откачивающей магистрали",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Гидравлическая система (после 50 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить все узлы гидравлической системы на наличие признаков утечки масла",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Тормозная система (после 50 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить узлы тормозной системы, прочистить сетку отстойника тормозной жидкости, проверить уровень",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-50 (50 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50",
        "hour": 50,
        "title": "Техническое обслуживание через каждые 50 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "4",
                "name": "Уровень масла КПП, гидросистемы и тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень жидкостей в КПП, баке гидравлической жидкости и насосе усилителя тормозной системы",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Болты крепления карданных валов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить и протянуть все соединительные болты карданных валов",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Болты крепления колесных дисков, тормозных суппортов и мостов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и протянуть болты колесных дисков, тормозных суппортов и ведущего моста",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Болты крепления ножа отвала",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить и затянуть все соединительные болты лезвия (нож) отвала",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-100 (100 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-100",
        "hour": 100,
        "title": "Техническое обслуживание через каждые 100 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "8",
                "name": "Блок радиатора",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Прочистить блок радиаторов",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Фильтр топливный бак",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Прочистить фильтр заливки топлива топливного бака",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. Dastlabki 250 soatlik ishlar (Техническое обслуживание после первых 250 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание после первых 250 моточасов работы",
        "section_type": SectionType.INITIAL,
        "sort_order": 4,
        "works": [
            {
                "item_number": "10",
                "name": "Тормозная система (после 250 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить узлы тормозной системы, прочистить сетку отстойника тормозной жидкости",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "КПП (после 250 м/ч)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проверить и прочистить воздуховыпускное отверстие КПП, прочистить фильтрующий элемент масляного фильтра",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Масло передних и задних мостов (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить трансмиссионное масло в переднем и заднем мостах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Фильтр топливного бака (после 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить фильтр топливного бака",
                "parts": [
                    {"name": "Фильтр топливного бака", "part_number": None, "brand": "BRENNER", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "14",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить состояние аккумулятора, очистить его поверхности и контакты клеммы",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Болты рабочего оборудования и соединительных узлов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить соединительные болты рабочего оборудования, рамы на ослабление и сварные узлы на трещины",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Передний и задний мост",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить соединительные узлы мостов, двигателя, КПП и рам на наличие признаков ослабления",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Шины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить давление в шинах",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Масло ДВС (каждые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "BRENNER", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "19",
                "name": "Фильтр масляный ДВС (каждые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить масляные фильтра ДВС, смазать уплотнительное кольцо маслом",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "BRENNER", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. Dastlabki 500 soatlik ishlar (Техническое обслуживание после первых 500 моточасов)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Техническое обслуживание после первых 500 моточасов работы",
        "section_type": SectionType.INITIAL,
        "sort_order": 6,
        "works": [
            {
                "item_number": "20",
                "name": "Гидравлическая система (после 500 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить узлы гидравлической системы на утечки, прочистить воздуховыпускные отверстия гидробака",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Фильтр гидросистемы (после 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить откачивающий фильтр гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "BRENNER", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Тормозная система и жидкость (после 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Проверить узлы тормозной системы, при необходимости заменить фильтр и тормозную жидкость",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "23",
                "name": "Стояночный тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить эффективность торможения стояночного тормоза, при необходимости выполнить регулировку",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Тормозная система (износ дисков и колодок)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить износ тормозных дисков и тормозных колодок системы тормоза, при необходимости заменить",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "КПП (сапун и фильтр)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить и прочистить воздуховыпускное отверстие КПП, фильтрующий элемент втягивающего фильтра",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Масло КПП (каждые 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в КПП со сбросом старого масла и заливкой свежего",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "27",
                "name": "Масла переднего и заднего моста (каждые 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить трансмиссионное масло в переднем и заднем мостах (не реже 1 раза в год)",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Масло КПП (на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в КПП",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Тормозная жидкость (замена на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить тормозную жидкость",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "30",
                "name": "Фильтр гидравлика (на 1000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить откачивающий фильтр гидравлической жидкости",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "BRENNER", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Масла гидравлической системы (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить масло гидравлической системы",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "BRENNER HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "32",
                "name": "Соединительные шарниры",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить зазоры и износ штифтов и муфт всех соединительных шарниров",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Преобразователь крутящего момента",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло преобразователя крутящего момента КПП",
                "parts": [
                    {"name": "Масло гидротрансформатора", "part_number": None, "brand": "CAT TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Главный привод ведущего моста и колесный редуктор",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масла ведущего моста и колесного редуктора",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Фильтр воздушный (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить воздушный фильтр",
                "parts": [
                    {"name": "Воздушный фильтр", "part_number": None, "brand": "BRENNER", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "36",
                "name": "Масло гидросистемы (замена на 2000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла гидросистемы, очистить гидробак, заменить откачивающий фильтр",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "BRENNER HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "37",
                "name": "Охлаждающая жидкость (замена на 2000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить охлаждающую жидкость агрегата радиаторов (не реже 1 раза в год)",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Tosol/Antifreeze", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "38",
                "name": "Эксплуатационные характеристики агрегатов",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить рабочие характеристики преобразователя крутящего момента, КПП, мостов",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Поворотное устройство",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проводить проверку поворотного устройства разборкой и корректировать угол поворота",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Гидросистема и рабочий цилиндр",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка многоходового клапана, герметичности цилиндров и измерение рабочего давления",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Сварочные швы всех мест рамы",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить рабочее устройство, сварочные швы на всех местах рамы и состояние болтов/гаек",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Сварочные швы и места усилия обода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить сварочный шов и места усилия обода, корректировать деформацию",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_1240.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_1240.py --dry-run   -> faqat ko'rsatadi
#   python import_1240.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
