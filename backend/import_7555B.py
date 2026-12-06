"""
БелАЗ-7555В TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "БелАЗ"
MODEL = "7555В"
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Техническое обслуживание № 1 - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание № 1 (Первые 250 моточасов)",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "24",
                "name": "Работы по ЕО (в рамках ТО-1)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Выполнить все операции ежедневного технического обслуживания",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Гайки крепления колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Подтянуть гайки крепления колес. Ослабление гаек не допускается",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Система смазки ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить и при необходимости обслужить систему смазки ДВС",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Масло в баке объединенной гидросистемы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень и при необходимости долейте масло в бак гидросистемы",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Масло в гидромеханической передаче (ГМП)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень и при необходимости долейте масло в ГМП",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Масло в картерах главных передач ведущих мостов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень и при необходимости долейте масло в картеры главных передач",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Охлаждающая жидкость в резервный бак",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверьте уровень и при необходимости долейте охлаждающую жидкость",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Проверить и при необходимости заменить топливный фильтр тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "32",
                "name": "Стояночный тормоз",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и при необходимости отрегулируйте стояночный тормоз",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Давление воздуха в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние шин и давление воздуха в них",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте уровень и плотность электролита в АКБ, состояние клемм",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Воздушные фильтры",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте состояние фильтроэлементов I и II ступени воздухоочистителя",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Смазочные работы",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазка пальцев гидроцилиндров рабочего оборудования и управления поворотом",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "37",
                "name": "Крепление ведущих мостов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте и при необходимости подтяните гайки стремянок крепления ведущих мостов",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Карданный вал",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и при необходимости подтяните крепление фланцев карданных валов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-2 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание № 2 (каждые 500 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "40",
                "name": "Мойка самосвала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Очистить самосвал от грязи и вымыть (с защищенными чехлами электроузлами)",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Фильтр топливный обогревателя и отстой бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Промыть фильтр обогревателя топлива, слить отстой из топливного бака",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Воздушный фильтр (обслуживание)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Выполнить операции обслуживания воздушного фильтра, заменить элементы при необходимости",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Карданный вал",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить крепление карданных валов",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Крепление ГМП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить надежность крепления гидромеханической передачи",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Фильтр ГТ и ГМП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена фильтрующих элементов гидротрансформатора и линии главного давления ГМП",
                "parts": [
                    {"name": "Фильтр гидротрансформатора (ГТ)", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Фильтр ГМП", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Сварные швы рамы, подвески и платформы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить состояние сварных швов кронштейнов подвески, балки передней оси, рамы",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Крепление рычагов и тяги рулевой трапеции",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Подтянуть крепления рычагов, цилиндров поворота, тяги, клеммовые соединения",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Сварные швы цилиндров поворота",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние сварных швов кронштейнов цилиндров поворота",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Пневмогидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить давление азота в пневмогидроаккумуляторах",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Кран управления тормозных систем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить плотность прилегания ролика педали к толкателю кранов",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Тормозные накладки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить износ накладок колодок рабочих тормозных механизмов",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Ход штока цилиндра стояночного тормоза",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить и отрегулировать ход штока цилиндра стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Рукава гидравлической системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить целостность рукавов и шлангов объединенной гидросистемы",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Фильтр гидросистемы и сапун",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Заменить фильтрующие элементы в фильтре бака объединенной гидросистемы и сапун",
                "parts": [
                    {"name": "Фильтр гидравлического бака", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Сапун гидробака", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Электропровода и кабели электрооборудования",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить надежность контакта, состояние и укладку кабелей",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Аккумуляторная батарея (уровень электролита)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень электролита в АКБ и прочистить вентиляционные отверстия",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Аккумуляторная батарея (клеммы и плотность)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Подтянуть крепления наконечников, проверить плотность электролита",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Приборы освещения и световой сигнализации",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить крепление приборов освещения и световой сигнализации",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Система контроля давления в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить работоспособность телеметрической системы контроля давления",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Смазочные работы (ТО-2)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Выполнить регламентные смазочные работы самосвала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-3 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание № 3 (каждые 1000 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "63",
                "name": "Крепление агрегатов к двигателю и виброизоляторы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить крепление агрегатов к двигателю, двигателя к раме, состояние резиновых виброизоляторов",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Масло и фильтры ГМП (ТО-3)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Промыть фильтрующие элементы маслозаборника/фильтров ГМП, системы охлаждения тормозов, заменить масло в ГМП",
                "parts": [
                    {"name": "Трансмиссионное масло ГМП", "part_number": None, "brand": "CAT TO-4", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтрующий элемент ГМП", "part_number": None, "brand": "БелАЗ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "65",
                "name": "Главная передача (проба масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Взять пробу масла в главной передаче на анализ продуктов износа",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Сапун ведущего моста",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Промыть сапун ведущего моста",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Гайки главной передачи",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтянуть гайку крепления ведущей шестерни главной передачи",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Крепление подвески",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Подтянуть крепежные соединения подвески и шарниров",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Крепление тормозных систем",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Подтянуть крепежные соединения корпусов тормозных механизмов и суппорта",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Зазор тормозных дисков",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить и отрегулировать зазор между дисками в многодисковых тормозах",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Фильтр воздухозаборника кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Провести обслуживание фильтрующего элемента воздухозаборника кабины",
                "parts": [
                    {"name": "Фильтр воздухозаборника кабины", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "72",
                "name": "Крепление элементов оперения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить внешним осмотром крепление элементов оперения",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Централизованная система смазки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить работоспособность насосных элементов централизованной системы смазки",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_7555B.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_7555B.py --dry-run   -> faqat ko'rsatadi
#   python import_7555B.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
