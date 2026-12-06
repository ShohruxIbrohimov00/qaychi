"""
MANITOU MHT-X 10180 TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "MANITOU"
MODEL = "MHT-X 10180"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-50 (50 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-50",
        "hour": 50,
        "title": "Техническое обслуживание каждые 50 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "8",
                "name": "Фильтр грубой очистки с влагоотделителем",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Проверка, продувка и прочистка фильтра грубой очистки с влагоотделителем",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Радиаторные решётки",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка радиаторных решёток",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Решётка конденсатора (при наличии кондиционера)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Проверка и очистка решётки конденсатора",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Карданный вал (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "MANITOU", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "12",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка давления в шинах",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Затяжка болтов колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка затяжки болтов колёс",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Стрела (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазка телескопической стрелы",
                "parts": [
                    {"name": "Пластичная смазка для стрелы", "part_number": None, "brand": "MANITOU", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "15",
                "name": "Уровень гидравлического масла",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня гидравлического масла",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Уровень жидкости стеклоомывателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня жидкости стеклоомывателя",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Двери кабины (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.2,
                "description": "Смазка дверных петлей и замков кабины",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Фильтр системы вентиляции кабины",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтра системы вентиляции кабины",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Шарниры редукторов передних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров редукторов передних колёс",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Шкворни цапф передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворней цапф передней оси",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Крестовины полуосей передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка крестовин полуосей передней оси",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Подвеска передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка элементов подвески передней оси",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Шарниры редукторов задних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров редукторов задних колёс",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Шкворни цапф задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворней цапф задней оси",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Крестовины полуосей задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка крестовин полуосей задней оси",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Подвеска задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка элементов подвески задней оси",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Корректор наклона",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка корректора наклона",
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
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "29",
                "name": "Степень износа и наличие повреждений клинового ремня",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и регулировка клинового ремня",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Фильтр системы вентиляции кабины (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра системы вентиляции кабины",
                "parts": [
                    {"name": "Фильтр вентиляции кабины", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния аккумуляторной батареи",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Уровень масла в дифференциале передней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциале передней оси",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Уровень масла в редукторах передних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в редукторах передних колёс",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Уровень масла в дифференциале задней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциале задней оси",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Уровень масла в редукторах задних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в редукторах задних колёс",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. Boshlang'ich 500 soatlik ishlar (Начальное ТО - 500 м/ч - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Начальное техническое обслуживание (после первых 500 часов работы)",
        "section_type": SectionType.INITIAL,
        "sort_order": 3,
        "works": [
            {
                "item_number": "36",
                "name": "Уровень масла ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла ДВС",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Уровень охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня охлаждающей жидкости",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Уровень топлива",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня топлива",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Фильтр грубой очистки с влагоотделителем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка фильтра грубой очистки",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Радиаторные решётки",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка радиаторных решёток",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Решётка конденсатора",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Проверка и очистка решётки конденсатора",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Клиновой ремень",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и регулировка клинового ремня",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Масло ДВС (отбор проб и замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Отбор проб и замена моторного масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "MANITOU", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "44",
                "name": "Масляный фильтр ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра двигателя",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Фильтр грубой очистки (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Зазор клапанов двигателя и тормоза двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверка зазора клапанов двигателя и тормоза двигателя",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Уровень масла в коробке передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в КПП",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Карданный вал (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка карданного вала",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Масло в коробке передач (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "MANITOU TO-4", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка давления в шинах",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Затяжка болтов колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка затяжки болтов колёс",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Моменты затяжки болтов колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Контрольная проверка моментов затяжки болтов колёс",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Стрела (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка стрелы",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Уровень гидравлического масла",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня гидравлического масла",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Масляный фильтр на обратной линии гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра на обратной линии гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр обратной линии", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "57",
                "name": "Уровень жидкости стеклоомывателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня жидкости стеклоомывателя",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Двери кабины (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.2,
                "description": "Смазка дверей кабины",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Фильтр системы вентиляции кабины (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра системы вентиляции кабины",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Фильтр системы вентиляции кабины (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтра системы вентиляции кабины",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка АКБ",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Сигнализатор и ограничитель продольной устойчивости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка сигнализатора и ограничителя продольной устойчивости",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Шарниры редукторов передних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров редукторов передних колёс",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Шкворни цапф передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворней цапф передней оси",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Крестовины полуосей передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка крестовин полуосей передней оси",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Подвеска передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка элементов подвески передней оси",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Уровень масла в дифференциале передней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциале передней оси",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Уровень масла в редукторах передних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в редукторах передних колёс",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Масло в дифференциале передней оси (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале передней оси",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "MANITOU TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "70",
                "name": "Масло в редукторе передних колёс (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе передних колёс",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора колеса", "part_number": None, "brand": "MANITOU TO-4", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "71",
                "name": "Шарниры редукторов задних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров редукторов задних колёс",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Шкворни цапф задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворней цапф задней оси",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Крестовины полуосей задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка крестовин полуосей задней оси",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Подвеска задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подвески задней оси",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Уровень масла в дифференциале задней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциале задней оси",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Уровень масла в редукторах задних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в редукторах задних колёс",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Масло в дифференциале задней оси (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале задней оси",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "MANITOU TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "78",
                "name": "Масло в редукторе задних колёс (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе задних колёс",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора колеса", "part_number": None, "brand": "MANITOU TO-4", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "79",
                "name": "Корректор наклона (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка корректора наклона",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Износ вил",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка степени износа вил",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "82",
                "name": "Масло ДВС (отбор проб и замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Отбор проб и замена моторного масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "MANITOU", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "83",
                "name": "Масляный фильтр ДВС (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра двигателя",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "84",
                "name": "Фильтр грубой очистки топлива (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "85",
                "name": "Топливный фильтр тонкой очистки (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "86",
                "name": "Проверка герметичности и состояния системы слива",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка герметичности и состояния системы слива",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Масляный фильтр гидростатического насоса (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидростатического насоса",
                "parts": [
                    {"name": "Фильтр гидростатического насоса", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "88",
                "name": "Масляный фильтр на обратной линии гидравлической системы (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра на обратной линии гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр обратной линии", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "89",
                "name": "Фильтр системы вентиляции кабины (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка фильтра системы вентиляции кабины",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "Масло в дифференциале передней оси (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале передней оси",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "MANITOU TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "91",
                "name": "Масло в дифференциале задней оси (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале задней оси",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "MANITOU TO-4", "quantity": 15.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "92",
                "name": "Износ вил",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка износа вил",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "94",
                "name": "Воздушный фильтр (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена воздушного фильтра ДВС",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "95",
                "name": "Топливный бак (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка топливного бака",
                "parts": []
            },
            {
                "item_number": "96",
                "name": "Сайлент-блоки двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния сайлент-блоков двигателя",
                "parts": []
            },
            {
                "item_number": "97",
                "name": "Режимы работы двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка режимов работы двигателя",
                "parts": []
            },
            {
                "item_number": "98",
                "name": "Зазор клапанов двигателя и тормоза двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверка и регулировка зазора клапанов двигателя и тормоза двигателя",
                "parts": []
            },
            {
                "item_number": "99",
                "name": "Масло в коробке передач (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "MANITOU TO-4", "quantity": 20.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "100",
                "name": "Сайлент-блоки коробки передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка сайлент-блоков коробки передач",
                "parts": []
            },
            {
                "item_number": "101",
                "name": "Органы переключения передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка органов переключения передач",
                "parts": []
            },
            {
                "item_number": "102",
                "name": "Износ опор скольжения стрелы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка износа опор скольжения стрелы",
                "parts": []
            },
            {
                "item_number": "103",
                "name": "Гидравлическое и трансмиссионное масло (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Замена гидравлического и трансмиссионного масла",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "MANITOU HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "104",
                "name": "Масляный фильтр на всасе гидравлической системы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка масляного фильтра на всасе гидравлической системы",
                "parts": []
            },
            {
                "item_number": "105",
                "name": "Сапун масляного бака гидравлического и трансмиссионного масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидро/трансмиссионного бака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "106",
                "name": "Скорость гидравлических перемещений",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка скорости гидравлических перемещений",
                "parts": []
            },
            {
                "item_number": "107",
                "name": "Состояние рукавов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния рукавов РВД",
                "parts": []
            },
            {
                "item_number": "108",
                "name": "Состояние гидроцилиндров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния гидроцилиндров (утечки, штоки)",
                "parts": []
            },
            {
                "item_number": "109",
                "name": "Тормозной контур",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Продувка и прочистка тормозного контура",
                "parts": []
            },
            {
                "item_number": "110",
                "name": "Давление в тормозной системе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления в тормозной системе",
                "parts": []
            },
            {
                "item_number": "111",
                "name": "Тормоз (регулировка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Регулировка тормозов",
                "parts": []
            },
            {
                "item_number": "112",
                "name": "Ремень безопасности",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка ремня безопасности",
                "parts": []
            },
            {
                "item_number": "113",
                "name": "Состояние боковых зеркал заднего обзора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка состояния боковых зеркал",
                "parts": []
            },
            {
                "item_number": "114",
                "name": "Конструкция кабины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка конструкции кабины",
                "parts": []
            },
            {
                "item_number": "115",
                "name": "Состояние жгутов и кабелей",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния жгутов и кабелей электрооборудования",
                "parts": []
            },
            {
                "item_number": "116",
                "name": "Освещение и сигнализация",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка освещения и сигнализации",
                "parts": []
            },
            {
                "item_number": "117",
                "name": "Звуковые сигнализаторы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка звуковых сигнализаторов",
                "parts": []
            },
            {
                "item_number": "118",
                "name": "Масло в редукторе передних колёс (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе передних колёс",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора колеса", "part_number": None, "brand": "MANITOU TO-4", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "119",
                "name": "Масло в редукторе задних колёс (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в редукторе задних колёс",
                "parts": [
                    {"name": "Трансмиссионное масло редуктора колеса", "part_number": None, "brand": "MANITOU TO-4", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "120",
                "name": "Конструкция шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка конструкции шасси",
                "parts": []
            },
            {
                "item_number": "121",
                "name": "T.S. навесного приспособления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка навесного приспособления",
                "parts": []
            },
            {
                "item_number": "122",
                "name": "Состояние оснастки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния оснастки",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "124",
                "name": "Радиатор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка радиатора",
                "parts": []
            },
            {
                "item_number": "125",
                "name": "Водяной насос и термостат",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса и термостата",
                "parts": []
            },
            {
                "item_number": "126",
                "name": "Генератор и стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка генератора и стартера",
                "parts": []
            },
            {
                "item_number": "127",
                "name": "Турбокомпрессор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "128",
                "name": "Давления в трансмиссии",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления в трансмиссии",
                "parts": []
            },
            {
                "item_number": "129",
                "name": "Калибровка коробки передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Калибровка коробки передач",
                "parts": []
            },
            {
                "item_number": "130",
                "name": "Моменты затяжки болтов колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка моментов затяжки болтов колёс",
                "parts": []
            },
            {
                "item_number": "131",
                "name": "Общее состояние стрелы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка общего состояния стрелы",
                "parts": []
            },
            {
                "item_number": "132",
                "name": "Подшипники и проушины шарниров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка подшипников и проушин шарниров",
                "parts": []
            },
            {
                "item_number": "133",
                "name": "Давление в гидравлических контурах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка давления в гидравлических контурах",
                "parts": []
            },
            {
                "item_number": "134",
                "name": "Пропускная способность гидравлических контуров",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка пропускной способности гидравлических контуров",
                "parts": []
            },
            {
                "item_number": "135",
                "name": "Бак для гидравлического масла (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Очистка бака для гидравлического масла",
                "parts": []
            },
            {
                "item_number": "136",
                "name": "Рулевое управление",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка рулевого управления",
                "parts": []
            },
            {
                "item_number": "137",
                "name": "Кондиционер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка и очистка кондиционера",
                "parts": []
            },
            {
                "item_number": "138",
                "name": "Подвеска передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка подвески передней оси",
                "parts": []
            },
            {
                "item_number": "139",
                "name": "Регулировка подшипников ступицы передней оси",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Регулировка подшипников ступицы передней оси",
                "parts": []
            },
            {
                "item_number": "140",
                "name": "Подвеска задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка подвески задней оси",
                "parts": []
            },
            {
                "item_number": "141",
                "name": "Регулировка подшипников ступицы задней оси",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Регулировка подшипников ступицы задней оси",
                "parts": []
            },
            {
                "item_number": "142",
                "name": "Корректор наклона",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Проверка и смазка корректора наклона",
                "parts": []
            },
            {
                "item_number": "143",
                "name": "Подшипники и проушины шарниров (2000 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Повторная проверка подшипников и проушин шарниров",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-3000 (3000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "145",
                "name": "Вкладыш воздушного фильтра (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена вкладыша (элемента) воздушного фильтра",
                "parts": [
                    {"name": "Вкладыш воздушного фильтра", "part_number": None, "brand": "MANITOU", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "146",
                "name": "Охлаждающая жидкость (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена охлаждающей жидкости",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "MANITOU", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "147",
                "name": "Карданный вал (проверка, смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка карданного вала",
                "parts": []
            },
            {
                "item_number": "148",
                "name": "ШРУСы рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка ШРУСов рулевого управления",
                "parts": []
            },
            {
                "item_number": "149",
                "name": "Шарниры редукторов передних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка шарниров редукторов передних колёс",
                "parts": []
            },
            {
                "item_number": "150",
                "name": "Шкворни цапф передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка шкворней цапф передней оси",
                "parts": []
            },
            {
                "item_number": "151",
                "name": "Крестовины полуосей передней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка крестовин полуосей передней оси",
                "parts": []
            },
            {
                "item_number": "152",
                "name": "Кардан редукторов передних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка кардана редукторов передних колёс",
                "parts": []
            },
            {
                "item_number": "153",
                "name": "Люфты в редукторах передних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка люфтов в редукторах передних колёс",
                "parts": []
            },
            {
                "item_number": "154",
                "name": "Шарниры редукторов задних колёс",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка шарниров редукторов задних колёс",
                "parts": []
            },
            {
                "item_number": "155",
                "name": "Шкворни цапф задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка шкворней цапф задней оси",
                "parts": []
            },
            {
                "item_number": "156",
                "name": "Крестовины полуосей задней оси",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка и смазка крестовин полуосей задней оси",
                "parts": []
            },
            {
                "item_number": "157",
                "name": "Кардан редукторов задних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка кардана редукторов задних колёс",
                "parts": []
            },
            {
                "item_number": "158",
                "name": "Люфты в редукторах задних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка люфтов в редукторах задних колёс",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "160",
                "name": "Масло в дифференциале передней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Углубленная проверка масла в дифференциале передней оси",
                "parts": []
            },
            {
                "item_number": "161",
                "name": "Масло в дифференциале задней оси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Углубленная проверка масла в дифференциале задней оси",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_manitou.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_manitou.py --dry-run   -> faqat ko'rsatadi
#   python import_manitou.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
