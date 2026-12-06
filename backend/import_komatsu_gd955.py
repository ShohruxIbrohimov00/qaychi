"""
KOMATSU GD 955-7R avtogreyderi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, TXK-4000, TXK-8000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: Komatsu GD 955-7R Foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODELS_LIST = ["GD 955-7R", "GD955-7R"]
CYCLE_HOURS = 8000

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
                "item_number": "23",
                "name": "Зубчатая передача (уровень масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла зубчатой передачи (РЭ стр. 4-68)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Конечная передача (уровень масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить уровень масла конечной передачи (РЭ стр. 4-68)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Тандемный корпус (уровень масла)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить уровень масла в тандемном корпусе (РЭ стр. 4-71)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Шаровой шарнир (зазор и люфт)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить шаровой шарнир на зазор и люфт (РЭ стр. 4-21)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Болты ступицы колеса (затяжка)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверить болты ступицы колеса на ослабление. При необходимости затянуть (РЭ стр. 4-73)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Обод колеса, стопорное и боковое кольца",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотреть обод колеса, стопорное кольцо и боковое кольцо (РЭ стр. 4-73)",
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
                "item_number": "29",
                "name": "Масляный фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить фильтр масляный двигателя (РЭ стр. 4-74)",
                "parts": [
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "30",
                "name": "Моторное масло двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Заменить масло двигателя (РЭ стр. 4-74)",
                "parts": [
                    {"name": "Моторное масло ДВС 15W-40", "part_number": None, "brand": "Komatsu", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "31",
                "name": "Топливный фильтр грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтр топливный грубой очистки (РЭ стр. 4-76)",
                "parts": [
                    {"name": "Топливный фильтр грубой очистки", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Har 1000 motochasda yoki 6 oyda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 часов работы или через 6 месяцев",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "32",
                "name": "Фильтроэлемент пилотной линии гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтрующий элемент пилотной линии гидравлической системы (РЭ стр. 4-78)",
                "parts": [
                    {"name": "Фильтроэлемент пилотной линии гидросистемы", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "33",
                "name": "Масло трансмиссии",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло трансмиссии (РЭ стр. 4-80)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП TO-30", "part_number": None, "brand": "Komatsu", "quantity": 65.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Сетчатый фильтр трансмиссии",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить сетчатый фильтр трансмиссии (РЭ стр. 4-80)",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Фильтр трансмиссионный",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтр трансмиссионный (РЭ стр. 4-83)",
                "parts": [
                    {"name": "Фильтр трансмиссионный", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "36",
                "name": "Сапун трансмиссии",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить сапун трансмиссии (РЭ стр. 4-83)",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Фильтроэлемент дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтрующий элемент дифференциала (РЭ стр. 4-84)",
                "parts": [
                    {"name": "Фильтроэлемент дифференциала", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "38",
                "name": "Масло в корпусе конечной передачи",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Заменить масло в корпусе конечной передачи (РЭ стр. 4-85)",
                "parts": [
                    {"name": "Трансмиссионное масло конечной передачи AXO80", "part_number": None, "brand": "Komatsu", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "39",
                "name": "Сапун конечной передачи",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистить сапун конечной передачи (РЭ стр. 4-87)",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Основной топливный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить основной топливный фильтр (РЭ стр. 4-89)",
                "parts": [
                    {"name": "Основной топливный фильтр", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "41",
                "name": "Хомуты впускных патрубков двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить все хомуты впускных патрубков двигателя (РЭ стр. 4-90)",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтр топливный тонкой очистки (РЭ стр. 4-76)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "43",
                "name": "Зажимы турбокомпрессора и интеркулера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотреть зажимы между воздушным фильтром и турбокомпрессором, между турбокомпрессором и интеркулером и между интеркулером и двигателем (РЭ стр. 4-91)",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Шкив приводного ремня компрессора кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить натяжной шкив приводного ремня компрессора кондиционера (РЭ стр. 4-91)",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Смазка шкива ремня компрессора кондиционера",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазать натяжной шкив приводного ремня компрессора кондиционера (РЭ стр. 4-93)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "46",
                "name": "Зазор, люфт и регулировка шарового шарнира",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверьте зазор, люфт и места крепления шарового шарнира. Если гайка ослаблена, затяните. Если зазор 2 мм и более, отрегулируйте прокладками от 0,5 до 2 мм (РЭ стр. 4-93)",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Схождение колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверьте и отрегулируйте схождение колес (РЭ стр. 4-94)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda yoki har yili)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 часов работы или ежегодно",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "49",
                "name": "Масло в корпусе редуктора дифференциала",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в корпусе редуктора дифференциала (РЭ стр. 4-96)",
                "parts": [
                    {"name": "Трансмиссионное масло дифференциала AXO80", "part_number": None, "brand": "Komatsu", "quantity": 50.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "50",
                "name": "Масло в тандемном корпусе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Заменить масло в тандемном корпусе (РЭ стр. 4-97)",
                "parts": [
                    {"name": "Трансмиссионное масло тандема TO-30", "part_number": None, "brand": "Komatsu", "quantity": 110.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Фильтр гидравлической системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Заменить фильтр гидравлической системы (РЭ стр. 4-99)",
                "parts": [
                    {"name": "Фильтр гидравлический", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "52",
                "name": "Гидравлическое масло",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Заменить гидравлическое масло. Проверить уровень масла с помощью смотрового щитка (РЭ стр. 4-101)",
                "parts": [
                    {"name": "Гидравлическое масло HO46-HM", "part_number": None, "brand": "Komatsu", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "53",
                "name": "Сапун гидробака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Заменить сапун гидробака (Из перечня доп. воздействий)",
                "parts": [
                    {"name": "Сапун гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Очистка гидравлического фильтра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить гидравлический фильтр (Из перечня доп. воздействий)",
                "parts": []
            },
            {
                "item_number": "55",
                "name": "Тормозные диски",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Осмотрите и при необходимости замените тормозной диск (РЭ стр. 4-105)",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Давление газа в гидроаккумуляторе",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить давление газа в гидроаккумуляторе (РЭ стр. 4-106)",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Состояние генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние генератора (РЭ стр. 4-106)",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Зазоры клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверить и отрегулировать зазоры клапанов двигателя (РЭ стр. 4-106)",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Виброгаситель коленчатого вала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить виброгаситель коленчатого вала двигателя (РЭ стр. 4-106)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-4000 (Har 4000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-4000",
        "hour": 4000,
        "title": "Техническое обслуживание каждые 4000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "60",
                "name": "Смазка карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазать карданный вал (РЭ стр. 4-107)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Komatsu", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "61",
                "name": "Водяной насос (помпа)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить водяной насос на наличие люфта и утечки масла/жидкости (РЭ стр. 4-108)",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Стартер",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить стартер. Если двигатель часто запускается, осмотр производить каждые 1000 моточасов (РЭ стр. 4-108)",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Компрессор кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить работу компрессора кондиционера (РЭ стр. 4-108)",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Шкив вентилятора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить шкив вентилятора на наличие зазора, утечки смазки, утечки воды и засорение дренажного отверстия (РЭ стр. 4-108)",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Фильтр охлаждающей жидкости (антифриза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Заменить фильтр охлаждающей жидкости (РЭ стр. 4-108)",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "66",
                "name": "Хомуты трубопровода высокого давления двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить хомуты трубопровода высокого давления двигателя на наличие люфта (РЭ стр. 4-109)",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Крышки топливных форсунок",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить наличие отсутствующей крышки топливной форсунки и затвердевание резины (РЭ стр. 4-109)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-8000 (Har 8000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание каждые 8000 часов работы",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "68",
                "name": "Замена хомутов трубопровода высокого давления",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить хомуты трубопровода высокого давления двигателя (РЭ стр. 4-111)",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Замена крышек топливных форсунок",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Заменить крышки топливной форсунки (РЭ стр. 4-111)",
                "parts": []
            },
            {
                "item_number": "70",
                "name": "Капитальный ремонт стартера",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.5,
                "description": "Капитальный ремонт стартера (РЭ стр. 4-111)",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Капитальный ремонт генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 2.5,
                "description": "Капитальный ремонт генератора (РЭ стр. 4-111)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)