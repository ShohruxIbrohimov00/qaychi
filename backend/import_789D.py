"""
CAT-789D TXK reglamenti (INITIAL va RECURRING bo'lim turlari bilan) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "789D"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-Dastlabki-250",
        "hour": 250,
        "title": "Начальное техническое обслуживание после первых 250 мото/часов",
        "section_type": SectionType.INITIAL,  # <-- Dastlabki tur
        "sort_order": 1,
        "works": [
            {
                "item_number": "20",
                "name": "Клапана ДВС (Начальные 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и регулировка клапанов двигателя после первых 250 м/ч",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Болты универсального шарнира приводного вала (Начальные 250 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка болтов универсального шарнира приводного вала после первых 250 м/ч",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 Takroriy (SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 мото/часов работы",
        "section_type": SectionType.RECURRING,  # <-- Takroriy tur
        "sort_order": 2,
        "works": [
            {
                "item_number": "22",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка, замер параметров тормозной системы",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Масло ДВС (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб моторного масла ДВС",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Масло ступиц передних колёс (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ступиц передних колес",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Магнитные пробки (ступиц колёс)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка магнитных пробок ступиц колес",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Давление в шинах, высота протектора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шин",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр на наличие трещин в элементах несущих конструкций шасси",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Измерение высоты штоков в цилиндрах подвесок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Замер высоты штоков в цилиндрах подвесок",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек и их устранение",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Момент затяжки резьбовых соединений ответственных узлов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Визуальное определение радиальных перемещений реактивных тяг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и замер радиальных перемещений реактивных тяг, поперечных балок и гидроцилиндров",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "32",
                "name": "Проба (уровень 1) охлаждающей жидкости системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 1 охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Масло дифференциала и бортовых передач (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых передач",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Масло ступиц передних колёс (Отбор проб и замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Отбор проб и замена масла ступиц передних колес",
                "parts": [
                    {"name": "Масло трансмиссионное ступиц", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Масло в объединенном баке систем механизма подъема, ГТ и тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла объединенного бака систем подъема, гидротрансформатора и тормозов",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Масло системы рулевого управления (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Масло КПП (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла КПП",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Воздушный фильтр кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка воздушного фильтра кондиционера",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Осушитель воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка осушителя воздуха",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Сапун пневмо/гидроцилиндра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна пневмо/гидроцилиндра",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Бак автоматической смазки",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Заполнение бака автоматической смазки",
                "parts": [
                    {"name": "Смазка для автосмазки", "part_number": None, "brand": "CAT", "quantity": 15.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "42",
                "name": "Ремни двигателя и агрегатов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка и замена ремней",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Воздушный фильтр кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка и замена воздушного фильтра кабины",
                "parts": [
                    {"name": "Фильтр кабины воздушный", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "44",
                "name": "Канат удержания кузова самосвала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр каната удержания кузова",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла дифференциала и бортовых передач",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Шлицевое соединение карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Уровень масла насоса электропривода (механизированная лестница)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла насоса электропривода лестницы",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Фильтр моторного масла (система обновления масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра системы обновления моторного масла",
                "parts": [
                    {"name": "Фильтр системы обновления масла", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "50",
                "name": "Моторное масло и фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и фильтров ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр масляный ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "51",
                "name": "Подшипник привода вентилятора и шкив натяжения ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника привода вентилятора и шкива натяжения ремня",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "52",
                "name": "Рама автомобиля",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Элемент топливного фильтра грубой очистки (водоотделителя)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена элемента сепаратора/фильтра грубой очистки",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива (сепаратор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Фильтр грубой очистки топливной системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтра грубой очистки топливной системы",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "56",
                "name": "Вода и осадок в топливном баке",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слив воды и осадка из топливного бака",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Сапун гидросистемы механизма подъема, ГТ и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидросистемы подъема, ГТ и тормозов",
                "parts": [
                    {"name": "Сапун гидросистемы", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "58",
                "name": "Шланги и шланговые хомуты",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замена шлангов и хомутов",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Фильтр масляный (ГТ)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидротрансформатора",
                "parts": [
                    {"name": "Фильтр гидротрансформатора (ГТ)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "60",
                "name": "Фильтр масляный системы растормаживания стояночного тормоза",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "61",
                "name": "Платформа (механизированная лестница)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка узлов платформы и лестницы",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Фильтр масляный заднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра заднего моста",
                "parts": [
                    {"name": "Фильтр заднего моста", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "63",
                "name": "Вспомогательное рулевое управление",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка вспомогательного рулевого управления",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Фильтр слива из корпуса насоса рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра слива из корпуса насоса рулевого управления",
                "parts": [
                    {"name": "Фильтр слива насоса рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "65",
                "name": "Фильтр масляный гидравлической системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидравлической системы рулевого управления",
                "parts": [
                    {"name": "Фильтр масляный рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "66",
                "name": "Цилиндры подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка цилиндров подвески",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Крепление цилиндра подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр креплений цилиндров подвески",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Выходной сетчатый фильтр ГТ",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена выходного сетчатого фильтра гидротрансформатора",
                "parts": [
                    {"name": "Сетчатый фильтр ГТ", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "69",
                "name": "Сапун КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна коробки переключения передач",
                "parts": [
                    {"name": "Сапун КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "70",
                "name": "Магнитный сетчатый фильтр КПП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка магнитного сетчатого фильтра КПП",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Фильтр масляный КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра КПП",
                "parts": [
                    {"name": "Фильтр масляный КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "72",
                "name": "Влагопоглотитель воздухоосушителя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена влагопоглотителя воздухоосушителя",
                "parts": [
                    {"name": "Влагопоглотитель воздухоосушителя", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "73",
                "name": "Рама, кузовные подушки, кузов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Очистка, осмотр рамы, кузовных подушек и кузова",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Опускание вручную (механизированной лестницы)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка системы ручного опускания лестницы",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Конструкция для защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Подвеска сиденья",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Осмотр и смазка подвески сиденья",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр, проверка работы рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Шаровой палец рулевой тяги",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр шарового пальца рулевой тяги",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Рычажный механизм рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замер рычажного механизма рулевого управления",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Головка подвески (передней)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр головки передней подвески",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач (КПП)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "83",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "84",
                "name": "Зазор пальца упора дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка зазора пальца упора дифференциала",
                "parts": []
            },
            {
                "item_number": "85",
                "name": "Сапун дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сапунов дифференциала и бортовых передач",
                "parts": [
                    {"name": "Сапун бортовой передачи", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "86",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в дифференциале и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "87",
                "name": "Сапун переднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна переднего моста",
                "parts": [
                    {"name": "Сапун переднего моста", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "88",
                "name": "Масло в объединенной гидравлической системе механизма подъёма ГТ и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в объединенной гидросистеме подъема, гидротрансформатора и тормозов",
                "parts": [
                    {"name": "Гидравлическое масло объединенной системы", "part_number": None, "brand": "CAT HYDO", "quantity": 450.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "89",
                "name": "Карданный шарнир главного привода вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр карданного шарнира главного приводного вала",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "Карданный шарнир приводного вала насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр карданного шарнира приводного вала насоса",
                "parts": []
            },
            {
                "item_number": "91",
                "name": "Осевой люфт картера заднего моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Регулировка осевого люфта картера заднего моста",
                "parts": []
            },
            {
                "item_number": "92",
                "name": "Масло гидравлической системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в гидравлической системе рулевого управления",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (3000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "93",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения",
                "parts": []
            },
            {
                "item_number": "94",
                "name": "Радиатор, промежуточный охладитель и конденсатор",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка радиатора, промежуточного охладителя наддувочного воздуха и конденсатора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-4000 (4000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "95",
                "name": "Клапана ДВС, клапанная траверса, насос-форсунки",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Регулировка и замер клапанов ДВС, клапанной траверсы и насос-форсунок",
                "parts": []
            },
            {
                "item_number": "96",
                "name": "Игольчатый подшипник и крестовины карданного шарнира",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка игольчатого подшипника, крестовин главного приводного вала и вала насоса",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_789D.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_789D.py --dry-run   -> faqat ko'rsatadi
#   python import_789D.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
