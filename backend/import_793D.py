"""
CAT-793D TXK reglamenti (faqat moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "793D"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki ishlar / Boshlang'ich davr
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-Dastlabki",
        "hour": 500,
        "title": "После первых 500 мото/часов работы (для новых и обновленных гидросистем)",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "41",
                "name": "Проба (уровень 2) охлаждающей жидкости системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 2 охлаждающей жидкости системы охлаждения",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (250 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 мото/часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "23",
                "name": "Болты универсального шарнира проводного вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка болтов универсального шарнира проводного вала",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Зазор клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и регулировка зазора клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Вращатели клапанов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр вращателей клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Топливный насос-форсунка",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Осмотр и регулировка топливного насоса-форсунки",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Фильтр воздухопроводов (маслоотделитель)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слив конденсата/продуктов из фильтра воздухопроводов (маслоотделителя)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Масло ДВС (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб масла двигателя внутреннего сгорания",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Моторное масло и фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена моторного масла и масляного фильтра двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр масляный двигателя", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Фильтр моторного масла (система обновления масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра моторного масла системы обновления масла",
                "parts": [
                    {"name": "Фильтр системы обновления масла", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка и замер параметров тормозной системы",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Уровень масла ступиц передних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в ступицах передних колес",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Магнитные пробки (ступиц колес)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка магнитных пробок ступиц колес на наличие металлических частиц",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Давление в шинах, высота протектора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шин",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр и выявление трещин в элементах несущих конструкций шасси",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Измерение высоты штоков в цилиндрах подвесок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Замер высоты штоков в цилиндрах подвесок",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление и устранение утечек в гидравлических и пневматических рукавах",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Момент затяжки резьбовых соединений ответственных узлов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Визуальное определение радиальных перемещений реактивных тяг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и замер радиальных перемещений реактивных тяг, поперечных балок и гидроцилиндров",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Шарниры всех подвесок, пальцы рулевой тяги и цилиндров",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.7,
                "description": "Проверка, принудительная смазка всех точек, протяжка. Произвести замеры люфта подшипникового узла индикатором, результаты внести в журнал",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT Multipurpose", "quantity": 2.5, "unit": "kg", "consumable_type": "oil"}
                ]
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
                "item_number": "42",
                "name": "Проба (уровень 1) охлаждающей жидкости системы охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 1 охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Масло дифференциалов и бортовых передач (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциалов и бортовых передач",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Масло в объединенном баке гидросистем подъема кузова и тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла объединенного бака гидросистем механизма подъема кузова и тормозов",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Масло системы рулевого управления (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Масло гидротрансформатора КПП (Отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидротрансформатора КПП",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Воздушный фильтр кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка воздушного фильтра кондиционера",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Осушитель воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка осушителя воздуха",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Сапун пневмо/гидроцилиндра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна пневмо/гидроцилиндра",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Бак автоматической смазки",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Заполнение бака автоматической централизованной системы смазки",
                "parts": [
                    {"name": "Смазка для автосмазки", "part_number": None, "brand": "CAT", "quantity": 15.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Ремни двигателя и агрегатов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка и замена ремней при необходимости",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Гидроаккумулятор тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка гидроаккумулятора тормозной системы",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Фильтр масляный системы охлаждения тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра системы охлаждения тормозов",
                "parts": [
                    {"name": "Фильтр охлаждения тормозов", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Воздушный фильтр кабины",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Очистка и замена воздушного фильтра кабины",
                "parts": [
                    {"name": "Фильтр кабины воздушный", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Канат удержания кузова самосвала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр удерживающего каната кузова",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла дифференциала и бортовых передач",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Шлицевое соединение карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "58",
                "name": "Уровень масла насоса электропривода (механизированная лестница)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла насоса электропривода лестницы",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Рама автомобиля",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Масло ступиц передних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Отбор проб, проверка уровня, осмотр масла ступиц передних колес",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Элемент топливного фильтра грубой очистки (водоотделителя)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена элемента топливного фильтра грубой очистки (водоотделителя)",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива (Сепаратор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "63",
                "name": "Фильтр грубой очистки топливной системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка элементов фильтра грубой очистки топлива",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "65",
                "name": "Вода и осадок в топливном баке",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слив воды и осадка из топливного бака",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Сапун гидравлической системы подъема и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидравлической системы подъема и тормозов",
                "parts": [
                    {"name": "Сапун гидросистемы", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "67",
                "name": "Шланги и шланговые хомуты",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замена поврежденных шлангов и хомутов",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Фильтр масляный (рулевое управление, вентилятор гидросистемы)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления и вентилятора гидросистемы",
                "parts": [
                    {"name": "Фильтр гидросистемы рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "69",
                "name": "Фильтр масляный системы растормаживания стояночного тормоза",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "70",
                "name": "Платформа (механизированная лестница)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка механизма платформы и лестницы",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Фильтр масляный заднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра заднего моста",
                "parts": [
                    {"name": "Фильтр заднего моста", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "72",
                "name": "Вспомогательное рулевое управление",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка работы вспомогательного рулевого управления",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Фильтр масляный гидравлической системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидросистемы рулевого управления",
                "parts": [
                    {"name": "Фильтр масляный рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "74",
                "name": "Цилиндры подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния цилиндров подвески",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Крепление цилиндра подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр креплений цилиндров подвески",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Фильтр масляный гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидротрансформатора",
                "parts": [
                    {"name": "Фильтр гидротрансформатора", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "77",
                "name": "Выходной сетчатый фильтр гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена выходного сетчатого фильтра гидротрансформатора",
                "parts": [
                    {"name": "Сетчатый фильтр гидротрансформатора", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "78",
                "name": "Сапун маслосборника гидротрансформатора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна маслосборника гидротрансформатора",
                "parts": [
                    {"name": "Сапун маслосборника ГТ", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "79",
                "name": "Магнитный сетчатый фильтр КПП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка магнитного сетчатого фильтра коробки передач",
                "parts": []
            },
            {
                "item_number": "80",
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
                "item_number": "81",
                "name": "Влагопоглотитель воздухоосушителя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена влагопоглотителя воздухоосушителя",
                "parts": [
                    {"name": "Влагопоглотитель осушителя", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "82",
                "name": "Рама, кузовные подушки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Очистка, осмотр рамы и кузовных подушек",
                "parts": []
            },
            {
                "item_number": "83",
                "name": "Опускание вручную (механизированной лестницы)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка системы ручного опускания лестницы",
                "parts": []
            },
            {
                "item_number": "84",
                "name": "Конструкция для защиты при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "85",
                "name": "Подвеска сиденья",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Осмотр и смазка подвески сиденья водителя",
                "parts": []
            },
            {
                "item_number": "86",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр и проверка работоспособности рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Шаровой палец рулевой тяги",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр шарового пальца рулевой тяги",
                "parts": []
            },
            {
                "item_number": "88",
                "name": "Рычажный механизм рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замер зазоров рычажного механизма рулевого управления",
                "parts": []
            },
            {
                "item_number": "89",
                "name": "Головка подвески (передней)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр передней головки подвески",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "Масло в гидротрансформаторе и КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в гидротрансформаторе и коробке переключения передач",
                "parts": [
                    {"name": "Трансмиссионное масло ГТ и КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 180.0, "unit": "litr", "consumable_type": "oil"}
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
                "item_number": "92",
                "name": "Фильтр воздухопроводов (маслоотделитель)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра воздухопроводов (маслоотделителя)",
                "parts": [
                    {"name": "Маслоотделитель воздухопровода", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "93",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна топливного бака",
                "parts": [
                    {"name": "Сапун топливного бака", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "94",
                "name": "Зазор пальца упора дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка зазора пальца упора дифференциала",
                "parts": []
            },
            {
                "item_number": "95",
                "name": "Сапун дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сапунов дифференциала и бортовых передач",
                "parts": [
                    {"name": "Сапун бортовой передачи", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "96",
                "name": "Масло дифференциала и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в дифференциале и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "97",
                "name": "Сапун переднего моста",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна переднего моста",
                "parts": [
                    {"name": "Сапун переднего моста", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "98",
                "name": "Масло в объединенном баке гидросистем механизма подъёма и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в объединенном баке гидросистем подъема кузова и тормозов",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 400.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "99",
                "name": "Карданный шарнир главного привода вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр карданного шарнира главного приводного вала",
                "parts": []
            },
            {
                "item_number": "100",
                "name": "Карданный шарнир приводного вала насоса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр карданного шарнира приводного вала насоса",
                "parts": []
            },
            {
                "item_number": "101",
                "name": "Осевой люфт картера заднего моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Регулировка осевого люфта картера заднего моста",
                "parts": []
            },
            {
                "item_number": "102",
                "name": "Масло бака системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в баке системы рулевого управления",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "103",
                "name": "Сетчатый всасывающий фильтр (смазка заднего моста)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка сетчатого всасывающего фильтра смазки заднего моста",
                "parts": []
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
                "item_number": "110",
                "name": "Сердцевины охладителей",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка сердцевин охладителей радиатора",
                "parts": []
            },
            {
                "item_number": "111",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения при необходимости",
                "parts": []
            },
            {
                "item_number": "112",
                "name": "Предохранительный клапан системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана системы охлаждения",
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
                "item_number": "114",
                "name": "Зазор клапанов двигателя (4000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Глубокая проверка и регулировка зазоров клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "115",
                "name": "Вращатели клапанов двигателя (4000 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр вращателей клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "116",
                "name": "Топливная насос-форсунка (4000 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Осмотр и регулировка топливных насос-форсунок",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_793D.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_793D.py --dry-run   -> faqat ko'rsatadi
#   python import_793D.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
