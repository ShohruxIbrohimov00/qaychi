"""
LiuGong CLG855 (855) frontal yuklagichi (автопогрузчик) uchun TXK reglamentlarini
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-1500, TXK-2000, TXK-2500)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: LiuGong 855 Foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "LiuGong"
MODELS_LIST = ["CLG855"]
CYCLE_HOURS = 2500

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "25",
                "name": "Двигатель внутреннего сгорания (ДВС) — комплексное ТО",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените фильтр охлаждающей жидкости. Проверьте натяжение ремня. Замените элемент воздушного фильтра. Очистите при необходимости сменный элемент. Проверьте выхлопную трубу и воздухо-воздушный охладитель. Замените топливный фильтр грубой и тонкой очистки, топливный фильтр. Замените моторное масло и масляный фильтр. Проверьте затяжку фиксирующих болтов двигателя (РЭ стр. 129)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "LiuGong", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр грубой очистки", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Фильтр охлаждающей жидкости", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Элемент воздушного фильтра", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "26",
                "name": "Крепежные болты коробки передач",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверьте момент затяжки крепежных болтов коробки передач (РЭ стр. 129)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Уровень масла в переднем и заднем мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте уровень масла в переднем и заднем мостах (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Рабочая и стояночная тормозные системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте работу рабочего тормоза и стояночного тормоза. Проверьте и при необходимости отрегулируйте зазор стояночного тормоза (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Напряжение аккумуляторной батареи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте напряжение аккумуляторной батареи (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Рабочее оборудование, рамы и монтажные болты",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте рабочие инструменты, все находящиеся под давлением места сварки и монтажные болты передней и задней рам на наличие трещин и неплотную фиксацию (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Хладагент кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте хладагент кондиционера (РЭ стр. 130)",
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
        "title": "Техническое обслуживание каждые 500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "36",
                "name": "Плотность антифриза и крышка радиатора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте плотность антифриза и охлаждающих присадок. Проверьте герметизирующую крышку радиатора (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Выхлопная труба воздушного компрессора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте выхлопную трубу воздушного компрессора (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Сетчатый фильтр и линии топливной системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистите сетчатый фильтр топливного бака. Проверьте топливные линии и компоненты топливной системы на предмет утечки (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Протяжная работа болтов мостов, ободьев, рамы и пальцев",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверьте момент затяжки соединительных болтов между мостами и рамой, болтов ободьев колес. Затяните крепежные болты и очистите поверхность АКБ. Затяните соединительные болты между осями и рамами, проверьте шарнирные пальцы рамы (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Фильтр гидробака, сапун и уровень масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Очистите масляный фильтр бака гидравлического масла. Замените фильтр сапуна бака гидравлического масла. Проверьте уровень масла в усилителе (РЭ стр. 130)",
                "parts": [
                    {"name": "Фильтр сапуна гидробака", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "41",
                "name": "Компрессор кондиционера (ремень и проводка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверьте и при необходимости отрегулируйте/замените ремень компрессора кондиционера. Проверьте трубопровод кондиционера и жгут проводов (РЭ стр. 130)",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Смазка петель дверей, замка капота и насоса",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Проверьте смазку петли двери кабины, петли двери кабины и замка капота, а также смазку насоса для смазки (РЭ стр. 130)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "LiuGong", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание каждые 1000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "43",
                "name": "Клапанные зазоры ДВС и подшипник натяжителя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверьте подшипник натяжителя и ступицы вентилятора. Отрегулируйте зазор клапана двигателя (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Топливный бак (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Очистите топливный бак (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Давление предварительной зарядки аккумулятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте давление предварительной зарядки аккумулятора. Зарядите аккумулятор (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Фильтры гидросистемы (сливной и контура управления)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замените фильтрующий элемент обратного масляного фильтра маслобака гидравлической системы. Замените фильтрующий элемент масляного фильтра контура управления (РЭ стр. 131)",
                "parts": [
                    {"name": "Фильтроэлемент обратного фильтра гидробака", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Фильтроэлемент контура управления гидросистемы", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1500 (Har 1500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1500",
        "hour": 1500,
        "title": "Техническое обслуживание каждые 1500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "48",
                "name": "Трансмиссионное масло и фильтр трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените трансмиссионное масло / масло гидротрансформатора. Замените фильтр трансмиссионного масла (РЭ стр. 131)",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "LiuGong", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр трансмиссионного масла", "part_number": None, "brand": "LiuGong", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "49",
                "name": "Масло в редукторах переднего и заднего мостов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените редукторное масло в мостах (РЭ стр. 131)",
                "parts": [
                    {"name": "Редукторное масло мостов", "part_number": None, "brand": "LiuGong", "quantity": 36.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "50",
                "name": "Охлаждающая жидкость и шланги радиатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замените охлаждающую жидкость. Проверьте шланг радиатора (РЭ стр. 131)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "LiuGong", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Турбонагнетатель ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте состояние турбонагнетателя (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Амортизаторы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте амортизаторы (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте генератор (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Гидравлическое масло (проверка качества)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте гидравлическое масло на пригодность к дальнейшей эксплуатации (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Свободный ход рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте свободный ход рулевого управления (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Герметичность клапана и цилиндров коробки передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверьте герметичность управляющего клапана и рабочих цилиндров, измерив естественный осадок цилиндров (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Трубки и хомуты кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте охлаждающую и водную трубки кондиционера, а также хомуты на предмет повреждений (РЭ стр. 131)",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Конструкции безопасности кабины FOPS и ROPS",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте конструкции FOPS и ROPS кабины погрузчика (РЭ стр. 131)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-2500 (Har 2500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2500",
        "hour": 2500,
        "title": "Техническое обслуживание каждые 2500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "59",
                "name": "Замена охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замените охлаждающую жидкость в системе охлаждения двигателя (РЭ стр. 131)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "LiuGong", "quantity": 45.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "60",
                "name": "Замена гидравлического масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замените гидравлическое масло в гидросистеме (РЭ стр. 131)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "LiuGong", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_liugong_855.py             -> yangi ishlarni qo'shadi
#   python import_liugong_855.py --dry-run   -> faqat ko'rsatadi
#   python import_liugong_855.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)