"""
Caterpillar (CAT) 990K og'ir frontal yuklagichi uchun TXK reglamentlarini 
(faqat 250 m/soat va undan yuqori: TXK-250, TXK-500, TXK-1000, TXK-1500, TXK-2000, 
 TXK-3000, TXK-6000, TXK-8000, TXK-12000, TXK-16000)
va sarflanuvchi materiallarni bazaga xavfsiz hamda dublikatsiz import qilish skripti.

Asos: CAT 990K Foydalanish va texnik xizmat ko'rsatish qo'llanmasi (РЭ).
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "CAT"
MODELS_LIST = ["990K"]
CYCLE_HOURS = 16000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (Har 250 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "Техническое обслуживание каждые 250 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "24",
                "name": "Аккумуляторная батарея (очистка)",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистить аккумуляторные батареи от пыли, грязи и следов окисления (РЭ стр. 148)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Аккумулятор или аккумуляторный кабель",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр, проверка надежности крепления и при необходимости замена кабелей (РЭ стр. 149)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Приводные ремни двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния приводных ремней на предмет износа, трещин и натяжения, при необходимости замена (РЭ стр. 149)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Тормозной гидроаккумулятор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка технического состояния тормозного аккумулятора (РЭ стр. 151)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Тормозная система (тест эффективности)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Провести функциональный тест рабочей и стояночной тормозной системы (РЭ стр. 151)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Уровень масла в дифференциале и бортовой передаче",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка уровня масла в мостах, дифференциале и бортовых передачах (РЭ стр. 166)",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Моторное масло и масляный фильтр двигателя",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.5,
                "description": "Замена моторного масла и масляного фильтра двигателя (РЭ стр. 182)",
                "parts": [
                    {"name": "Моторное масло Cat DEO-ULS 15W-40", "part_number": None, "brand": "Caterpillar", "quantity": 120.0, "unit": "litr", "consumable_type": "oil"},
                    {"name": "Масляный фильтр ДВС Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "31",
                "name": "Моторное масло ДВС (отбор проб S•O•S)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб моторного масла для анализа S•O•S (РЭ стр. 182)",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Шлицевая линия приводного вала (по центру)",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка центральной шлицевой линии приводного вала (РЭ стр. 168)",
                "parts": [
                    {"name": "Пластичная смазка Cat Ultra 5Moly", "part_number": None, "brand": "Caterpillar", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (Har 500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "Техническое обслуживание каждые 500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "37",
                "name": "Охлаждающая жидкость (отбор проб уровень 1)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб охлаждающей жидкости уровня 1 для анализа (РЭ стр. 162)",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Дифференциал и бортовые редукторы (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб масла дифференциала и бортовых редукторов (РЭ стр. 167)",
                "parts": []
            },
            {
                "item_number": "39",
                "name": "Рама и кузов (осмотр конструкции)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Визуальный осмотр несущей рамы, полурам и кузова на трещины и повреждения (РЭ стр. 187)",
                "parts": []
            },
            {
                "item_number": "40",
                "name": "Фильтр топливный грубой очистки (водоотделитель)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена фильтрующего элемента грубой очистки топлива / водоотделителя (РЭ стр. 196)",
                "parts": [
                    {"name": "Топливный фильтр грубой очистки Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "41",
                "name": "Фильтр топливный тонкой очистки",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена фильтра тонкой очистки топлива (вторичный фильтр) (РЭ стр. 197)",
                "parts": [
                    {"name": "Топливный фильтр тонкой очистки Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "42",
                "name": "Крышка топливного бака и сетчатый фильтр",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Очистка крышки топливного бака и сетчатого фильтра заливной горловины (РЭ стр. 199)",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Шланги и хомуты всех систем",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр шлангов и затяжка хомутов, при наличии повреждений — замена (РЭ стр. 205)",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Фильтр гидросистемы (слив корпуса гидровентилятора)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтра слива корпуса гидромотора вентилятора (РЭ стр. 213)",
                "parts": [
                    {"name": "Гидравлический фильтр слива вентилятора", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "45",
                "name": "Фильтр гидросистемы (пилот навесного оборудования)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтра пилотного контура навесного оборудования (РЭ стр. 214)",
                "parts": [
                    {"name": "Фильтр пилота навесного оборудования", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "46",
                "name": "Фильтр гидросистемы (слив корпуса насоса оборудования)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масляного фильтра слива корпуса насоса навесного оборудования (РЭ стр. 216)",
                "parts": [
                    {"name": "Фильтр слива корпуса насоса", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "47",
                "name": "Фильтр гидросистемы (навесное оборудование и вентилятор)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена фильтра навесного оборудования и гидравлического вентилятора (РЭ стр. 217)",
                "parts": [
                    {"name": "Фильтр гидросистемы рабочий", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "48",
                "name": "Фильтр гидросистемы (рулевое управление и слив насоса тормозов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена фильтра контура рулевого управления и слива тормозного насоса (РЭ стр. 219)",
                "parts": [
                    {"name": "Фильтр рулевого и тормозного контуров", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "49",
                "name": "Фильтр гидросистемы (рулевой пилот)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтра пилотной линии рулевого управления (РЭ стр. 218)",
                "parts": [
                    {"name": "Фильтр пилота рулевого управления", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "50",
                "name": "Фильтр гидросистемы (рулевое управление и тормоза)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.6,
                "description": "Замена масляного фильтра гидравлической системы рулевого управления и тормозов (РЭ стр. 220)",
                "parts": [
                    {"name": "Фильтр контура тормоза и руля", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "51",
                "name": "Масло гидросистемы оборудования и вентилятора (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб гидравлического масла контура оборудования и вентилятора (РЭ стр. 223)",
                "parts": []
            },
            {
                "item_number": "52",
                "name": "Масло гидросистемы рулевого и тормозного контуров (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб гидравлического масла контура рулевого управления и тормозов (РЭ стр. 224)",
                "parts": []
            },
            {
                "item_number": "53",
                "name": "Фильтр трансмиссионного масла",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена масляного фильтра трансмиссии (РЭ стр. 236)",
                "parts": [
                    {"name": "Трансмиссионный фильтр Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Трансмиссионное масло (отбор проб)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб трансмиссионного масла для анализа S•O•S (РЭ стр. 238)",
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
        "title": "Техническое обслуживание каждые 1000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "55",
                "name": "Шарнирно-сочлененные подшипники полурам",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Смазка шарнирно-сочлененных подшипников полурам (РЭ стр. 143)",
                "parts": [
                    {"name": "Пластичная смазка Cat Ultra 5Moly", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "56",
                "name": "Прижим аккумуляторных батарей",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Проверить и подтянуть прижимные крепления батарей (РЭ стр. 148)",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Подшипник промежуточной опоры приводного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка подшипника промежуточной опоры приводного вала (РЭ стр. 169)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Caterpillar", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "58",
                "name": "Карданные шарниры приводного вала",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.5,
                "description": "Смазка универсальных шарниров (крестовин) карданных валов (РЭ стр. 169)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Caterpillar", "quantity": 0.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "59",
                "name": "Конструкция защиты от опрокидывания (ROPS)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр и проверка момента затяжки болтов конструкции защиты ROPS (РЭ стр. 229)",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Масло трансмиссионное",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.8,
                "description": "Замена масла в коробке передач (трансмиссии) (РЭ стр. 234)",
                "parts": [
                    {"name": "Трансмиссионное масло Cat TDTO 30 (TO-4)", "part_number": None, "brand": "Caterpillar", "quantity": 170.0, "unit": "litr", "consumable_type": "oil"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IV. TXK-1500 (Har 1500 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1500",
        "hour": 1500,
        "title": "Техническое обслуживание каждые 1500 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 4,
        "works": [
            {
                "item_number": "61",
                "name": "Сапун картера двигателя",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка сапуна картерных газов двигателя (РЭ стр. 176)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # V. TXK-2000 (Har 2000 motochasda yoki har yili)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-2000",
        "hour": 2000,
        "title": "Техническое обслуживание каждые 2000 м/ч или ежегодно",
        "section_type": SectionType.RECURRING,
        "sort_order": 5,
        "works": [
            {
                "item_number": "62",
                "name": "Охлаждающая жидкость (отбор проб уровень-2)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Отбор проб охлаждающей жидкости уровня 2 для глубокого лабораторного анализа (РЭ стр. 163)",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Гаситель вибрации коленчатого вала (демпфер)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр состояния демпфера крутильных колебаний коленвала (РЭ стр. 164)",
                "parts": []
            },
            {
                "item_number": "64",
                "name": "Масло дифференциалов и бортовых передач",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.2,
                "description": "Замена масла в переднем и заднем дифференциалах и бортовых редукторах (РЭ стр. 164)",
                "parts": [
                    {"name": "Трансмиссионное масло мостов Cat FDAO / TDTO-50", "part_number": None, "brand": "Caterpillar", "quantity": 345.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "65",
                "name": "Масло насоса привода лестницы",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена масла в насосе электрогидравлического привода лестницы (РЭ стр. 170)",
                "parts": [
                    {"name": "Масло гидропривода лестницы", "part_number": None, "brand": "Caterpillar", "quantity": 10.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "66",
                "name": "Масло гидросистемы оборудования и вентилятора",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Замена гидравлического масла в контуре навесного оборудования и вентилятора (РЭ стр. 208)",
                "parts": [
                    {"name": "Гидравлическое масло Cat HYDO Advanced 10", "part_number": None, "brand": "Caterpillar", "quantity": 320.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "67",
                "name": "Масло гидросистемы рулевого управления и тормозов",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Замена гидравлического масла в контуре рулевого управления и тормозов (РЭ стр. 211)",
                "parts": [
                    {"name": "Гидравлическое масло Cat HYDO Advanced 10", "part_number": None, "brand": "Caterpillar", "quantity": 160.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "68",
                "name": "Предохранительный клапан гидробака",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка предохранительного клапана заливной горловины гидробака (РЭ стр. 225)",
                "parts": []
            },
            {
                "item_number": "69",
                "name": "Платформа и механизмы лестницы с электроприводом",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Смазка шарниров и направляющих лестницы доступа с электроприводом (РЭ стр. 227)",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Caterpillar", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "70",
                "name": "Ресивер-осушитель кондиционера",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.8,
                "description": "Замена ресивера-осушителя системы кондиционирования воздуха (РЭ стр. 228)",
                "parts": [
                    {"name": "Ресивер-осушитель кондиционера Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "71",
                "name": "Индикатор износа рабочего тормоза",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка индикатора остаточной толщины фрикционных дисков рабочего тормоза (РЭ стр. 231)",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VI. TXK-3000 (Har 3000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-3000",
        "hour": 3000,
        "title": "Техническое обслуживание каждые 3000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 6,
        "works": [
            {
                "item_number": "72",
                "name": "Электронные насос-форсунки (инжекторы)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка параметров и регулировка электронных насос-форсунок двигателя",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Зазор рабочего поршня тормоза двигателя (Jake Brake)",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.0,
                "description": "Осмотр и регулировка зазора поршня компрессионного моторного тормоза",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Опоры двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр резинометаллических амортизационных опор двигателя",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Зазор клапанов двигателя",
                "work_type": WorkType.ADJUST,
                "norm_hours": 1.5,
                "description": "Проверка и регулировка тепловых зазоров впускных и выпускных клапанов двигателя",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Ротаторы клапанов двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр механизма вращения (ротаторов) клапанов",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VII. TXK-6000 (Har 6000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-6000",
        "hour": 6000,
        "title": "Техническое обслуживание каждые 6000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 7,
        "works": [
            {
                "item_number": "78",
                "name": "Генератор переменного тока",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр щеточного узла, подшипников и электрических контактов генератора",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Присадка-удлинитель охлаждающей жидкости (Cat ELC Extender)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Добавление присадки-удлинителя антифриза Cat ELC Extender в систему охлаждения",
                "parts": [
                    {"name": "Присадка Cat ELC Extender", "part_number": None, "brand": "Caterpillar", "quantity": 5.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "80",
                "name": "Водяной насос (помпа) двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр водяного насоса на предмет утечек через дренаж и люфта подшипников",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Пусковой двигатель (стартер)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр тягового реле, контактов и проверка работоспособности стартера",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Турбокомпрессор",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Осмотр турбокомпрессора, проверка радиального и осевого люфтов ротора, отсутствие утечек масла",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # VIII. TXK-8000 (Har 8000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-8000",
        "hour": 8000,
        "title": "Техническое обслуживание каждые 8000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 8,
        "works": [
            {
                "item_number": "83",
                "name": "Компоненты двигателя (плановая ревизия и восстановление)",
                "work_type": WorkType.CHECK,
                "norm_hours": 3.0,
                "description": "Углубленная проверка и плановое восстановление/замена навесных узлов двигателя",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # IX. TXK-12000 (Har 12000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-12000",
        "hour": 12000,
        "title": "Техническое обслуживание каждые 12000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 9,
        "works": [
            {
                "item_number": "84",
                "name": "Охлаждающая жидкость Cat ELC (полная замена)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.5,
                "description": "Полная замена охлаждающей жидкости увеличенного срока службы Cat ELC с промывкой",
                "parts": [
                    {"name": "Охлаждающая жидкость Cat ELC", "part_number": None, "brand": "Caterpillar", "quantity": 210.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "85",
                "name": "Топливные трубопроводы и шланги",
                "work_type": WorkType.REPLACE,
                "norm_hours": 2.0,
                "description": "Плановая замена гибких топливопроводов и шлангов высокого давления",
                "parts": [
                    {"name": "Комплект топливопроводов Cat", "part_number": None, "brand": "Caterpillar", "quantity": 1.0, "unit": "dona", "consumable_type": "other"}
                ]
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # X. TXK-16000 (Har 16000 motochasda)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-16000",
        "hour": 16000,
        "title": "Техническое обслуживание каждые 16000 м/ч",
        "section_type": SectionType.RECURRING,
        "sort_order": 10,
        "works": [
            {
                "item_number": "86",
                "name": "Компоненты двигателя (капитальный ремонт / замена компонентов)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 8.0,
                "description": "Плановое снятие, капитальный ремонт или замена на восстановленные заводские компоненты ДВС",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORTNI ISHGA TUSHIRISH
#   python import_cat_990k.py             -> yangi ishlarni qo'shadi
#   python import_cat_990k.py --dry-run   -> faqat ko'rsatadi
#   python import_cat_990k.py --update    -> mavjud ishlarni yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, MODELS_LIST, SECTIONS_DATA, CYCLE_HOURS)