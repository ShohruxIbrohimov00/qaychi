"""
LiuGong GLG 888 frontal yuklagichi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, TXK-6000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Руководство по эксплуатации и техническому обслуживанию фронтального погрузчика «LiuGong GLG 888»» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "LiuGong"
MODELS_LIST = ["GLG 888", "GLG888", "888"]
CYCLE_HOURS = 6000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Стопорные болты ободьев колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте момент затяжки стопорных болтов ободьев колес (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Болты крепления коробки передач и двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте момент затяжки болтов крепления коробки передач и двигателя (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Навесное оборудование, передняя и задняя рамы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте навесное оборудование, переднюю и заднюю рамы на наличие трещин и ослабленных креплений (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Уровень масла в переднем и заднем мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте уровень масла в переднем и заднем мостах (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Система воздухозабора двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте систему воздухозабора двигателя на герметичность (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Моторное масло и масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените моторное масло и масляный фильтр двигателя (РЭ стр. 2-2)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "LiuGong", "quantity": 38.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Фильтр охлаждающей жидкости двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замените фильтр охлаждающей жидкости двигателя (РЭ стр. 2-2)",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости (фильтр системы охлаждения)", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "8",
                "name": "Ремень вентилятора и компрессора кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте натяжение и исправность ремня двигателя и ремней компрессора кондиционера (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Хладагент в ресивере кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Необходимо проверить уровень хладагента в ресивере кондиционера (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Сетчатые фильтры рециркуляции и подачи свежего воздуха кабины",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистите сетчатый фильтр системы рециркуляции и сетчатый фильтр подачи свежего воздуха в кабину (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Рабочий и стояночный тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте системы рабочего и стояночного тормозов (РЭ стр. 2-2)",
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
        "title": "Техническое обслуживание через каждые 500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "1",
                "name": "Плотность антифриза и охлаждающих присадок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте плотность антифриза и охлаждающих присадок (РЭ стр. 2-2)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Топливный фильтр грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замените фильтр грубой очистки топлива (РЭ стр. 2-2)",
                "parts": [
                    {"name": "Топливный фильтр грубой очистки", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Топливные фильтры грубой и тонкой очистки на двигателе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замените фильтры грубой и тонкой очистке на двигателе (РЭ стр. 2-2)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки ДВС", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Соединительные болты мостов и рам",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Затяните соединительные болты переднего и заднего мостов, а также передней и задней рам. Проверьте надежность затяжки болтов шарнирного соединения рамы (РЭ стр. 2-2)",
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
        "title": "Техническое обслуживание через каждые 1000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "1",
                "name": "Тепловые зазоры клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Отрегулируйте зазор клапанов двигателя (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Подшипник натяжителя двигателя и корпус вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте подшипник натяжителя на двигателе и корпус вала вентилятора (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Трансмиссионное масло и фильтр КПП (с промывкой сетчатого фильтра)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замените трансмиссионное масло, фильтр трансмиссионного масла и очистите фильтр в нижней части коробки передач (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "LiuGong", "quantity": 55.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр трансмиссии", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масло в переднем и заднем мостах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замените масла переднего и заднего моста (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "LiuGong", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Патрон обратного масляного фильтра гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замените патрон обратного масляного фильтра гидравлической системы (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Гидравлический фильтр (обратный)", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "6",
                "name": "Фильтр контура управления гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замените фильтр контура управление гидравлической системы (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Фильтр контура управления гидросистемы", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Топливный бак (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Очистите топливный бак от отложений и осадка (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Крепления аккумуляторной батареи",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Затяните все стопорные винты и очистите поверхность аккумуляторной батареи (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Сетчатый фильтр подачи свежего воздуха кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замените сетчатый фильтр подачи свежего воздуха кондиционера (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Фильтр свежего воздуха кондиционера", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 2000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "1",
                "name": "Охлаждающая жидкость и фильтр системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените охлаждающую жидкость и фильтр охлаждающей жидкости системы охлаждения (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "LiuGong", "quantity": 60.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр системы охлаждения", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Гидравлическое масло и очистка гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замените гидравлическое масло, очистите бак гидравлического масла и проверьте шланг всасывания масла (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "LiuGong", "quantity": 280.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Системы основного и стояночного тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверьте системы основного и стояночного тормозов (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Управляющий клапан и рабочий цилиндр",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте герметичность управляющего клапана и рабочего цилиндра (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Трубки хладагента и водяные шланги кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте трубку хладагента и водяной шланг кондиционера на предмет трещин, износа или масла; проверьте надежность подключения соединений и зажимов (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Сетчатый фильтр рециркуляции воздуха в кабине",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замените сетчатый фильтр системы рециркуляции воздуха в кабине (РЭ стр. 2-3)",
                "parts": [
                    {"name": "Фильтр рециркуляции воздуха кабины", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Свободный ход рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте свободный ход рулевого управления (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Давление начальной зарядки азотом гидроаккумулятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте давление начальной зарядки азотом гидроаккумулятора (РЭ стр. 2-3)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-6000 (Har 6000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание через каждые 6000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "1",
                "name": "Амортизатор шкива коленчатого вала двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте амортизатор шкива коленчатого вала двигателя, при необходимости замените (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Форсунки двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 2.0,
                "description": "Очистите, отремонтируйте или замените форсунки двигателя (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Топливный насос (ТНВД)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 2.5,
                "description": "Очистите и откалибруйте топливный насос (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Ступица вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверьте ступицу вентилятора, при необходимости отремонтируйте или замените (РЭ стр. 2-3)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Турбокомпрессор",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Осмотрите и отремонтируйте турбокомпрессор (РЭ стр. 2-3)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_liugong_glg888.py             -> yangi ishlarni qo'shadi
#   python import_liugong_glg888.py --dry-run   -> faqat ko'rsatadi
#   python import_liugong_glg888.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)