"""
Caterpillar (CAT) 12G avtogreyderi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, TXK-3000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию Автогрейдера 12 G» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODELS_LIST = ["12G", "12 G"]
CYCLE_HOURS = 3000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "20",
                "name": "Система охлаждения (дополнительное введение присадки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Дополнительное введение антикоррозионной присадки в систему охлаждения (РЭ стр. 137)",
                "parts": [
                    {"name": "Присадка системы охлаждения Cat Conditioner", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Гидроцилиндр смещения центра рамы (смазка шарниров)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарнирных соединений гидроцилиндра смещения центра рамы (РЭ стр. 138)",
                "parts": [
                    {"name": "Пластичная смазка Cat Ultra 5Moly", "part_number": None, "brand": "Caterpillar", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "22",
                "name": "Гидроцилиндры подъема отвала (смазка шарниров)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарнирных соединений гидроцилиндров подъема отвала (РЭ стр. 138)",
                "parts": [
                    {"name": "Пластичная смазка Cat Ultra 5Moly", "part_number": None, "brand": "Caterpillar", "quantity": 0.4, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "23",
                "name": "Моторное масло и масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена моторного масла и масляного фильтра двигателя, отбор проб S•O•S (РЭ стр. 136)",
                "parts": [
                    {"name": "Моторное масло ДВС Cat DEO 15W-40", "part_number": None, "brand": "Caterpillar", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "24",
                "name": "Картеры сдвоенного привода (тандемов) — проверка",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка уровня масла в картерах сдвоенного привода тандемов (РЭ стр. 139)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Картер КПП и дифференциала (уровень масла, отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка уровня масла в коробке передач и дифференциале, отбор проб S•O•S (РЭ стр. 139)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Тормозная система (проверка эффективности)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка работоспособности и эффективности рабочей тормозной системы (РЭ стр. 140)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Давление в шинах (проверка и корректировка)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка и корректировка давления воздуха в шинах (РЭ стр. 135)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Элементы несущих конструкций шасси (выявление трещин)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и выявление трещин в элементах несущих конструкций шасси (Перечень дополн. воздействий)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Приводные ремни вентилятора и генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния и регулировка натяжения приводных ремней (РЭ стр. 141)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек и устранение повреждений шлангов и рукавов (Перечень дополн. воздействий)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Момент затяжки резьбовых соединений ответственных узлов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов и агрегатов (Перечень дополн. воздействий)",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Осушитель воздуха пневмосистемы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка работоспособности осушителя воздуха пневматической системы (РЭ стр. 144)",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Шарнирные соединения тяг, балок и гидроцилиндров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Визуальное определение и замер радиальных перемещений реактивных тяг, поперечных балок и гидроцилиндров (Перечень дополн. воздействий)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "35",
                "name": "Масляные и сетчатые фильтры КПП и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масляного фильтра и промывка сетчатых фильтров коробки передач и дифференциала (РЭ стр. 146)",
                "parts": [
                    {"name": "Фильтр трансмиссии Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Масляный фильтр гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена масляного фильтра гидравлической системы (РЭ стр. 148)",
                "parts": [
                    {"name": "Фильтр гидравлический Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "37",
                "name": "Рама автогрейдера (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка от грязи и детальный осмотр рамы автогрейдера",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Фильтры топливной системы (тонкой и грубой очистки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена элементов топливных фильтров и очистка водоотделителя (РЭ стр. 149)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр грубой очистки/водоотделитель", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "39",
                "name": "Колпачок и сетчатый фильтр заливной горловины топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка колпачка и сетчатого фильтра заливной горловины бака (РЭ стр. 150)",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и промывка сапуна вентиляции картера ДВС (РЭ стр. 151)",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Приводной вал гидронасоса (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров приводного вала гидравлического насоса (РЭ стр. 152)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Caterpillar", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Подшипники осей передних колес (проверка уровня масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в ступицах передних колес (РЭ стр. 152)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "43",
                "name": "Масло коробки передач и дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена трансмиссионного масла в коробке передач и дифференциале (РЭ стр. 153)",
                "parts": [
                    {"name": "Трансмиссионное масло Cat TDTO 30 (TO-4)", "part_number": None, "brand": "Caterpillar", "quantity": 65.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "44",
                "name": "Патрон осушителя воздуха (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена влагопоглощающего патрона осушителя воздуха пневмосистемы (РЭ стр. 155)",
                "parts": [
                    {"name": "Картридж осушителя воздуха Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Конструкция защиты оператора при опрокидывании (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и проверка момента затяжки болтов конструкции ROPS кабины (РЭ стр. 154)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "46",
                "name": "Масло в гидравлической системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Полная замена гидравлического масла в гидробаке и системе (РЭ стр. 156)",
                "parts": [
                    {"name": "Гидравлическое масло Cat HYDO Advanced 10", "part_number": None, "brand": "Caterpillar", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Масло в картере сдвоенного привода (тандемов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена трансмиссионного масла в картерах сдвоенного привода тандемов (РЭ стр. 157)",
                "parts": [
                    {"name": "Трансмиссионное масло тандемов Cat FDAO / TO-4", "part_number": None, "brand": "Caterpillar", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "48",
                "name": "Масло в картере привода поворотного круга",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масла в редукторе привода поворотного круга отвала (РЭ стр. 158)",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора круга Cat FDAO", "part_number": None, "brand": "Caterpillar", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Тепловые зазоры клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка и регулировка тепловых зазоров впускных и выпускных клапанов ДВС (РЭ стр. 159)",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Вращатели клапанов двигателя (ротаторы)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка технического состояния и вращения ротаторов клапанов ДВС (РЭ стр. 159)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-3000 (Har 3000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 моточасов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "51",
                "name": "Охлаждающая жидкость системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Полная замена охлаждающей жидкости (антифриза) в системе охлаждения (РЭ стр. 160)",
                "parts": [
                    {"name": "Охлаждающая жидкость Cat ELC / Антифриз", "part_number": None, "brand": "Caterpillar", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_cat_12g.py             -> yangi ishlarni qo'shadi
#   python import_cat_12g.py --dry-run   -> faqat ko'rsatadi
#   python import_cat_12g.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)