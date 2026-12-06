"""
БелАЗ 7419 va 7519 TXK reglamentlarini (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "БелАЗ"
MODELS_LIST = ["7419", "7519"]
CYCLE_HOURS = 1000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Техническое обслуживание № 1 каждые 250м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание № 1 каждые 250м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "14",
                "name": "Воздушные фильтра",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка, замена воздушных фильтров",
                "parts": [
                    {"name": "Воздушный фильтр", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Ремень привода вентилятора и компрессора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка натяжения ремней привода вентилятора и компрессора",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Болты крепления ГМП, карданных валов и главных передач",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Протяжка болтов крепления гидромеханической передачи, карданных валов и главных передач",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Крепление цилиндров, штанг, подвесок, сварочные швы, кронштейны",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка крепления цилиндров, штанг, подвесок, сварочных швов и кронштейнов",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Крепление колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Регулировка, протяжка крепления колёс",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Гидроцилиндр рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, крепёж гидроцилиндра рулевого управления",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Гайки крепления наконечников штока гидроцилиндра и сферической цапфы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, крепёж гаек наконечников штока гидроцилиндра и сферической цапфы",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Пневматический привод рабочей и стояночной тормозных систем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка на герметичность и работу пневматического привода",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Ход поршня цилиндра тормозного механизма колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, регулировка хода поршня цилиндра тормозного механизма колёс",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Влагоотделитель",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Промывка фильтра влагоотделителя",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Гайки крепления ресиверов и цилиндров тормозных систем",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Осмотр, протяжка гаек крепления ресиверов и цилиндров тормозных систем",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Ход поршня цилиндра торм. механизма стояночного тормоза",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, регулировка хода поршня цилиндра тормозного механизма стояночного тормоза",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Крепление генератора и реле регулятора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Подтяжка крепления генератора и реле регулятора",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Маслопроводы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить герметичность, подтяжка маслопроводов",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Шарниры реактивных штанг, вилки задней подвески",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шарниров реактивных штанг, вилок задней подвески (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "29",
                "name": "Центральный шарнир вилки задней подвески",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка центрального шарнира вилки задней подвески (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "30",
                "name": "Шкворень вилки задней подвески",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шкворня вилки задней подвески (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "31",
                "name": "Подтекание топлива, охлаждающей жидкости и масла",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, устранение подтеканий по соединениям труб и шлангов всех систем",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Давление воздуха в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка, корректировка давления воздуха в шинах",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Регулировочный рычаг стояночного тормоза",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка регулировочного рычага стояночного тормоза (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "34",
                "name": "Главная передача заднего моста (замена масла)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла в главной передаче заднего моста",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 35.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "35",
                "name": "Гидромеханическая передача (замена масла 1500 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла гидромеханической передачи",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 40.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "36",
                "name": "Смазочные работы согласно карте 16.1",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Выполнить смазочные работы согласно карте 16.1",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "37",
                "name": "Масло ДВС, масл. фильтра ДВС (200 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Замена масла ДВС и масляных фильтров",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "БелАЗ", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "38",
                "name": "Топливные фильтра",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена топливных фильтров",
                "parts": [
                    {"name": "Топливный фильтр", "part_number": None, "brand": "БелАЗ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Техническое обслуживание № 2 каждые 500м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание № 2 каждые 500м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "39",
                "name": "Маслозаборник, полнопоточный фильтр, сапун ГМП",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Промывка маслозаборника, полнопоточного фильтра, сапуна ГМП",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Стяжные болты резиновых втулок карданного вала",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтяжка стяжных болтов резиновых втулок карданного вала",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Схождение передних колёс",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Регулировка схождения передних колёс",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Цилиндры подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить зарядку цилиндров подвески",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Зазоры в шарнирах наконечников рулевых тяг и штока гидроцилиндра",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Отрегулировать зазоры в шарнирах наконечников рулевых тяг и штока гидроцилиндра рулевого управления",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "Люфт рулевого колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить люфт рулевого колеса",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить люфты тормозной системы, устранить неисправности",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Крепление маслопроводов к насосам",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, подтяжка, устранение утечек в маслопроводах к насосам",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Шлицевое соединение карданного вала ГМП",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала ГМП (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "49",
                "name": "Шлицевое соединение карданного вала заднего моста",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала заднего моста (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "50",
                "name": "Цилиндры подвески (смазка)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка цилиндров подвески (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "51",
                "name": "Втулки шкворней поворотных кулаков",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка втулок шкворней поворотных кулаков (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "52",
                "name": "Сферические шарниры тяг рулевого управления",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка сферических шарниров тяг рулевого управления (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "53",
                "name": "Подшипники вала разжимного кулака стояночного тормоза",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипников вала разжимного кулака стояночного тормоза (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "54",
                "name": "Подшипники вала разжимных кулаков рабочих тормозных механизмов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипников вала разжимных кулаков рабочих тормозов (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "55",
                "name": "Подтекание топлива, охлаждающей жидкости и масла",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, устранение подтеканий по соединениям труб и шлангов всех систем",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Фильтр регулятора давления воздуха",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Промывка фильтра регулятора давления воздуха",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Фильтр гидросистемы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена фильтра гидросистемы",
                "parts": [
                    {"name": "Гидравлический фильтр", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "58",
                "name": "Сапун бака гидравлики",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Промывка сапуна бака гидравлики",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Смазочные работы согласно карте 16.1 (ТО-500)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Выполнить смазочные работы согласно карте 16.1",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "60",
                "name": "Давление воздуха в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка, корректировка давления воздуха в шинах",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Опоры цилиндров опрокидывающего механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка опор цилиндров опрокидывающего механизма (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "62",
                "name": "Пальцы задних опор платформы",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка пальцев задних опор платформы (Схема 16.1)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "63",
                "name": "Зазоры в клапанном механизме",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Отрегулировать зазоры в клапанном механизме ДВС",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (Техническое обслуживание № 3 каждые 1000м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "Техническое обслуживание № 3 каждые 1000м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "64",
                "name": "Зазор в подшипниках ведущей шестерни главной передачи",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Осмотр, регулировка зазора в подшипниках ведущей шестерни главной передачи и дифференциала",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Зазор в подшипниках ступиц передней оси и заднего моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Регулировка зазоров в подшипниках ступиц передней и заднего моста",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Гайка крепления ведущей шестерни главной передачи",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Подтяжка гайки крепления ведущей шестерни главной передачи",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Осевой зазор в конических подшипниках",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Регулировка осевого зазора в конических подшипниках, согласующей передачи",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Подшипники ступиц передних колёс",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и замена смазки подшипников ступиц передних колес",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "69",
                "name": "Упорные шарикоподшипники поворотных кулаков",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка упорных шарикоподшипников поворотных кулаков",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "70",
                "name": "Шлицевые соединения карданного вала рулевого управления",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевых соединений карданного вала рулевого управления",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "71",
                "name": "Оси колодок рабочих тормозных механизмов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка осей колодок рабочих тормозных механизмов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "72",
                "name": "Подтекание топлива, охлаждающей жидкости и масла (ТО-1000)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, устранение утечек по соединениям труб и шлангов всех систем",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Выявление трещин в элементах несущих конструкций шасси",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр на наличие трещин в элементах несущих конструкций шасси",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек, устранение утечек в рукавах",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Момент затяжки резьбовых соединений ответственных узлов и агрегатов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.8,
                "description": "Проверка и затяжка резьбовых соединений крепления ответственных узлов и агрегатов",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Опрессовка, проверка на герметичность всасывающего тракта ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "При замене фильтрующего элемента, по необходимости",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Визуальное определение радиальных перемещений реактивных тяг",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр и замер радиальных перемещений реактивных тяг, поперечных балок и гидроцилиндров",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Визуальное определение радиальных перемещений реактивных тяг (повторно)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Дополнительный замер радиальных перемещений реактивных тяг",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Шарниры карданного вала заднего моста",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров карданного вала заднего моста",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "80",
                "name": "Давление воздуха в шинах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка, корректировка давления воздуха в шинах",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Оси роликов и ролики колодок тормозных механизмов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка осей роликов и роликов колодок тормозных механизмов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "82",
                "name": "Колёсная передача",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в колёсной передаче",
                "parts": [
                    {"name": "Трансмиссионное масло", "part_number": None, "brand": "CAT TO-4", "quantity": 30.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "83",
                "name": "Шарниры карданного вала ГМП",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шарниров карданного вала ГМП",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "84",
                "name": "Смазочные работы согласно карте 16.1 (ТО-1000)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Выполнить смазочные работы согласно карте 16.1",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_7519.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_7519.py --dry-run   -> faqat ko'rsatadi
#   python import_7519.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)
