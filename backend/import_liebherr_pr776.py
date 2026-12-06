"""
LIEBHERR PR 776 гусеничный бульдозер uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию Гусеничного бульдозера LIEBHERR PR 776» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "LIEBHERR"
MODELS_LIST = ["PR 776", "PR776"]
CYCLE_HOURS = 2000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масло привода поворотного круга (начальная замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла привода поворотного круга (при первой замене) (РЭ стр. 198)",
                "parts": [
                    {"name": "Трансмиссионное масло поворотного круга", "part_number": None, "brand": "Liebherr", "quantity": 12.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Моторное масло ДВС (отбор проб S•O•S)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор пробы масла ДВС перед заменой и отправка ее на анализ в сервисный отдел (РЭ стр. 220)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Износная накладка отвала",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Осмотр, регулировка и замена износных накладок отвала (РЭ стр. 245)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda yoki har 3 oyda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "4",
                "name": "Приводные ремни ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка и замена приводных ремней двигателя (РЭ стр. 187)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка тормозной системы на исправность и герметичность (РЭ стр. 191)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Охлаждающая жидкость (отбор проб уровень 1)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор пробы (уровень 1) охлаждающей жидкости системы охлаждения для анализа (РЭ стр. 207)",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Моторное масло и масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена моторного масла и масляного фильтра двигателя Liebherr (РЭ стр. 220)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "Liebherr", "quantity": 85.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС Liebherr", "part_number": None, "brand": "Liebherr", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "8",
                "name": "Выключатель двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка работоспособности аварийного выключателя двигателя (РЭ стр. 223)",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Топливный фильтр (тонкой очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена топливного фильтра тонкой очистки (РЭ стр. 234)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Liebherr", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "10",
                "name": "Крышка наливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки наливной горловины и сетчатого фильтра топливного бака (РЭ стр. 236)",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Масло из гидросистемы (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб гидравлического масла для лабораторного анализа S•O•S (РЭ стр. 243)",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Уровень масла смазочного насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла насоса централизованной смазки (РЭ стр. 245)",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Сапун картера привода колесной пары",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка или замена сапуна картера привода колесной пары (РЭ стр. 254)",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Масло сдвоенного привода — отбор проб",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб масла из сдвоенного привода (РЭ стр. 256)",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Уровень масла в колесном подшипнике (передние колеса)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в ступичных подшипниках передних колес (РЭ стр. 261)",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Подшипники переднего колеса (взятие пробы масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Взятие пробы масла подшипников переднего колеса для анализа (РЭ стр. 262)",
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
        "title": "Техническое обслуживание через каждые 1000 моточасов или ежегодно",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "17",
                "name": "Рама и кузов (осмотр конструкции)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр несущей рамы и элементов конструкции на наличие трещин (РЭ стр. 226)",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Масляный фильтр сливной линии к гидробаку",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена масляного фильтра сливной линии к гидробаку (РЭ стр. 246)",
                "parts": [
                    {"name": "Фильтр сливной гидробака Liebherr", "part_number": None, "brand": "Liebherr", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "19",
                "name": "Масляный фильтр контура гидроуправления оборудованием",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена масляного фильтра контура гидроуправления рабочим оборудованием (РЭ стр. 247)",
                "parts": [
                    {"name": "Фильтр гидроуправления Liebherr", "part_number": None, "brand": "Liebherr", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Конструкция защиты оператора (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и проверка момента затяжки болтов конструкции защиты при опрокидывании ROPS (РЭ стр. 251)",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Фильтр и сетки коробки передач и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масляного фильтра и очистка магнитных сеток КПП и дифференциала (РЭ стр. 256)",
                "parts": [
                    {"name": "Фильтр трансмиссии Liebherr", "part_number": None, "brand": "Liebherr", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Масла из коробки передач и дифференциала (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб трансмиссионного масла КПП и дифференциала для анализа S•O•S (РЭ стр. 260)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda yoki har 2 yilda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов или каждые 2 года",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "23",
                "name": "Аккумуляторная батарея или кабели",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния аккумуляторных батарей и силовых кабелей, при необходимости замена (РЭ стр. 187)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Масло привода поворотного круга (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Полная замена масла в редукторе привода поворотного круга (РЭ стр. 198)",
                "parts": [
                    {"name": "Трансмиссионное масло поворотного круга", "part_number": None, "brand": "Liebherr", "quantity": 12.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "25",
                "name": "Охлаждающая жидкость системы охлаждения (отбор проб уровень 2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб охлаждающей жидкости уровня 2 для глубокого лабораторного анализа (РЭ стр. 208)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка и замена клапанной крышки радиатора системы охлаждения (РЭ стр. 209)",
                "parts": [
                    {"name": "Крышка расширительного бачка / радиатора", "part_number": None, "brand": "Liebherr", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "27",
                "name": "Виброгаситель коленвала (демпфер)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния демпфера крутильных колебаний коленвала (РЭ стр. 209)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Масло смазочного насоса",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масла в насосе системы централизованной смазки (РЭ стр. 243)",
                "parts": [
                    {"name": "Масло насоса автосмазки", "part_number": None, "brand": "Liebherr", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Масло сдвоенного привода (тандемов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена масла в картерах сдвоенного привода ходовой части (РЭ стр. 254)",
                "parts": [
                    {"name": "Трансмиссионное масло ходовой части", "part_number": None, "brand": "Liebherr", "quantity": 90.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "30",
                "name": "Масло коробки передач и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена трансмиссионного масла в коробке передач и дифференциале (РЭ стр. 257)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП и дифференциала", "part_number": None, "brand": "Liebherr", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "31",
                "name": "Масло в колесном подшипнике (передние колеса)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла в ступичных подшипниках передних колес (РЭ стр. 261)",
                "parts": [
                    {"name": "Трансмиссионное масло ступиц", "part_number": None, "brand": "Liebherr", "quantity": 8.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_liebherr_pr776.py             -> yangi ishlarni qo'shadi
#   python import_liebherr_pr776.py --dry-run   -> faqat ko'rsatadi
#   python import_liebherr_pr776.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)