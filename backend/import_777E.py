"""
CAT 777E TXK reglamenti (faqat 250 m/ч va undan yuqori moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODEL = "777E"
CYCLE_HOURS = 4000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. Dastlabki 250 soatlik ishlar (Начальные 250 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250-Dastlabki",
        "hour": 250,
        "title": "Начальное техническое обслуживание через первые 250 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Масляный фильтр (растормаживание стояночного тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза (первые 250 м/ч)",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Масляный фильтр (слив из корпуса насоса рулевого управления)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра слива из корпуса насоса рулевого управления",
                "parts": [
                    {"name": "Фильтр слива насоса рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "3",
                "name": "Масляный фильтр (рулевое управление)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масляный фильтр (гидротрансформатор)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидротрансформатора",
                "parts": [
                    {"name": "Фильтр гидротрансформатора (ГТ)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "5",
                "name": "Масляный фильтр (коробка передач)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра коробки передач",
                "parts": [
                    {"name": "Фильтр КПП", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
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
        "title": "Техническое обслуживание через каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "1",
                "name": "Ремни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка, замена приводных ремней",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Присадка к охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Добавка присадки к охлаждающей жидкости",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Осушитель кондиционера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Осмотр осушителя кондиционера",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Подшипники качания моста",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка подшипников качания моста",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка тормозной системы",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Уровень масла в дифференциалах и бортовых передачах",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка уровня масла в дифференциалах и бортовых передачах",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Шлицевые соединения карданных валов",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевых соединений карданных валов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "8",
                "name": "Моторное масло и масляный фильтр",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Замена моторного масла и масляного фильтра ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "CAT DEO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Масло ДВС, охлаждающая жидкость (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла ДВС и охлаждающей жидкости",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Подшипники цилиндра рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипников цилиндра рулевого механизма",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "11",
                "name": "Давление в шинах, высота протектора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шин",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Гидравлические и пневматические рукава",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр, выявление утечек, устранение утечек рукавов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. Dastlabki 500 soatlik ishlar (Начальные 500 м/ч & После первых 500 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500-Dastlabki",
        "hour": 500,
        "title": "Техническое обслуживание после первых 500 моточасов",
        "section_type": SectionType.INITIAL,
        "sort_order": 3,
        "works": [
            {
                "item_number": "1",
                "name": "Электронные насос-форсунки (Начальные 500 м/ч)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.2,
                "description": "Осмотр и регулировка электронных насос-форсунок (после первых 500 м/ч)",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Вращатели клапанов двигателя (Начальные 500 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр вращателей клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Рама и кузовные подушки (Начальные 500 м/ч)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистка и осмотр рамы и кузовных подушек",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Охлаждающая жидкость системы охлаждения (уровень 2, отбор после 500 м/ч)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб уровня 2 охлаждающей жидкости системы охлаждения",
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
        "title": "Техническое обслуживание через каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "1",
                "name": "Проба (уровень 1) охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор пробы уровня 1 охлаждающей жидкости системы охлаждения",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Дифференциал и бортовые редукторы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых редукторов",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Двигатель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб масла двигателя",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Масло ступиц передних колес",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Отбор проб масла ступиц передних колес",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Масло в объединенном баке систем механизма подъема, гидротрансформатора и тормозов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла объединенного бака",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Масло системы рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла системы рулевого управления",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Масло ГТ и КПП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла гидротрансформатора и КПП",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Осушитель воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка осушителя воздуха",
                "parts": []
            },
            {
                "item_number": "9",
                "name": "Ремни",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, регулировка и замена ремней",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Шлицевое соединение карданного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицевого соединения карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "11",
                "name": "Сапун картер двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка сапуна картера двигателя",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Подшипник привода вентилятора и шкив натяжения ремня",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка подшипника привода вентилятора и шкива натяжения",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.2, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "13",
                "name": "Рама (очистка и осмотр)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка и осмотр рамы",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Фильтр грубой очистки топлива (влагоотделитель)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена фильтра грубой очистки топлива",
                "parts": [
                    {"name": "Фильтр грубой очистки топлива (сепаратор)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "15",
                "name": "Топливный фильтр тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.3,
                "description": "Замена топливного фильтра тонкой очистки",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "16",
                "name": "Крышки наливной горловины и сетчатый фильтр топливного бака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышек наливной горловины и сетчатого фильтра топливного бака",
                "parts": []
            },
            {
                "item_number": "17",
                "name": "Масляный фильтр (растормаживание стояночного тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "18",
                "name": "Масляный фильтр (силовая передача)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра силовой передачи",
                "parts": [
                    {"name": "Фильтр силовой передачи", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "19",
                "name": "Масляный фильтр (рулевое управление)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "20",
                "name": "Сетчатый фильтр (коробка передач)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка сетчатого фильтра коробки передач",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Цилиндры подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка цилиндров подвески",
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
        "title": "Техническое обслуживание через каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "1",
                "name": "Влагопоглотитель воздухоосушителя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена влагопоглотителя воздухоосушителя",
                "parts": [
                    {"name": "Влагопоглотитель осушителя", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Аккумуляторная батарея или кабель аккумуляторной батареи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замена аккумуляторной батареи или кабеля",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Сапун (дифференциал и бортовая передача)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена сапунов дифференциала и бортовой передачи",
                "parts": [
                    {"name": "Сапун бортовой передачи", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Рама и кузов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр рамы и кузова",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Рама, кузовные подушки, кузов",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистка и осмотр рамы, кузовных подушек и кузова",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Масляный фильтр (растормаживание стояночного тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра растормаживания стояночного тормоза",
                "parts": [
                    {"name": "Фильтр растормаживания", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Масляный фильтр (рулевое управление)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра рулевого управления",
                "parts": [
                    {"name": "Фильтр рулевого управления", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "8",
                "name": "Масляный фильтр (гидротрансформатор)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра гидротрансформатора",
                "parts": [
                    {"name": "Фильтр гидротрансформатора (ГТ)", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Конструкция для защиты оператора при опрокидывании машины (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр защитной конструкции ROPS",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Подвеска сиденья",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Осмотр и смазка подвески сиденья",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Рабочие тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр, проверка работы рабочих тормозов",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Рычажный механизм рулевого управления",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и замер рычажного механизма рулевого управления",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Масло коробки передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в коробке передач",
                "parts": [
                    {"name": "Трансмиссионное масло КПП", "part_number": None, "brand": "CAT TO-4", "quantity": 100.0, "unit": "litr", "consumable_type": "oil"}
                ]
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
                "item_number": "1",
                "name": "Гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка гидроаккумулятора",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Зазор пальца упора дифференциала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка и замер зазора пальца упора дифференциала",
                "parts": []
            },
            {
                "item_number": "3",
                "name": "Осушитель кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена осушителя кондиционера",
                "parts": [
                    {"name": "Осушитель кондиционера", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Масло дифференциала и бортовых передачах",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена масла в дифференциалах и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Предохранительный клапан маслобака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана маслобака",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Масло в гидравлической системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в гидравлической системе",
                "parts": [
                    {"name": "Гидравлическое масло", "part_number": None, "brand": "CAT HYDO", "quantity": 300.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "7",
                "name": "Шлицы центрального привода вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Смазка шлицев центрального привода вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "CAT", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "8",
                "name": "Масло в системе рулевого управления и тормозной системе",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена масла в системе рулевого управления и тормозной системе",
                "parts": [
                    {"name": "Гидравлическое масло рулевого управления", "part_number": None, "brand": "CAT HYDO", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-3000 (3000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание через каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "1",
                "name": "Охлаждающая жидкость системы охлаждения, термостат",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена охлаждающей жидкости и термостата",
                "parts": [
                    {"name": "Антифриз (охлаждающая жидкость)", "part_number": None, "brand": "CAT ELC", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Термостат ДВС", "part_number": None, "brand": "CAT", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "2",
                "name": "Экстендер для охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Добавка экстендера для охлаждающей жидкости",
                "parts": [
                    {"name": "Экстендер антифриза ELC", "part_number": None, "brand": "CAT", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Герметичная крышка системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и замена герметичной крышки системы охлаждения",
                "parts": []
            },
            {
                "item_number": "4",
                "name": "Предохранительный клапан системы охлаждения",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка предохранительного клапана системы охлаждения",
                "parts": []
            },
            {
                "item_number": "5",
                "name": "Виброгаситель коленвала",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр виброгасителя коленвала",
                "parts": []
            },
            {
                "item_number": "6",
                "name": "Масло пальцев шарнира гидроцилиндра наклона",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.3,
                "description": "Замена масла / смазка пальцев шарнира гидроцилиндра наклона",
                "parts": []
            },
            {
                "item_number": "7",
                "name": "Опоры ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр опор ДВС",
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
        "title": "Техническое обслуживание через каждые 4000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "1",
                "name": "Зазоры клапанов ДВС, вращателей",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Осмотр, проверка замер, регулировка зазоров клапанов и вращателей ДВС",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Масло в дифференциалах и бортовых передачах (4000 м/ч)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена масла в дифференциалах и бортовых передачах",
                "parts": [
                    {"name": "Трансмиссионное масло мостов", "part_number": None, "brand": "CAT TO-4", "quantity": 250.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-6000 (6000 moto/soat - SectionType.RECURRING)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание через каждые 6000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "1",
                "name": "Охлаждающая жидкость с увеличенным сроком службы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена охлаждающей жидкости с увеличенным сроком службы",
                "parts": [
                    {"name": "Антифриз CAT ELC", "part_number": None, "brand": "CAT ELC", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "2",
                "name": "Водяной насос ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Осмотр водяного насоса ДВС",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_777E.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_777E.py --dry-run   -> faqat ko'rsatadi
#   python import_777E.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
