"""
KOMATSU WA900-3A TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "WA900-3A"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (ТЕХОБСЛУЖИВАНИЕ ЧЕРЕЗ ПЕРВЫЕ 250 МОТОЧАСОВ)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "ТЕХОБСЛУЖИВАНИЕ ЧЕРЕЗ ПЕРВЫЕ 250 МОТОЧАСОВ",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Патрон топливного фильтра (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра после первых 250 моточасов",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Фильтрующий элемент транссмисионного масла (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента трансмиссионного масла после первых 250 м/ч",
                "parts": [
                    {"name": "Фильтр трансмиссионного масла", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Зазор клапанов двигателя (первые 250 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверить/отрегулировать зазор клапанов двигателя после первых 250 м/ч",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (250 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "59",
                "name": "Уровень масла ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить масло в поддон двигателя",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Уровень масла в гидробаке",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень и при необходимости долить масло в гидробаке",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Фильтр наружного воздуха кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить фильтр наружного воздуха кондиционера",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Уровень масла в мостах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить / долить уровень масла в мостах",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Уровень масла в трансмиссии",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить / долить уровень масла в трансмиссии",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Уровень электролита в аккумуляторной батарее",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень электролита в АКБ",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить стояночный тормоз",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Натяжение ремня генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить/отрегулировать натяжение ремня генератора",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Натяжение ремня компрессора кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить/отрегулировать натяжение ремня компрессора кондиционера",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Натяжение ремня вентилятора охлаждения ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверить/отрегулировать натяжение ремня вентилятора охлаждения ДВС",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Гайки ступицы колеса (передняя и задняя оси)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверить/подтянуть гайки ступицы колеса",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Палец поршневой полости цилиндра подъема",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца поршневой полости цилиндра подъема",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "71",
                "name": "Палец поршневой полости цилиндра рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца поршневой полости цилиндра рулевого механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "72",
                "name": "Палец штоковой полости цилиндра подъема",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца штоковой полости цилиндра подъема",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "73",
                "name": "Палец звена подвески",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальцев звена подвески",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "74",
                "name": "Палец штоковой полости цилиндра рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца штоковой полости цилиндра рулевого механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "75",
                "name": "Опорная цапфа коробки передач",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка опорной цапфы коробки передач",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "76",
                "name": "Шкворень заднего моста",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворня заднего моста",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "77",
                "name": "Отстойник в топливном баке",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Слив воды из отстойника топливного бака",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Рама и стрела",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка состояния рамы и стрелы",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (500 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "79",
                "name": "Масло в поддоне двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в поддоне двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "80",
                "name": "Фильтрующий элемент масляного фильтра двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра двигателя",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "81",
                "name": "Патрон топливного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "82",
                "name": "Масляный фильтр коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра коробки передач",
                "parts": [
                    {"name": "Масляный фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "83",
                "name": "Шлицы центрального привода вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицев центрального привода вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "84",
                "name": "Степень износа ремня вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка степени износа ремня вентилятора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "85",
                "name": "Масло в картере коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "86",
                "name": "Сетчатый фильтр коробки передач",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра коробки передач",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Сапун коробки передач",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна коробки передач",
                "parts": []
            },
            {
                "item_number": "88",
                "name": "Сапун расширительного бачка радиатора",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна расширительного бачка радиатора",
                "parts": []
            },
            {
                "item_number": "89",
                "name": "Палец центрального шарнира",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца центрального шарнира",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "90",
                "name": "Центральная опора ведущего вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка центральной опоры ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "91",
                "name": "Передний ведущий вал",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка переднего ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "92",
                "name": "Задний ведущий вал",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка заднего ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "93",
                "name": "Центральный ведущий вал",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка центрального ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "94",
                "name": "Верхний ведущий вал",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка верхнего ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "95",
                "name": "Тяга стояночного тормоза",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка тяги стояночного тормоза",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "96",
                "name": "Шкив вентилятора",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкива вентилятора",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "97",
                "name": "Натяжной шкив",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка натяжного шкива",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "98",
                "name": "Затяжка деталей турбонагнетателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и затяжка деталей турбонагнетателя",
                "parts": []
            },
            {
                "item_number": "99",
                "name": "Сетчатый топливный фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сетчатого топливного фильтра",
                "parts": []
            },
            {
                "item_number": "100",
                "name": "Патрон предохранителя коррозии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена патрона предохранителя коррозии",
                "parts": [
                    {"name": "Предохранитель коррозии", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "101",
                "name": "Фильтр-элемент воздухоочистителя двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Очистить/заменить фильтр-элемент воздухоочистителя двигателя",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "102",
                "name": "Масло в гидробаке",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидробаке",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "103",
                "name": "Фильтрующий элемент масляный гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидробака",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "104",
                "name": "Сапун гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена сапуна гидробака",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "105",
                "name": "Масло в мостах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в мостах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "106",
                "name": "Фильтр-элемент рециркуляции и наружного воздуха кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента кондиционера",
                "parts": [
                    {"name": "Фильтр кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "107",
                "name": "Сетчатый фильтр контура PPC",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра контура PPC",
                "parts": []
            },
            {
                "item_number": "108",
                "name": "Элемент сапуна двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена элемента сапуна двигателя",
                "parts": [
                    {"name": "Сапун двигателя", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "109",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка генератора",
                "parts": []
            },
            {
                "item_number": "110",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "111",
                "name": "Клапанный зазор ГРМ двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка клапанного зазора ГРМ двигателя",
                "parts": []
            },
            {
                "item_number": "112",
                "name": "Степень износа тормозных дисков",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка степени износа тормозных дисков",
                "parts": []
            },
            {
                "item_number": "113",
                "name": "Турбокомпрессор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка/очистка турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "114",
                "name": "Турбокомпрессор (внутренние части)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.8,
                "description": "Очистка внутренних частей турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "115",
                "name": "Турбокомпрессор (осевое, радиальное биение ротора)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка осевого и радиального биения ротора турбокомпрессора",
                "parts": []
            },
            {
                "item_number": "116",
                "name": "Гидроаккумулятор PPC (работа)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка работы гидроаккумулятора PPC",
                "parts": []
            },
            {
                "item_number": "117",
                "name": "Гидроаккумулятор PPC (давление)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления гидроаккумулятора PPC",
                "parts": []
            },
            {
                "item_number": "118",
                "name": "Форсунки двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка форсунок двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "119",
                "name": "Насос охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса системы охлаждения",
                "parts": []
            },
            {
                "item_number": "120",
                "name": "Демпфер крутильных колебаний",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка демпфера крутильных колебаний",
                "parts": []
            },
            {
                "item_number": "121",
                "name": "Шкив вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка шкива вентилятора",
                "parts": []
            },
            {
                "item_number": "122",
                "name": "Натяжной шкив",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка натяжного шкива",
                "parts": []
            },
            {
                "item_number": "123",
                "name": "Охлаждающая жидкость (замена на 4000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости",
                "parts": [
                    {"name": "Охлаждающая жидкость (антифриз)", "part_number": None, "brand": "Komatsu", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "124",
                "name": "Внутренняя поверхность системы охлаждения двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.5,
                "description": "Промывка внутренней поверхности системы охлаждения двигателя",
                "parts": []
            },
            {
                "item_number": "125",
                "name": "Топливный насос высокого давления",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка и замена резиновых манжет рейки ТНВД",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_WA900-3A.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_WA900-3A.py --dry-run   -> faqat ko'rsatadi
#   python import_WA900-3A.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
