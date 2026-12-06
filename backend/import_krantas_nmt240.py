"""
KRANTAS NMT240 og'ir karyer samosvali uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-1500, 
 TXK-2500, TXK-3000, TXK-5000, TXK-10000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: KRANTAS NMT240 Foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KRANTAS"
MODELS_LIST = ["NMT240"]
CYCLE_HOURS = 10000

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
                "item_number": "16",
                "name": "Тщательная очистка и мойка самосвала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Тщательно очистить карьерный самосвал, включая раму и компоненты. Не допускать попадания воды на генератор, электромотор-колеса, шкафы управления и блок тормозных резисторов (Из перечня доп. воздействий)",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Замена масла ДВС (Cummins) и масляных/топливных фильтров",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Техническое обслуживание ДВС Cummins: замена моторного масла, масляных и топливных фильтров (РЭ 040-0000)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "Cummins / Valvoline", "quantity": 230.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Fleetguard", "quantity": 4.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Fleetguard", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "18",
                "name": "Гидравлическая система (проверка уровня масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить уровень гидравлического масла в гидробаке по смотровым глазкам (РЭ 050-0000)",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Передние ступицы (выборочный контроль смазки подшипников)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проводить выборочный контроль смазки подшипников передних колес согласно разделу 070 (РЭ 080-0000)",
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
                "item_number": "20",
                "name": "Осмотр компонентов ДВС, воздуховодов и радиаторов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить компоненты вокруг двигателя на неисправности и утечки: впускные/выпускные трубы, воздушные фильтры, радиатор, вентилятор (РЭ 040-0000)",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Основная рама (осмотр сварных швов и металлоконструкции)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Визуально проверить основную раму на наличие повреждений, дефектов и трещин сварных соединений (РЭ 020-0000)",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Передний мост (шкворни, рулевые тяги, цилиндры поворота)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить состояние смазки и износ компонентов переднего моста: шкворни, гидроцилиндры поворота, рулевые тяги, схождение колес (РЭ 070-0000)",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Лестницы, технологические площадки и поручни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить все проходы, лестницы и поручни на наличие трещин, деформаций и ослабления креплений (РЭ 020-0020)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Тормозная система (передние и задние тормозные механизмы)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить передние тормоза на утечки и износ. Проверить правильность установки задних тормозов и колпаков ступиц (РЭ 080-0000)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Колёса и шины (затяжка гаек/шпилек, давление, датчики скорости)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить затяжку гаек и шпилек колес, давление в шинах, отсутствие утечек из ступиц, работу датчиков скорости (РЭ 150-0010)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Гидравлическая система (гидробак, фильтры, цилиндры подъема)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверить гидробак и фильтры в сборе. Проверить цилиндры подъема кузова, кронштейны и смазку приводного вала гидронасоса (РЭ 050-0000)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Картер заднего моста (смазка, носовой конус, тяги)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить правильность установки и смазку картера моста в сборе, уплотнения носового конуса, тяг и смотровой крышки (РЭ 070-0000)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Топливный бак (очистка от отстоя и влаги)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Проверить топливный бак на износ, слить отстой, удалить влагу и посторонние примеси (РЭ 020-0040)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Кабина (двери, окна, жгуты проводов, органы управления)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить кабину, трубопроводы, жгуты проводов, уплотнения дверей/окон и органы управления (РЭ 090-0000)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Система пожаротушения (функциональные испытания)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверить систему автоматического пожаротушения (ANSUL, ССПБ, REACTON) и провести функциональные испытания (Из перечня доп. воздействий)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Система контроля загрузки и взвешивания",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить систему взвешивания полезной нагрузки и провести функциональные тесты компонентов (РЭ 090-0000)",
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
                "item_number": "32",
                "name": "Замена воздушного фильтра кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Проверить и заменить фильтрующие элементы воздухопритока кабины (РЭ 090-0000)",
                "parts": [
                    {"name": "Фильтр воздушный кабины", "part_number": None, "brand": "Krantas", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "33",
                "name": "Адсорбер (сапун) гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Проверить адсорбер гидробака, очистить или заменить (РЭ 050-0000)",
                "parts": [
                    {"name": "Фильтр-сапун (адсорбер) гидробака", "part_number": None, "brand": "Krantas", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "34",
                "name": "Замена основного элемента воздушного фильтра ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Проверить воздушный фильтр двигателя и заменить основной первичный фильтрующий элемент (РЭ 040-0000)",
                "parts": [
                    {"name": "Основной фильтрующий элемент воздушного фильтра ДВС", "part_number": None, "brand": "Fleetguard", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Смазка подшипников вентиляторов охлаждения ЭМК и решеток",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Смазать подшипники охлаждающего вентилятора и электродвигателя охлаждения сетки сопротивлений (РЭ 070-0000)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Krantas", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание через каждые 1500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "36",
                "name": "Замена трансмиссионного масла в картерах электромотор-колес (GE Mining)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Контроль состояния и плановая замена трансмиссионного масла в картере колес с электроприводом (Письмо GE Mining №1111)",
                "parts": [
                    {"name": "Трансмиссионное масло мотор-колес 75W-90 / 80W-90", "part_number": None, "brand": "Mobil / Shell", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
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
        "title": "Техническое обслуживание через каждые 2500 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "37",
                "name": "Картер моста (протяжка конических подшипников и проверка качания)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Повторно проверить момент затяжки болтов конического подшипника корпуса моста. Проверить степень качания корпуса моста (РЭ 070-0000)",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Передние ступицы (выборочные испытания и замена смазки)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Провести выборочные испытания смазки передних колес и при необходимости заменить смазку подшипников (РЭ 080-0000)",
                "parts": [
                    {"name": "Смазка подшипников передних колес", "part_number": None, "brand": "Krantas", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "39",
                "name": "Рулевая колонка (проверка карданного шарнира)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Снять защитный кожух рулевой колонки под панелью приборов и проверить карданный шарнир и соединение колонки (РЭ 050-0090)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (Har 3000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "40",
                "name": "Смазка подшипника основного тягового генератора",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Смазать подшипник основного генератора в соответствии с требованиями производителя системы привода (РЭ 040-0080)",
                "parts": [
                    {"name": "Смазка тягового генератора", "part_number": None, "brand": "Krantas", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-5000 (Har 5000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-5000",
        "hour": 5000,
        "title": "Техническое обслуживание через каждые 5000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "41",
                "name": "Замена охлаждающей жидкости ДВС и фильтра охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Очистить крыльчатку вентилятора. Полная замена антифриза и фильтров системы охлаждения двигателя (РЭ 040-0000)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "Krantas / Cummins", "quantity": 450.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр системы охлаждения", "part_number": None, "brand": "Fleetguard", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "42",
                "name": "Замена гидравлического масла, очистка гидробака и замена клапана",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Полная замена гидравлического масла. Очистить приемную сетку гидробака, заменить предохранительный клапан бака (РЭ 200-0000)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Krantas", "quantity": 650.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Предохранительный клапан гидробака", "part_number": None, "brand": "Krantas", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "43",
                "name": "Передние колёса (очистка, проверка и регулировка подшипников)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.8,
                "description": "Очистить, проверить и повторно отрегулировать подшипники передних колёс (РЭ 080-0000)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-10000 (Har 10000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-10000",
        "hour": 10000,
        "title": "Техническое обслуживание через каждые 10000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "44",
                "name": "Передние колёса (замена подшипников и уплотнений)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 4.0,
                "description": "Заменить подшипники передних колёс. Установить новые подшипники, отрегулировать зазоры, установить новые уплотнительные элементы (РЭ 080-0000)",
                "parts": [
                    {"name": "Комплект подшипников передних колес", "part_number": None, "brand": "Krantas", "quantity": 2.0, "unit": "dona", "consumable_type": "other"},
                    {"name": "Комплект уплотнительных элементов ступиц", "part_number": None, "brand": "Krantas", "quantity": 2.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)