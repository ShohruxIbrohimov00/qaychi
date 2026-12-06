"""
UzXCMG LW1200K / LW-1200KN og'ir g'ildirakli frontal yuklagichi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию Колесного погрузчика LW1200K».
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "UzXCMG"
MODELS_LIST = ["LW-1200KN", "LW1200K", "LW1200KN", "LW-1200K"]
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание (каждые 250 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "20",
                "name": "Ремень вентилятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Отрегулируйте натяжение ремня привода вентилятора",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Вентиляционная труба картера (сапун двигателя)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить вентиляционную трубу коробки коленчатого вала на отсутствие засорения и повреждений",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Жгут проводов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить целостность и надежность крепления пучка проводов двигателя",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить состояние износа барабана и колодок стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Уровень масла в переднем и заднем мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить уровень масла переднего и заднего мостов (при наличии утечки своевременно устранить)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Измерить и при необходимости добавить жидкость аккумулятора, очистить поверхность, смазать вазелином соединения",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Рама, сварные соединения и затяжка гаек обода",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверить рабочие устройства, переднюю и заднюю рамы, вспомогательную раму на наличие трещин сварных швов и ослабления болтов, натягивать гайки обода",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Замена масла ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Слить отработанное моторное масло и залить свежее масло в двигатель",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "UzXCMG / Mobil", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Воздушный фильтр двигателя (основной и безопасный элементы)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить главный фильтрующий элемент воздушного фильтра и безопасный фильтрующий элемент",
                "parts": [
                    {"name": "Главный элемент воздушного фильтра", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Безопасный элемент воздушного фильтра", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "29",
                "name": "Масляный и водяной фильтры двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить фильтрующий элемент масла двигателя и водяной фильтр системы охлаждения",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Водяной фильтр системы охлаждения", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Комплект топливных фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить фильтрующий элемент водомаслоотделителя, фильтрующий элемент предварительной очистки, а также двухступенчатый фильтр тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр-водомаслоотделитель", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр предварительной очистки", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание (каждые 500 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "32",
                "name": "Сапуны ведущего моста и КПП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить вентиляционные отверстия (сапуны) ведущего моста и КПП от пыли и грязи",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Фильтр охлаждающего масла моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтр охлаждающего масла моста",
                "parts": [
                    {"name": "Фильтр охлаждающего масла моста", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтрующий элемент коробки передач (КПП)",
                "parts": [
                    {"name": "Фильтр коробки передач (КПП)", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Всасывающий фильтр гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить всасывающий фильтр гидравлического бака",
                "parts": [
                    {"name": "Всасывающий фильтр гидробака", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание (каждые 1000 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "37",
                "name": "Коленчатый вал двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить коленчатый вал двигателя на отсутствие люфтов и биения",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Трубопроводы системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить трубопровод и шланги охлаждения двигателя на герметичность",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Вентиляционная труба ДВС (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить и промыть вентиляционную трубу картерных газов двигателя",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в коробке переключения передач (КПП)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "UzXCMG / Mobil", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "41",
                "name": "Масло дифференциала мостов и бортовых редукторов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Заменить масла дифференциала ведущего моста и бортового редуктора, заменить охлаждающее масло моста",
                "parts": [
                    {"name": "Трансмиссионное масло мостов и бортовых редукторов", "part_number": None, "brand": "UzXCMG / Mobil", "quantity": 200.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Масло гидросистемы, фильтр и сапун заправки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Заменить рабочее масло гидравлической системы и одновременно заменить фильтр и воздушный фильтр заправки (сапун)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "UzXCMG / Mobil", "quantity": 450.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидравлический сливной", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Воздушный фильтр заправки (сапун гидробака)", "part_number": None, "brand": "UzXCMG", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание (каждые 2000 моточасов)",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "44",
                "name": "ДВС (комплексная проверка и обслуживание)",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.5,
                "description": "Провести проверку и техническое обслуживание двигателя в соответствии с инструкцией по эксплуатации двигателя",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Гидротрансформатор и коробка передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.0,
                "description": "Провести диагностику и ревизию гидротрансформатора и коробки передач",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Мосты, дифференциалы и редукторы обода",
                "work_type": WorkType.CHECK,
                "norm_hours": 3.5,
                "description": "Разобрать и проверить передний и задний мосты, дифференциал, редуктор обода",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Поворотное устройство (регулировка угла поворота)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 2.0,
                "description": "Проводить проверку поворотного устройства разборкой и корректировать угол поворота",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Рабочие цилиндры и многоходовой распределительный клапан",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.8,
                "description": "С помощью естественного объема снижения рабочего цилиндра, проверить многоходовой клапан и герметичность рабочего цилиндра и измерить рабочее давление в системе. Проверить распределительный клапан разборкой при необходимости",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Рама, рабочее устройство и крепежные элементы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверить рабочее устройство, сварочные швы на всех местах рамы и состояние укрепления болтов и гаек",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Сварочные швы и места усилия обода колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверить сварочный шов и места усилия обода и корректировать его деформацию",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_xcmg_lw1200.py             -> yangi ishlarni qo'shadi
#   python import_xcmg_lw1200.py --dry-run   -> faqat ko'rsatadi
#   python import_xcmg_lw1200.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)