"""
Caterpillar (CAT) 16M / 16M3 avtogreyderi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, 
 TXK-2500, TXK-6000, TXK-12000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «16M- Руководство по эксплуатации и ТО» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODELS_LIST = ["16", "16M", "16M3"]
CYCLE_HOURS = 12000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "26",
                "name": "Моторное масло ДВС (отбор проб S•O•S)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Взятие проб моторного масла для планового лабораторного анализа S•O•S (РЭ стр. 220)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Износная накладка отвала (осмотр, регулировка, замена)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Осмотр, регулировка зазоров и при необходимости замена износных накладок отвала (РЭ стр. 245)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda yoki 3 oyda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 моточасов или каждые 3 месяца",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "28",
                "name": "Приводные ремни двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния ремней на предмет износа и трещин, регулировка натяжения или замена (РЭ стр. 187)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Тормозная система (проверка эффективности)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка работоспособности и эффективности рабочей и стояночной тормозных систем (РЭ стр. 191)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Охлаждающая жидкость (отбор проб уровень 1)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб охлаждающей жидкости уровня 1 для анализа (РЭ стр. 207)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Моторное масло и масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена моторного масла и масляного фильтра двигателя (РЭ стр. 220)",
                "parts": [
                    {"name": "Моторное масло Cat DEO-ULS 15W-40", "part_number": None, "brand": "Caterpillar", "quantity": 36.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "32",
                "name": "Выключатель остановки двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка работоспособности аварийного выключателя двигателя (РЭ стр. 223)",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Фильтры топливной системы (грубой и тонкой очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена первичного фильтра-водоотделителя и вторичного фильтра тонкой очистки топлива (РЭ стр. 234)",
                "parts": [
                    {"name": "Топливный фильтр грубой очистки Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Крышка наливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки заливной горловины и сетчатого фильтра топливного бака (РЭ стр. 236)",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Масло гидросистемы (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб гидравлического масла для лабораторного анализа S•O•S (РЭ стр. 243)",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Уровень масла смазочного насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла в насосе системы автоматической смазки (РЭ стр. 245)",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Сапун картера привода колесной пары (тандема)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка или замена сапуна картера привода колесной пары (РЭ стр. 254)",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Масло сдвоенного привода (тандема) — отбор проб",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб трансмиссионного масла из сдвоенного привода тандемов (РЭ стр. 256)",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Уровень масла в колесных подшипниках передних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в ступицах передних колес (РЭ стр. 261)",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Подшипники передних колес (отбор проб масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Взятие пробы масла из ступиц передних колес для анализа (РЭ стр. 262)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda yoki har yili)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 моточасов или ежегодно",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "41",
                "name": "Рама и кузов (осмотр металлоконструкции)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр несущей рамы, шарниров и элементов кузова на наличие трещин (РЭ стр. 226)",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Масляный фильтр сливной линии гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена элемента масляного фильтра сливной линии к гидробаку (РЭ стр. 246)",
                "parts": [
                    {"name": "Фильтр сливной гидробака Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Масляный фильтр контура гидроуправления рабочим оборудованием",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена масляного фильтра контура гидроуправления оборудованием (РЭ стр. 247)",
                "parts": [
                    {"name": "Фильтр пилотного контура гидросистемы Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "44",
                "name": "Конструкция защиты оператора при опрокидывании (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и проверка момента затяжки болтов конструкции ROPS кабины (РЭ стр. 251)",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Фильтр и сетки коробки передач и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масляного фильтра и очистка магнитных сеток коробки передач и дифференциала (РЭ стр. 256)",
                "parts": [
                    {"name": "Фильтр трансмиссии Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Масло коробки передач и дифференциала (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб трансмиссионного масла КПП и дифференциала для анализа S•O•S (РЭ стр. 260)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda yoki 2 yilda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 моточасов или каждые 2 года",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "47",
                "name": "Аккумуляторная батарея или кабели",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния аккумуляторных батарей и силовых кабелей, при необходимости замена (РЭ стр. 187)",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Масло привода поворотного круга отвала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла в редукторе привода поворотного круга (РЭ стр. 198)",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора круга Cat FDAO / TO-4", "part_number": None, "brand": "Caterpillar", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Охлаждающая жидкость (отбор проб уровень 2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб охлаждающей жидкости уровня 2 для глубокого лабораторного анализа (РЭ стр. 208)",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Герметичная крышка системы охлаждения (промывка/замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка или замена клапанной крышки радиатора системы охлаждения (РЭ стр. 209)",
                "parts": [
                    {"name": "Крышка радиатора Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "51",
                "name": "Виброгаситель коленвала (демпфер)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния демпфера крутильных колебаний коленчатого вала (РЭ стр. 209)",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Масло смазочного насоса системы автосмазки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масла в смазочном насосе автоматической системы смазки (РЭ стр. 243)",
                "parts": [
                    {"name": "Масло смазочного насоса", "part_number": None, "brand": "Caterpillar", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "53",
                "name": "Масло сдвоенного привода (тандемов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена масла в картерах сдвоенных приводов тандемов (РЭ стр. 254)",
                "parts": [
                    {"name": "Трансмиссионное масло тандемов Cat FDAO / TO-4", "part_number": None, "brand": "Caterpillar", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Масло коробки передач и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена трансмиссионного масла в коробке передач и дифференциале (РЭ стр. 257)",
                "parts": [
                    {"name": "Трансмиссионное масло Cat TDTO 30 (TO-4)", "part_number": None, "brand": "Caterpillar", "quantity": 115.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "55",
                "name": "Масло в колесных подшипниках передних колес",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла в ступичных подшипниках передних колес (РЭ стр. 261)",
                "parts": [
                    {"name": "Масло ступиц передних колес Cat FDAO", "part_number": None, "brand": "Caterpillar", "quantity": 8.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2500 (Har 2500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2500",
        "hour": 2500,
        "title": "Техническое обслуживание каждые 2500 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "56",
                "name": "Электронные насос-форсунки (MEUI)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Осмотр и проверка/регулировка электронных насос-форсунок двигателя (РЭ стр. 213)",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Клапанный зазор компрессионного тормоза двигателя (Jake Brake)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка зазоров поршней тормоза двигателя (РЭ стр. 219)",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Зазоры клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка и регулировка тепловых зазоров впускных и выпускных клапанов ДВС (РЭ стр. 223)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-6000 (Har 6000 motochasda yoki 3 yilda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание каждые 6000 моточасов или каждые 3 года",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "60",
                "name": "Тормозные диски",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверка толщины и состояния тормозных дисков рабочего тормоза (РЭ стр. 190)",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Присадка-удлинитель охлаждающей жидкости (Cat ELC Extender)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Добавление присадки-удлинителя антифриза Cat ELC Extender в систему охлаждения (РЭ стр. 205)",
                "parts": [
                    {"name": "Присадка Cat ELC Extender", "part_number": None, "brand": "Caterpillar", "quantity": 2.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "62",
                "name": "Масло в гидравлической системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Полная замена гидравлического масла в гидробаке и системе (РЭ стр. 240)",
                "parts": [
                    {"name": "Гидравлическое масло Cat HYDO Advanced 10", "part_number": None, "brand": "Caterpillar", "quantity": 140.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-12000 (Har 12000 motochasda yoki 6 yilda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-12000",
        "hour": 12000,
        "title": "Техническое обслуживание каждые 12 000 моточасов или каждые 6 лет",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "63",
                "name": "Охлаждающая жидкость Cat ELC (полная замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Полная замена охлаждающей жидкости Cat ELC с промывкой системы охлаждения (РЭ стр. 203)",
                "parts": [
                    {"name": "Охлаждающая жидкость Cat ELC", "part_number": None, "brand": "Caterpillar", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "64",
                "name": "Ободья колес (глубокий осмотр)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Тщательный осмотр ободьев колес, замочных и бортовых колец на наличие усталостных трещин и деформаций (РЭ стр. 249)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_cat_16m.py             -> yangi ishlarni qo'shadi
#   python import_cat_16m.py --dry-run   -> faqat ko'rsatadi
#   python import_cat_16m.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)