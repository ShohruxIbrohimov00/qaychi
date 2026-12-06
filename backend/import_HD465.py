"""
KOMATSU HD465-7R TXK reglamenti va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODEL = "HD465-7R"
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
                "name": "Фильтр КПП (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтрующего элемента КПП",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масло КПП (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Полная замена масла в картере коробки передач, расширительном бачке тормозной системы, промывка сетчатого фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Фильтр охлаждающий КПП и заднего тормоза (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра охлаждающего КПП и заднего тормоза",
                "parts": [
                    {"name": "Фильтр охлаждения КПП и тормоза", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Фильтр рулевая системы и подъемника (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра рулевой системы и подъемника",
                "parts": [
                    {"name": "Фильтр рулевой системы и подъема", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "5",
                "name": "Масло конечная передача (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в конечной передаче",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "6",
                "name": "Масла дифференциала (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в дифференциале",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "Komatsu TO-4", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "7",
                "name": "Масло рулевая системы и подъемника (первые 250 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в рулевой системе и системе подъема",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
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
                "item_number": "8",
                "name": "Уровень масла дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и доливка уровня масла в дифференциале",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Уровень масла конечная передача",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и доливка уровня масла в конечной передаче",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Палец шарнира кузова",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальцев шарнира кузова (слева и справа)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "11",
                "name": "Задняя подвеска",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка точек задней подвески",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "12",
                "name": "Опора дифференциала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка опоры дифференциала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Палец цилиндра подъемника",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальца цилиндра подъемника",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "14",
                "name": "Передняя подвеска",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка элементов передней подвески",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "15",
                "name": "Палец цилиндра рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальцев цилиндра рулевого механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "16",
                "name": "Палец тяги рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальцев тяги рулевого механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "17",
                "name": "Привод управления рулевым механизмом",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка привода управления рулевым механизмом",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "18",
                "name": "Ведущий вал",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка ведущего вала и шлицевых соединений",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Уровень электролита в аккумуляторной батарее",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня и плотности электролита в АКБ",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Сапун картер КПП и РУ",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапунов картера КПП и гидробака/РУ",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Рама автомобиля",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка деталей рамы на отсутствие повреждений",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Тормоза (ножные и замедлитель)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка работоспособности ножного тормоза и тормоза-замедлителя",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка работоспособности стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Автоматическая подвеска",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка автоматической подвески (при наличии)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Гидроаккумулятор тор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления и исправности гидроаккумуляторов тормозов",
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
                "item_number": "26",
                "name": "Масло в поддоне двигателя и патрон масляного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Отбор проб, замена масла в поддоне двигателя и патрона масляного фильтра ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "Komatsu", "quantity": 55.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "27",
                "name": "Патрон топливного фильтра грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона топливного фильтра грубой очистки",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "28",
                "name": "Патрон главного топливного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена патрона главного топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "29",
                "name": "Фильтрующий элемент масляного коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента масляного коробки передач",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Передний тормозной диск",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка износа переднего тормозного диска",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Ремня вентилятора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Проверка износа и замена ремня вентилятора",
                "parts": [
                    {"name": "Ремень вентилятора", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "32",
                "name": "Приводной ремень компрессора для генератор и кондиционер",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Проверка и замена приводного ремня компрессора",
                "parts": [
                    {"name": "Ремень компрессора/генератора", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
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
                "item_number": "33",
                "name": "Масла в картере коробки передач, промывка сетчатого фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в КПП, промывка расширительного бачка тормозной системы и сетчатого фильтра",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "Komatsu TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Фильтрующих элемента охлаждающего масла КПП и заднего тормоза",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента охлаждающего масла КПП и заднего тормоза",
                "parts": [
                    {"name": "Фильтр охлаждения КПП и тормоза", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "35",
                "name": "Фильтр тормозной система",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра тормозной системы",
                "parts": [
                    {"name": "Масляный фильтр тормозной системы", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Детали крепления коробка передач",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка точек крепления КПП",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Тяга автоматической подвески",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка тяги автоматической подвески",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Натяжной шкив и шкив вентилятора",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка натяжного шкива и шкива вентилятора",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.1, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "39",
                "name": "Заднего тормозного диска",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка износа заднего тормозного диска",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Плавующее уплотнение",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Удаление масла и проверка плавающего уплотнения",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Натяжного шкива приводного ремня компрессора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка и смазка натяжного шкива приводного ремня компрессора для генератора и кондиционера",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Впускных воздуховодов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка затяжки хомутов между воздуховодным фильтром и двигателем",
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
                "item_number": "43",
                "name": "Фильтрующий элемент масляный гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтрующего элемента гидробака",
                "parts": [
                    {"name": "Фильтр гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "44",
                "name": "Сеточный фильтр гидробака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сеточного фильтра гидробака",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Масло в конечная передача",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в конечной передаче",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи", "part_number": None, "brand": "Komatsu TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Масло дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в дифференциале",
                "parts": [
                    {"name": "Трансмиссионное масло дифференциала", "part_number": None, "brand": "Komatsu TO-4", "quantity": 70.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "47",
                "name": "Сапун дифференциала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна дифференциала",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Подшипник передних колесо",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка подшипников передних колес",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Подшипник задних колесо",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка подшипников задних колес",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка генератора",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Клапанный зазор двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Проверка и регулировка зазоров клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Гидроаккумулятор тор (давление)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка давления в гидроаккумуляторе тормозной системы",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-4000 (4000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "53",
                "name": "Масло гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидросистеме",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "Komatsu HYDO", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Ведущий вал",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка ведущего вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "55",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка стартера",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Водяной насос",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка водяного насоса",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Шкив вентилятора и натяжной шкив",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка шкива вентилятора и натяжного шкива",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Гидроаккумулятор тор (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена гидроаккумуляторов тормозов",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Трубопроводы высокого давления, затвердевание резины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка плотности затяжки трубопроводов высокого давления, проверка на затвердевание резины",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Колпачков топливопровод а, затвердевание резины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка защитных колпачков топливопроводов на наличие и затвердевание защиты",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-8000 (8000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание каждые 8000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "61",
                "name": "Хомута трубопровода высокого давления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена хомутов трубопроводов высокого давления",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Защитного колпачка топливопровода",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Обслуживание/смазка защитных колпачков топливопровода",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Стартер и генератор (капитальный ремонт)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 3.0,
                "description": "Капитальный ремонт стартера и генератора",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-15000 (15000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-15000",
        "hour": 15000,
        "title": "Техническое обслуживание каждые 15000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "64",
                "name": "Крепежного болта А-образного рычага рулевого управления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Проверка и замена крепежных болтов, стопорной пластины держателя А-образного рычага",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_HD465.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_HD465.py --dry-run   -> faqat ko'rsatadi
#   python import_HD465.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
