"""
JOBLION 650B TXK reglamenti (faqat 50 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "JOBLION"
MODEL = "650B"
CYCLE_HOURS = 2000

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
                "item_number": "1",
                "name": "Винтовые соединения переднего и заднего вала трансмиссии",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Затяжка винтовых соединений переднего и заднего вала трансмиссии",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Уровень масла в усилителе тормозной системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла в усилителе тормозной системы",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Системы управления тормозами, стояночного тормоза и КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка работоспособности систем управления тормозами, стояночного тормоза и рычага переключения передач",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Смазываемые узлы, валы, втулки и точки сочленений",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смазка узлов, валов, втулок, точек сочленений шасси, рычагов ковша, валов трансмиссии, мостов, цилиндров рулевого управления",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "JOBLION", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Топливный бак (слив осадков)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Открытие сливной пробки внизу топливного бака для слива осадков и смеси воды и топлива",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Крепление болтов ободьев колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и затяжка крепления болтов ободьев колес",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Уровень масла переднего и заднего моста",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла переднего и заднего моста",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Элементы воздушного фильтра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и продувка элементов воздушного фильтра",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Давление в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка давления в шинах",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Уровень масла в ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Проверка уровня масла в ДВС. При необходимости долить свежее масло",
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
                "item_number": "11",
                "name": "Топливный фильтр (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливного фильтра",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "JOBLION", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "12",
                "name": "Масло и масляный фильтр двигателя (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла и масляного фильтра двигателя, отбор проб",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "JOBLION", "quantity": 18.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "JOBLION", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "13",
                "name": "Аккумуляторная батарея",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка уровня электролита в АКБ, доливка, очистка поверхности, смазка соединений вазелином",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Передний и задний мосты, кронштейны",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка отсутствия слабины, трещин сварных швов и крепежных изделий мостов",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Стояночный тормоз",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка степени износа стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Натяжение приводного ремня вентилятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка натяжения приводного ремня вентилятора",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Смазка штоков рабочих цилиндров",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Осмотр и смазка консистентной смазкой зеркал штоков цилиндров ковша, рычагов и рулевого управления",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "JOBLION", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "18",
                "name": "Зазор воздухозаборник двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка и регулировка зазора воздухозаборника двигателя",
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
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "19",
                "name": "Масло КПП и масляный фильтр коробки передач (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла и очистка/замена фильтра КПП",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 25.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Фильтр КПП", "part_number": None, "brand": "JOBLION", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Крепление болтов мостов и рамы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Протяжка крепежных болтов переднего и заднего моста и рамы агрегата",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Зазор стояночного тормоза",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка и регулировка зазора стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Тормозные диски основного и стояночного тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка степени износа тормозных дисков основного и стояночного тормоза",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1000 (1000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "23",
                "name": "Трансмиссионное масло переднего и заднего моста (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена трансмиссионного масла переднего и заднего моста",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "24",
                "name": "Масло гидросистемы и фильтра (замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла гидросистемы, фильтра гидросистемы, вентиляционного выхода КПП и ГТ",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 80.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "JOBLION", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "25",
                "name": "Усилитель тормозной системы (замена жидкости)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Проверка, очистка и замена тормозной жидкости усилителя тормозной системы",
                "parts": [
                    {"name": "Тормозная жидкость", "part_number": None, "brand": "Невская/КС", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "26",
                "name": "Топливный бак и фильтрующие элементы",
                "work_type": WorkType.CLEAN,
                "norm_hours": 1.0,
                "description": "Очистка и промывка топливного бака и фильтрующих элементов",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Зазор резьбовых соединений системы турбонаддува",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Регулировка и протяжка резьбовых соединений системы турбонаддува",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (2000 moto/soat)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "28",
                "name": "Диагностика двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.5,
                "description": "Диагностика двигателя в соответствии с его инструкцией по эксплуатации",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Диагностика коробки передач",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.5,
                "description": "Диагностика коробки передач",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Диагностика мостов, дифференциалов и редукторов",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.5,
                "description": "Диагностика переднего и заднего моста, дифференциалов и редукторов ступиц",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Диагностика рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Диагностика рулевого управления и рулевого клапана, регулировка угла поворота",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Проверка герметичности клапанов и рабочих цилиндров",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка герметичности многоцелевых клапанов и рабочих цилиндров, измерение рабочего давления",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Проверка трещин на рабочем приспособлении и сварных швах",
                "work_type": WorkType.CHECK,
                "norm_hours": 1.0,
                "description": "Проверка трещин на рабочем приспособлении и сварных швах, затяжки крепежа",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_joblion.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_joblion.py --dry-run   -> faqat ko'rsatadi
#   python import_joblion.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
