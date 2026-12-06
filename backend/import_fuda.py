"""
FUDA FDM778T-32 vilkali yuklagichi (вилочный погрузчик) uchun TXK reglamentlarini
(250 m/soatdan yuqori: TXK-300, TXK-600, TXK-1200, TXK-1800)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: FUDA FDM778T-32 foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "FUDA"
MODELS_LIST = ["FDM778T-32"]
CYCLE_HOURS = 1800

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-300 (Har 300 motochasda / 1 oyda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-300",
        "hour": 300,
        "title": "Техническое обслуживание через 1 месяц (каждые 300 часов работы)",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "22",
                "name": "Крепёжные болты КПП, двигателя, рамы и сварные швы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверьте момент затяжки крепёжных болтов коробки передач и двигателя. Осмотрите рабочее оборудование, переднюю и заднюю рамы, а также все несущие сварные швы и крепёжные болты на наличие трещин и ослабления креплений (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Уровень масла в мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте уровень масла в переднем и заднем мостах (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Индикатор воздушного фильтра двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Визуально осмотрите индикатор необходимости замены воздушного фильтра двигателя. Если жёлтый поршень на индикаторе поднимается в красную зону, воздушный фильтр следует очистить или заменить (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Система впуска двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотрите систему впуска двигателя на герметичность и повреждения (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Моторное масло и масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замените моторное масло и масляный фильтр двигателя (РЭ стр. 48)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "FUDA", "quantity": 22.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "27",
                "name": "Охлаждающая жидкость двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замените охлаждающую жидкость двигателя (РЭ стр. 48)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "FUDA", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Приводные ремни двигателя и компрессора кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте натяжение и наличие повреждений приводного ремня двигателя и ремня компрессора кондиционера (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Фильтрующий элемент обратного фильтра гидросистемы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистите фильтрующий элемент обратного фильтра гидравлической системы. В дальнейшем заменяйте его каждые 1200 часов работы (РЭ стр. 48)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-600 (Har 600 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-600",
        "hour": 600,
        "title": "Техническое обслуживание (каждые 600 часов работы)",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "30",
                "name": "Топливные фильтры и очистка радиатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Проверьте концентрацию антифриза и присадки в охлаждающей жидкости. Замените предварительный топливный фильтр, а также топливные фильтры грубой и тонкой очистки. Удалите загрязнения с поверхности бака для воды и радиатора (РЭ стр. 48)",
                "parts": [
                    {"name": "Предварительный топливный фильтр", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр грубой очистки", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Болты соединения переднего и заднего мостов с рамой",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Затяните болты, соединяющие передний и задний мосты с рамой (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Крепёжные болты штифтов шарниров рамы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте, не ослаблены ли крепёжные болты штифтов шарниров рамы (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Конструктивные элементы, крышка двигателя и кабина",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотрите конструктивные элементы, крышку двигателя, кабину и т. д. на наличие трещин (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Трансмиссионная жидкость и фильтр трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замените трансмиссионную жидкость и фильтр трансмиссии (РЭ стр. 48)",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "FUDA", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр трансмиссии", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Шарнирные точки смазки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверьте износ каждой шарнирной точки и убедитесь, что отверстия для заполнения смазкой не заблокированы (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте, соответствует ли давление в шинах норме (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Главный тормозной цилиндр, усилитель и тормозная жидкость",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Очистите главный тормозной цилиндр, проведите техническое обслуживание усилителя тормозов и замените тормозную жидкость (РЭ стр. 48)",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "FUDA", "quantity": 3.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "38",
                "name": "Тормозные диски и тормозные колодки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотрите тормозные диски и тормозные колодки на предмет износа (РЭ стр. 48)",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Рулевой механизм и давление в гидросистеме управления",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Добавьте смазку в рулевой механизм и проверьте давление в системе рулевого управления (РЭ стр. 48)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "FUDA", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1200 (Har 1200 motochasda / 6 oyda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1200",
        "hour": 1200,
        "title": "Техническое обслуживание каждые 6 месяцев (через каждые 1200 часов работы)",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "40",
                "name": "Клапанные зазоры двигателя и подшипник натяжителя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Отрегулируйте зазоры клапанов двигателя. Осмотрите подшипник натяжителя двигателя и корпус вентилятора (РЭ стр. 49)",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Масло в редукторе ведущего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замените масло в редукторе ведущего моста (РЭ стр. 49)",
                "parts": [
                    {"name": "Трансмиссионное масло моста", "part_number": None, "brand": "FUDA", "quantity": 32.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Гидравлический бак, замена гидравлического масла и фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Очистите гидравлический бак. Замените гидравлическое масло и фильтр (РЭ стр. 49)",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "FUDA", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр гидравлический", "part_number": None, "brand": "FUDA", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Топливный бак (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Очистите топливный бак от отложений и осадка (РЭ стр. 49)",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Крепление и очистка аккумуляторной батареи",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Затяните все болты крепления аккумуляторной батареи и очистите её верхнюю часть (РЭ стр. 49)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1800 (Har 1800 motochasda / 1 yilda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1800",
        "hour": 1800,
        "title": "Техническое обслуживание через каждые 1800 часов работы или 1 раз в год",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "45",
                "name": "Амортизационные подушки и промывка системы охлаждения",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Осмотрите амортизационные подушки двигателя. Очистите систему охлаждения и замените охлаждающую жидкость. Если наработка двигателя меньше установленного значения, заменяйте охлаждающую жидкость не реже одного раза в два года (РЭ стр. 49)",
                "parts": [
                    {"name": "Охлаждающая жидкость (Антифриз)", "part_number": None, "brand": "FUDA", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Тормозные механизмы, фрикционные накладки и гидроцилиндры",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.8,
                "description": "Проверьте работу рабочей тормозной системы и стояночного тормоза. При необходимости разберите тормозной механизм и проверьте износ фрикционных накладок. Проверьте герметичность распределительного клапана и рабочего цилиндра, измерив количество естественных утечек масла в цилиндре (РЭ стр. 49-50)",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Рулевое управление (проверка плавности работы)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверьте плавность работы рулевого управления (РЭ стр. 50)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_fuda.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_fuda.py --dry-run   -> faqat ko'rsatadi
#   python import_fuda.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)