"""
KOMATSU HD785-7 TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "HD785-7"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (первые 250 моточасов - SectionType.INITIAL)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Техническое обслуживание первые 250 моточасов (только через первые 250 моточасов)",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "22",
                "name": "Фильтрующий элемент коробки передач (масляный)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтрующего элемента масляного фильтра коробки передач",
                "parts": [
                    {"name": "Фильтр масляный КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "23",
                "name": "Сетчатый фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Промывка сетчатого фильтра",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Фильтрующий элемент КПП и тормозной системы (охлаждающего масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтрующего элемента охлаждающего масла коробки передач, тормоза",
                "parts": [
                    {"name": "Фильтр охлаждения КПП и тормоза", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "25",
                "name": "Фильтр рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена элемента фильтра масляного бака системы рулевого управления, подъемника",
                "parts": [
                    {"name": "Фильтр рулевого управления и подъемника", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "26",
                "name": "Замена масла КПП и гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в картере коробки передач, гидробаке масла для охлаждения тормозов",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Гидравлическое масло охлаждения тормозов", "part_number": None, "brand": "Komatsu", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "27",
                "name": "Масла конечной передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере конечной передачи",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 65.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "28",
                "name": "Масла дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере дифференциала",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 95.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Масла системы рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в масляном баке системы рулевого управления, подъемника",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "Komatsu HYDO", "quantity": 175.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "30",
                "name": "Затяжка болтов крепления А-образной рамы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверка момента затяжки болтов крепления А-образной рамы",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-250 (Каждые 250 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "46",
                "name": "Масло ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена масла в поддоне картера двигателя",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu DEO", "quantity": 129.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Фильтр масляный ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена патрона масляного фильтра двигателя",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 4.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "48",
                "name": "Масла дифференциала (уровень)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в картере дифференциала, долив масла",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Масла конечной передачи (уровень)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в картере конечной передачи, долив масла",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Ведущий вал",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка ведущего вала",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня электролита в аккумуляторной батарее",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Ремень генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения приводного ремня генератора",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Ремень кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения ремня компрессора кондиционера",
                "parts": []
            },
            {
                "item_number": "54",
                "name": "Сапун",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапунов",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Рама",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка рамы на отсутствие трещин и повреждений",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка тормозящего действия ножного тормоза, тормоза-замедлителя и стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Автоматическая подвеска",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, очистка автоматической подвески",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления газа в гидроаккумуляторе",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-500 (Каждые 500 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание через каждые 500 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "59",
                "name": "Фильтр топливный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра грубой очистки",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "60",
                "name": "Фильтр КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента масляного фильтра коробки передач",
                "parts": [
                    {"name": "Фильтр масляный КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (Каждые 1000 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание через каждые 1000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "61",
                "name": "Фильтр топливный главный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона главного топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "62",
                "name": "Масло КПП",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере коробки передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 130.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "63",
                "name": "Гидравлическое масло (охлаждение тормозов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидробака масла для охлаждения тормозов",
                "parts": [
                    {"name": "Гидравлическое масло охлаждения тормозов", "part_number": None, "brand": "Komatsu", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "64",
                "name": "Сетчатый фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Промывка сетчатого фильтра",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Тормозное масло",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в расширительном бачке тормозной системы",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Komatsu", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "66",
                "name": "Фильтр КПП и тормозной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтрующего элемента охлаждающего масла коробки передач, тормоза",
                "parts": [
                    {"name": "Фильтр охлаждения КПП и тормоза", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "67",
                "name": "Фильтр масляный тормозной",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена элемента масляного фильтра тормозной системы",
                "parts": [
                    {"name": "Масляный фильтр тормозной системы", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "68",
                "name": "Смазка",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Регламентные смазочные работы",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "69",
                "name": "Фильтр воздушный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена наружного элемента, внутреннего элемента и уплотнительного кольца воздушного фильтра",
                "parts": [
                    {"name": "Воздушный фильтр (комплект)", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "70",
                "name": "Диск тормозной",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка износа заднего и переднего тормозного диска",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Удаление масла",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Удаление масла, вытекающего через плавающее уплотнение",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Хомуты впускного воздухопровода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка хомутов впускного воздухопровода двигателя на плотность затяжки",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (Каждые 2000 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "73",
                "name": "Фильтр рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена элемента фильтра масляного бака системы рулевого управления, подъемника",
                "parts": [
                    {"name": "Фильтр рулевого управления и подъемника", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "74",
                "name": "Масла конечной передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере конечной передачи",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 65.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "75",
                "name": "Масла дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в картере дифференциала",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 95.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "76",
                "name": "Сапун дифференциала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера дифференциала",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Подшипник переднего колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка подшипника переднего колеса",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Подшипник заднего колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка подшипника заднего колеса",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Сапун",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка генератора",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Регулировка клапана",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Проверка, регулировка клапанного зазора двигателя",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка давления газа в гидроаккумуляторе",
                "parts": []
            },
            {
                "item_number": "83",
                "name": "Крутильные колебания (подшипник выходного вала)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Проверка демпфера крутильных колебаний и смазка выходного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-4000 (Каждые 4000 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание через каждые 4000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "84",
                "name": "Масла рулевого управления (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в масляном баке системы рулевого управления, подъемника",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "Komatsu HYDO", "quantity": 175.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "85",
                "name": "Ведущий вал (смазать)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "86",
                "name": "Крутильные колебания",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка демпфера крутильных колебаний",
                "parts": []
            },
            {
                "item_number": "87",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "88",
                "name": "Насос водяной",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса",
                "parts": []
            },
            {
                "item_number": "89",
                "name": "Шкив вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка шкива вентилятора и натяжного шкива",
                "parts": []
            },
            {
                "item_number": "90",
                "name": "Гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка гидроаккумулятора",
                "parts": []
            },
            {
                "item_number": "91",
                "name": "Хомут трубопровода",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка на плотность затяжки хомута трубопровода высокого давления, затвердевание резины",
                "parts": []
            },
            {
                "item_number": "92",
                "name": "Защитные колпачки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка на наличие защитных колпачков топливопровода, затвердевание резины",
                "parts": []
            },
            {
                "item_number": "93",
                "name": "А-Образная рама",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверка момента затяжки болтов крепления А-образной рамы",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-8000 (Каждые 8000 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание через каждые 8000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "94",
                "name": "Хомут трубопровода (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена хомута трубопровода высокого давления, затвердевание резины",
                "parts": []
            },
            {
                "item_number": "95",
                "name": "Защитные колпачки (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена защитных колпачков топливопровода, затвердевание резины",
                "parts": []
            },
            {
                "item_number": "96",
                "name": "Стартер (капитальный ремонт)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Капитальный ремонт стартера",
                "parts": []
            },
            {
                "item_number": "97",
                "name": "Генератор (капитальный ремонт)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Капитальный ремонт генератора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-15000 (Каждые 15000 моточасов - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-15000",
        "hour": 15000,
        "title": "Техническое обслуживание через каждые 15000 моточасов",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "98",
                "name": "А-Образная рама (замена болта рычага)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Проверка, замена крепежного болта А-образного рычага рулевого управления",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_785.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_785.py --dry-run   -> faqat ko'rsatadi
#   python import_785.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
