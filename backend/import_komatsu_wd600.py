"""
KOMATSU WD600-6R g'ildirakli og'ir buldozeri uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-2000, TXK-4000, TXK-8000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: «Инструкция по эксплуатации и техобслуживанию колесного бульдозера Komatsu марки WD600-6R» (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "KOMATSU"
MODELS_LIST = ["WD600-6R", "WD600", "WD600-6", "WD 600-6R"]
CYCLE_HOURS = 8000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание через каждые 250 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Уровень электролита аккумуляторной батареи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить уровень электролита в аккумуляторных батареях, при необходимости долить дистиллированную воду (РЭ стр. 4-58, 4-59)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить работоспособность стояночного тормоза на удержание машины на сухом склоне (РЭ стр. 4-60)",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Болты ступицы колеса и их затяжка",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Проверить на ослабление и затянуть гайки ступицы колеса. Момент затяжки: 824 - 1030 Нм (84 - 105 кгм) (РЭ стр. 4-60)",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Фильтрующий элемент рециркулирующего воздуха кондиционера",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Извлечь и очистить фильтрующий элемент рециркулирующего воздуха кондиционера сжатым воздухом (РЭ стр. 4-60)",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Гидроаккумулятор тормозной системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить работу и давление газа в гидроаккумуляторе тормозной системы (РЭ стр. 4-60)",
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
        "title": "Техническое обслуживание через каждые 500 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "6",
                "name": "Масло в поддоне картера и патрон масляного фильтра ДВС",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена моторного масла и патрона масляного фильтра двигателя Komatsu SAA6D170E-5 (РЭ стр. 4-61, 4-62)",
                "parts": [
                    {"name": "Моторное масло ДВС Komatsu DH 15W-40", "part_number": None, "brand": "Komatsu", "quantity": 52.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Патрон масляного фильтра ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Патрон топливного фильтра грубой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена патрона топливного фильтра предварительной грубой очистки с водоотделителем (РЭ стр. 4-63, 4-64)",
                "parts": [
                    {"name": "Патрон топливного фильтра грубой очистки", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "8",
                "name": "Патрон главного топливного фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена патрона главного топливного фильтра тонкой очистки (РЭ стр. 4-65)",
                "parts": [
                    {"name": "Патрон главного топливного фильтра тонкой очистки", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Фильтр масляный коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена фильтрующего элемента масляного фильтра коробки передач (КПП) (РЭ стр. 4-66)",
                "parts": [
                    {"name": "Фильтрующий элемент коробки передач (КПП)", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "10",
                "name": "Патрон масляного фильтра тормозной системы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена патрона масляного фильтра тормозной системы (РЭ стр. 4-67)",
                "parts": [
                    {"name": "Патрон масляного фильтра тормозной системы", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "11",
                "name": "Приводной ремень компрессора кондиционера и генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка состояния, натяжения и при необходимости замена приводного ремня (РЭ стр. 4-68)",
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
        "title": "Техническое обслуживание через каждые 1000 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "12",
                "name": "Масло в картере коробки передач и сетчатый фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена масла в картере КПП, очистка и промывка сетчатого фильтра коробки передач (РЭ стр. 4-69, 4-70)",
                "parts": [
                    {"name": "Трансмиссионное масло КПП Komatsu TO-30", "part_number": None, "brand": "Komatsu", "quantity": 83.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Картер коробки передач (очистка сапуна)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка и промывка сапуна картера коробки передач (РЭ стр. 4-70)",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Сапун топливного бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтрующего элемента сапуна топливного бака (РЭ стр. 4-71)",
                "parts": [
                    {"name": "Элемент сапуна топливного бака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Смазка пальцев центрального шарнира и опоры ведущего вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазка пальцев центрального шарнира полурам (2 точки) и опоры ведущего вала (1 точка) (РЭ стр. 4-72)",
                "parts": [
                    {"name": "Пластичная смазка Komatsu G2-LI", "part_number": None, "brand": "Komatsu", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "16",
                "name": "Натяжной шкив приводного ремня компрессора и генератора",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверка люфта подшипника и смазка натяжного шкива приводного ремня через пресс-масленку (РЭ стр. 4-73)",
                "parts": [
                    {"name": "Пластичная смазка Komatsu", "part_number": None, "brand": "Komatsu", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-2000 (Har 2000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание через каждые 2000 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "17",
                "name": "Масло в гидробаке и фильтрующий элемент гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.2,
                "description": "Замена гидравлического масла в гидробаке и замена фильтрующего элемента гидросистемы (РЭ стр. 4-74, 4-75)",
                "parts": [
                    {"name": "Гидравлическое масло Komatsu HO46-HM", "part_number": None, "brand": "Komatsu", "quantity": 340.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтрующий элемент гидробака", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "18",
                "name": "Сетчатый фильтр гидробака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Снятие, промывка в дизельном топливе и очистка сетчатого фильтра гидробака (РЭ стр. 4-76)",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Элемент сапуна картера двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтрующего элемента сапуна картера двигателя (РЭ стр. 4-77)",
                "parts": [
                    {"name": "Фильтрующий элемент сапуна картера ДВС", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Масло для переднего и заднего мостов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена трансмиссионного масла в картерах переднего и заднего мостов и колесных редукторах (РЭ стр. 4-78)",
                "parts": [
                    {"name": "Масло для мостов Komatsu AXO80", "part_number": None, "brand": "Komatsu", "quantity": 310.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "21",
                "name": "Фильтры рециркулирующего и наружного воздуха кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра рециркулирующего воздуха и фильтра наружного воздуха кондиционера (РЭ стр. 4-79)",
                "parts": [
                    {"name": "Фильтр наружного воздуха кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"},
                    {"name": "Фильтр рециркуляционного воздуха кондиционера", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "22",
                "name": "Сетчатый фильтр контура РРС",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Снятие и промывка сетчатого фильтра контура пропорционального гидроуправления РРС (РЭ стр. 4-79)",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Зарядный генератор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Снять ремень и проверить плавность вращения ротора и состояние подшипников генератора (РЭ стр. 4-80)",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Клапанные зазоры ДВС",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка и регулировка тепловых зазоров впускных и выпускных клапанов двигателя (РЭ стр. 4-80)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Тормозные диски (проверка износа)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.8,
                "description": "Проверка степени износа тормозных дисков рабочего тормоза (РЭ стр. 4-80)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Гидроаккумулятор РРС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка работоспособности и давления азота в гидроаккумуляторе контура РРС (РЭ стр. 4-80)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Хомуты и трубопроводы системы наддува ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить хомуты и герметичность шлангов между воздушным фильтром, турбонагнетателем и охладителем (РЭ стр. 4-80)",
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
        "title": "Техническое обслуживание через каждые 4000 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "28",
                "name": "Водяной насос (помпа) двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить зону вокруг водяного насоса на отсутствие утечек охлаждающей жидкости и люфта вала (РЭ стр. 4-81)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Стартер двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка износа щеток, коллектора и наличия консистентной смазки в подшипниках стартера (РЭ стр. 4-81)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Компрессор кондиционера",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка работоспособности, муфты и регулировка деталей компрессора кондиционера (РЭ стр. 4-81)",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Смазка карданных ведущих валов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.8,
                "description": "Смазка крестовин карданных валов: передний вал (2 точки), задний вал (2 точки), центральный вал (2 точки), верхний вал (2 точки) (РЭ стр. 4-82, 4-83)",
                "parts": [
                    {"name": "Пластичная смазка Komatsu G2-LI", "part_number": None, "brand": "Komatsu", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "32",
                "name": "Хомуты трубопроводов высокого давления ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка плотности затяжки болтов хомутов 1-20 топливопровода высокого давления и эластичности резины (РЭ стр. 4-84)",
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
        "title": "Техническое обслуживание через каждые 8000 мото/часов",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "33",
                "name": "Хомуты топливопровода высокого давления (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена хомутов на топливопроводе высокого давления ДВС (РЭ стр. 4-86)",
                "parts": [
                    {"name": "Комплект хомутов топливопроводов ВД", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "34",
                "name": "Защитные колпачки топливопровода (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена защитных колпачков топливопровода высокого давления (РЭ стр. 4-86)",
                "parts": [
                    {"name": "Комплект защитных колпачков топливопровода", "part_number": None, "brand": "Komatsu", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            },
            {
                "item_number": "35",
                "name": "Капитальный ремонт стартера и генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 3.5,
                "description": "Проведение капитального ремонта стартера и генератора у авторизованного дистрибьютора (РЭ стр. 4-86)",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_komatsu_wd600.py             -> yangi ishlarni qo'shadi
#   python import_komatsu_wd600.py --dry-run   -> faqat ko'rsatadi
#   python import_komatsu_wd600.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)