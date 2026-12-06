"""
СТАНИСЛАВ К-704-04-БКК TXK reglamenti (faqat moto/soat va obkatka asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "СТАНИСЛАВ"
MODEL = "К-704-04"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Obkatka davri (50 moto/soat - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50-Dastlabki",
        "hour": 50,
        "title": "Техническое обслуживание после окончания обкатки (50 моточасов)",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "21",
                "name": "Мойка трактора (после обкатки)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистите места обслуживания на тракторе от пыли и грязи",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Затяжка болтов и гаек",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Внимательно проверьте затяжку болтов и гаек крепления узлов и деталей трактора",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Головка цилиндров двигателя (протяжка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверьте момент затяжек гаек шпилек крепления головок цилиндров и при необходимости подтяните",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "ГРМ (регулировка зазоров)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверьте и при необходимости отрегулируйте тепловые зазоры в приводе клапанов ГРМ",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Угол опережения топлива",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверьте и при необходимости отрегулируйте установочный угол опережения впрыскивания топлива",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "ТНВД (протяжка соединений)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтяните резьбовые соединения муфты привода топливного насоса высокого давления",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте момент затяжки болтов крепления стартера",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Замена масел и фильтров (ДВС, КПП, мосты, гидросистема)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замените масло в двигателе, фильтр ДВС, масло КПП, главных и бортовых передач, гидросистемы",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Лукойл/CAT", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр масляный ДВС", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Трансмиссионное масло КПП и мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Промывка фильтрующих элементов",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Промойте фильтрующие элементы всасывающего/сливного фильтров гидросистемы, КПП и фильтр центробежной очистки",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Смазка узлов и подшипников",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смажьте оси вертикального шарнира рамы, пальцы навесного оборудования, крестовины карданных валов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "31",
                "name": "Соединения труб и шлангов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте затяжку хомутов патрубков, соединений воздуховодов, шлангов и фланцев",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Привод ремней, стояночный тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и при необходимости отрегулируйте натяжение приводных ремней и стояночный тормоз",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Соединение узлов (протяжка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и при необходимости подтяните резьбовые соединения всех узлов трактора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. Dastlabki 250 soatlik головка протяжка (SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание на первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 2,
        "works": [
            {
                "item_number": "34",
                "name": "Головка цилиндров (протяжка на 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проводить подтяжку гаек крепления головок цилиндров моментом 240-260 Нм",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание № 1 (каждые 250 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "36",
                "name": "Мойка трактора (ТО-1)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистите места обслуживания на тракторе от пыли и грязи",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Воздушный фильтр",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте состояние фильтроэлементов при загорании контрольной лампы",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Передаточный вал",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проведите затяжку болтов передаточного вала",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Фильтр КПП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проведите очистку фильтра трансмиссионного масла",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Фильтр гидросистемы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проведите очистку патрона обратного гидравлического фильтра, маслоналивного фильтра",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверьте уровень и при необходимости долейте охлаждающую жидкость",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Масло в коробку передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень трансмиссионного масла в КПП и при необходимости долейте",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Стояночный тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и при необходимости отрегулируйте стояночный тормоз (зазор не менее 1,2 мм)",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Болты ДВС и КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте крутящий момент затяжки установочных болтов двигателя и корпуса трансмиссии",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Масло в гидросистеме",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень гидравлического масла, при необходимости долейте",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Масло в картерах главных и бортовых передач ведущих мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень масла в главных и бортовых передачах ведущих мостов",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Давление воздуха в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние шин, давление воздуха и затяжку болтов обода колеса",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Электрическая система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте работу всех ламп и датчиков",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Трубопроводы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте отсутствие протечек в масляных, гидравлических и воздушных трубопроводах",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте уровень тормозной жидкости, толщину колодок и работу рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Приводные ремни ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и при необходимости отрегулируйте натяжение приводных ремней",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Фильтр центробежной очистки масла",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Промойте фильтр центробежной очистки масла",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Форсунка (ТО-1)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Снимите форсунки и проведите их техническое обслуживание на двигателе",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Топливный фильтр грубой очистки",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Слейте отстой из фильтра грубой очистки топлива",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Смазочные работы (ТО-1)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смажьте оси вертикального шарнира рамы, оси и пальцы навесного оборудования",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "56",
                "name": "Ход штоков тормозных камер рабочих тормозов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и отрегулируйте ход штоков тормозных камер (в пределах 30-45 мм)",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень и плотность электролита в АКБ, состояние клемм",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Масло ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замените масло в системе смазки двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "59",
                "name": "Фильтрующий элемент ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замените фильтрующий элемент масляного фильтра ДВС",
                "parts": [
                    {"name": "Фильтр масляный ДВС", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. Boshlang'ich 500 soatlik ishlar (Техническое обслуживание на первые 500 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Техническое обслуживание на первые 500 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 4,
        "works": [
            {
                "item_number": "60",
                "name": "Масло в КПП и ГТ (на первые 500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените при проведении первого ТО-2 трансмиссионное масло в КПП и гидротрансформаторе",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "61",
                "name": "Форсунка и головки цилиндров (на первые 500 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Снимите форсунки, проведите ТО. Подтяните гайки крепления головок цилиндров моментом 240-260Нм",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание № 2 (каждые 500 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "63",
                "name": "Топливный фильтр грубой очистки (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замените фильтрующий элемент грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "64",
                "name": "Воздушный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Проведите очистку загрязненной чашки воздушного фильтра, проверьте степень загрязненности",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Карданный вал",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проведите затяжку крепления болтов карданного вала",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Фильтр КПП (промывка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Промойте фильтр трансмиссионного масла",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Фильтр центробежной очистки масла",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Промойте фильтр центробежной очистки масла",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Воздушных труб, трубы охлаждения, гибких труб",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проведите затяжку зажимов трубы охлаждения, соединений всех воздушных труб и фланцев",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "ГРМ",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверьте и при необходимости отрегулируйте тепловые зазоры в приводе клапанов",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Охлаждающая жидкость",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверьте уровень охлаждающей жидкости и при необходимости долейте",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Масло КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень трансмиссионного масла и при необходимости долейте",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Стояночный тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и отрегулируйте стояночный тормоз, зазоры, толщину колодок",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Муфта опережения впрыскивания топлива",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте установочный уровень муфты опережения впрыскивания топлива",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "ТНВД",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтяните резьбовые соединения муфты привода топливного насоса высокого давления",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Турбокомпрессор",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтяните крепления турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Смазочные работы (ТО-2)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смажьте оси вертикального шарнира рамы, пальцы навесного оборудования, крестовины",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 2.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "77",
                "name": "Фильтр гидробак (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замените фильтрующие элементы в гидробаке и промойте корпуса фильтров",
                "parts": [
                    {"name": "Фильтр бумажный гидробака", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание № 3 (каждые 1000 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "79",
                "name": "Топливный фильтр тонкой очистки (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замените сменный фильтр для топлива тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "СТАНИСЛАВ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "80",
                "name": "Охлаждающая жидкость (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените охлаждающую жидкость в системе",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Tosol/Antifreeze", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "81",
                "name": "Трансмиссионное масло (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените трансмиссионное масло",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "CAT TO-4", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "82",
                "name": "Тормозная жидкость (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замените тормозную жидкость в системе",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 8.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "83",
                "name": "Топливный фильтр грубой очистки (промывка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Промойте фильтр грубой очистки топлива на двигателе",
                "parts": []
            },
            {
                "item_number": "84",
                "name": "Фильтр гидросистемы (промывка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Промойте всасывающий и сливной фильтры гидросистемы",
                "parts": []
            },
            {
                "item_number": "85",
                "name": "ГРМ и регулировка клапанов (ТО-3)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Отрегулируйте тепловые зазоры клапанов, проверьте моменты затяжки головок цилиндров",
                "parts": []
            },
            {
                "item_number": "86",
                "name": "Система охлаждения (хомуты)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте затяжку хомутов патрубков системы охлаждения",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Воздуховоды и шланги",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте соединения воздуховодов, шлангов, фланцев, отсутствие протечек",
                "parts": []
            },
            {
                "item_number": "88",
                "name": "Рулевое управление",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте работу системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "89",
                "name": "Рама трактора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте состояние рамы, отсутствие трещин и фиксирующих болтов",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "ТНВД (проверка)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Снимите для проверки топливный насос высокого давления",
                "parts": []
            },
            {
                "item_number": "91",
                "name": "Компрессор (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Наполните смазкой полости подшипников натяжного устройства компрессора",
                "parts": []
            },
            {
                "item_number": "92",
                "name": "Воздушный фильтр и впускной тракт",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проведите ТО воздушного фильтра и впускного тракта",
                "parts": []
            },
            {
                "item_number": "93",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проведите техническое обслуживание генератора",
                "parts": []
            },
            {
                "item_number": "94",
                "name": "Гидравлическая система",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистите гидравлический бак и проверьте всасывающий патрубок",
                "parts": []
            },
            {
                "item_number": "95",
                "name": "ДВС (холостой ход)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Отрегулируйте холостой ход двигателя",
                "parts": []
            },
            {
                "item_number": "96",
                "name": "Крепежные работы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Затяните крепежные винты и соединения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-4 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание № 4 (каждые 2000 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "98",
                "name": "Масло главной и конечной передачи ведущих мостов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замените масло в картерах главных и конечных передач ведущих мостов",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "99",
                "name": "Масло гидросистемы (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замените масло в гидробаке",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_К -704-04.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_К -704-04.py --dry-run   -> faqat ko'rsatadi
#   python import_К -704-04.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
