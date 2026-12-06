"""
БелАЗ-7613 TXK reglamenti (faqat 250, 500, 1000 moto/soat asosida) va
Sarflanuvchi materiallarni bazaga xavfsiz va dublikatsiz import qilish skripti.
"""

from app.models import SectionType, WorkType
from app.services.reglament_import import run_import

# ═════════════════════════════════════════════════════════════════
# SOZLAMALAR
# ═════════════════════════════════════════════════════════════════
MANUFACTURER = "БелАЗ"
MODEL = "7613"
CYCLE_HOURS = 1000

SECTIONS_DATA = [
    # ─────────────────────────────────────────────────────────────
    # I. TXK-250 (III. Первое техническое обслуживание - 250 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-250",
        "hour": 250,
        "title": "III. Первое техническое обслуживание (250 м/ч)",
        "section_type": SectionType.RECURRING,
        "sort_order": 1,
        "works": [
            {
                "item_number": "1",
                "name": "Мойка самосвала",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Мойку выполнять согласно схемы мойки, только при установленных чехлах. Изолировать сапуны от попадания воды",
                "parts": []
            },
            {
                "item_number": "2",
                "name": "Масло ДВС (ТО-250)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.0,
                "description": "Отбор проб масла, освежение и замена масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "БелАЗ", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "3",
                "name": "Топливный фильтр (легкосъемный патронного типа, фильтр RACOR)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Проверка, замена топливного фильтра и фильтра RACOR, проверка подогревателя",
                "parts": [
                    {"name": "Топливный фильтр / RACOR", "part_number": None, "brand": "БелАЗ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "4",
                "name": "Уровень концентрации присадки SCA в охлаждающей жидкости",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте концентрацию присадки SCA, при необходимости долить жидкость SCA",
                "parts": [
                    {"name": "Охлаждающая присадка (SCA)", "part_number": None, "brand": "CAT/БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "5",
                "name": "Фильтр масляный на КТА-50",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Замена масляного фильтра на двигателе КТА-50",
                "parts": [
                    {"name": "Масляный фильтр КТА-50", "part_number": None, "brand": "Cummins/БелАЗ", "quantity": 2.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "6",
                "name": "Фильтр Eliminator",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка давления фильтра Eliminator перед заменой масла",
                "parts": [
                    {"name": "Фильтр Eliminator", "part_number": "CS41018", "brand": "Fleetguard", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "7",
                "name": "Турбонагнетатель ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние крепления болтов улитки ТК и наличие утечек масла",
                "parts": []
            },
            {
                "item_number": "8",
                "name": "Корпус и фильтрующие элементы всасывающего тракта",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистка, проверка, замена элементов всасывающего тракта",
                "parts": [
                    {"name": "Воздушный фильтр ДВС", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "9",
                "name": "Приводной ремень вентилятора охлаждения",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, регулировка приводного ремня вентилятора охлаждения",
                "parts": []
            },
            {
                "item_number": "10",
                "name": "Приводной ремень генератора",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Проверка, регулировка приводного ремня генератора",
                "parts": []
            },
            {
                "item_number": "11",
                "name": "Шланги, ремни и хомуты ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осматривайте шланги системы смазки и системы охлаждения на отсутствие утечек",
                "parts": []
            },
            {
                "item_number": "12",
                "name": "Вентилятор охлаждения",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверьте вентилятор на отсутствие трещин, ослабленных заклепок, погнутых или ослабленных лопастей",
                "parts": []
            },
            {
                "item_number": "13",
                "name": "Привод управления подачей топлива",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Педаль привода должна перемещаться свободно, без заеданий",
                "parts": []
            },
            {
                "item_number": "14",
                "name": "Элементы воздушного охлаждения ТЭП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Рукава и патрубки должны быть надежно закреплены",
                "parts": []
            },
            {
                "item_number": "15",
                "name": "Кабели, проводка ТЭП и низковольтного электрооборудования",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Провода и кабели должны быть надежно закреплены, без повреждения изоляции",
                "parts": []
            },
            {
                "item_number": "16",
                "name": "Карданный вал привода охлаждения ТЭП, насоса гидравлической системы и рулевого механизма",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Проверить люфты, смазка, затяжка болтов карданного вала",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 0.3, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "17",
                "name": "Редуктор мотор-колёс",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.5,
                "description": "Очистить магниты в сливных трубках редукторов от металлической пыли, смазка",
                "parts": []
            },
            {
                "item_number": "18",
                "name": "Масло редуктора мотор-колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Отбор проб масла редуктора мотор-колеса",
                "parts": []
            },
            {
                "item_number": "19",
                "name": "Воздушный фильтр (сапун) РМК",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Разобрать упор-сапуны редукторов электромотор-колес и промыть набивку фильтров",
                "parts": []
            },
            {
                "item_number": "20",
                "name": "Воздушный фильтр (сапун) гидравлической системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Произвести тщательный осмотр на наличие повреждений и засоренности",
                "parts": []
            },
            {
                "item_number": "21",
                "name": "Рабочая и стояночная тормозная система",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверить крепление механизмов рабочей и стояночной тормозных систем, износ накладок",
                "parts": []
            },
            {
                "item_number": "22",
                "name": "Рукава и шланги объединенной гидросистемы и внешних систем двигателя",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить целостность рукавов и шлангов, подтянуть ослабшие крепления",
                "parts": []
            },
            {
                "item_number": "23",
                "name": "Сварочные швы всех кронштейнов и лонжерона",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Трещины сварочных швов деталей подвески и передней оси не допускаются",
                "parts": []
            },
            {
                "item_number": "24",
                "name": "Гайки на конусных пальцах цилиндров поворота",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Протяжка гаек на конусных пальцах цилиндров поворота (момент затяжки 500-700 Н.м)",
                "parts": []
            },
            {
                "item_number": "25",
                "name": "Болты крепления пальцев тяги рулевой трапеции",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Протяжка болтов крепления пальцев тяги рулевой трапеции (момент затяжки 350-430 Н.м)",
                "parts": []
            },
            {
                "item_number": "26",
                "name": "Гайки клеммовых соединений наконечников цилиндров поворота",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Протяжка клеммовых соединений наконечников цилиндров поворота (момент 110-140 Н.м)",
                "parts": []
            },
            {
                "item_number": "27",
                "name": "Гайки шпилек крепления рычагов рулевой трапеции",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Протяжка шпилек крепления рычагов рулевой трапеции (момент затяжки 800-1000 Н.м)",
                "parts": []
            },
            {
                "item_number": "28",
                "name": "Гайки крепления передних и задних колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.6,
                "description": "Протяжка гаек крепления колес (передних 1150-1300 Н.м, задних 800-900 Н.м)",
                "parts": []
            },
            {
                "item_number": "29",
                "name": "Аккумуляторные батареи",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, зачистка, зарядка аккумуляторных батарей",
                "parts": []
            },
            {
                "item_number": "30",
                "name": "Генератор 5GTA22",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка состояния, зазор и усилие пружины щеткодержателя генератора",
                "parts": []
            },
            {
                "item_number": "31",
                "name": "Главный шкаф управления GE",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка шкафа управления с помощью пылесоса, проверка контактов и реле",
                "parts": []
            },
            {
                "item_number": "32",
                "name": "Блок управления БУ-1.2",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока, отсутствие сколов и трещин",
                "parts": []
            },
            {
                "item_number": "33",
                "name": "Блок электронных ключей БЭК-5.2",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока БЭК-5.2",
                "parts": []
            },
            {
                "item_number": "34",
                "name": "Блок переключения режимов работы БПРР-1.2",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока БПРР-1.2",
                "parts": []
            },
            {
                "item_number": "35",
                "name": "Блок управления мощностью БУМ-1.2, БУМ-3.2",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока БУМ",
                "parts": []
            },
            {
                "item_number": "36",
                "name": "Блок управления тиристорами БУТ-1.2",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока БУТ-1.2",
                "parts": []
            },
            {
                "item_number": "37",
                "name": "Блок управления возбуждением генератора БУВГ-02",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка состояния деталей блока БУВГ-02",
                "parts": []
            },
            {
                "item_number": "38",
                "name": "Автоматическая система смазки",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.4,
                "description": "Заправку резервуара производить только через заправочный ниппель, проверка дозаторов",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 3.0, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "39",
                "name": "ЦПЗМ, ЦППМ, шарниры всех подвесок, пальцы рулевой тяги",
                "work_type": WorkType.LUBRICATE,
                "norm_hours": 0.6,
                "description": "Замеры люфта подшипникового узла индикатором, принудительная смазка всех точек",
                "parts": [
                    {"name": "Пластичная смазка", "part_number": None, "brand": "Литол-24", "quantity": 1.5, "unit": "kg", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "40",
                "name": "Шины",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, корректировка давления и замер высоты протектора шины",
                "parts": []
            },
            {
                "item_number": "41",
                "name": "Система контроля давления в шине Pressure Pro",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка работоспособности системы визуального контроля и проверки показаний давления",
                "parts": []
            },
            {
                "item_number": "42",
                "name": "Цилиндр подвески",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка затяжки гаек крепления шаровых опор задних подвесок (1800-2000 Н.м), уровня масла, зарядки азотом",
                "parts": []
            },
            {
                "item_number": "43",
                "name": "Вентилятор охлаждения ТЭП",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка, смазка и центровка вентилятора охлаждения ТЭП",
                "parts": []
            },
            {
                "item_number": "44",
                "name": "Кронштейны крепления вентилятора охлаждения ТЭП",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Проверить надежность крепления кронштейнов, при необходимости подтянуть",
                "parts": []
            },
            {
                "item_number": "45",
                "name": "СКЗ и Т (система контроля загрузки и топлива)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверка наличия информационных сигналов системы СКЗ и Т",
                "parts": []
            },
            {
                "item_number": "46",
                "name": "Система очистки воздуха СОB-2М",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.4,
                "description": "Очистка и обслуживание системы очистки воздуха СОB-2М",
                "parts": []
            },
            {
                "item_number": "47",
                "name": "Система обогрева и кондиционирования воздуха",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить эффективность работы системы обогрева или кондиционирования",
                "parts": []
            },
            {
                "item_number": "48",
                "name": "Механизм ограничения подъёма кузовной платформы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Отрегулировать срабатывание концевика механизма ограничения подъема кузова",
                "parts": []
            },
            {
                "item_number": "49",
                "name": "Прием-передача радиосигналов",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить работоспособность и устойчивый прием радиосигналов",
                "parts": []
            },
            {
                "item_number": "50",
                "name": "Хомуты крепления гидроаккумуляторов рулевой и тормозной системы",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.3,
                "description": "Визуальный осмотр хомутов, при необходимости протянуть или заменить",
                "parts": []
            },
            {
                "item_number": "51",
                "name": "Емкость воды",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.2,
                "description": "Осмотр емкости воды на наличие трещин или утечек",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # II. TXK-500 (IV. Второе техническое обслуживание - 500 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-500",
        "hour": 500,
        "title": "IV. Второе техническое обслуживание (500 м/ч)",
        "section_type": SectionType.RECURRING,
        "sort_order": 2,
        "works": [
            {
                "item_number": "52",
                "name": "Масло ДВС (ТО-500)",
                "work_type": WorkType.REPLACE,
                "norm_hours": 1.2,
                "description": "Отбор проб масла и замена масла ДВС",
                "parts": [
                    {"name": "Моторное масло ДВС", "part_number": None, "brand": "БелАЗ", "quantity": 150.0, "unit": "litr", "consumable_type": "oil"}
                ]
            },
            {
                "item_number": "53",
                "name": "Центрифуга фильтра Eliminator",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.6,
                "description": "Очистка отложений центрифуги фильтра Eliminator",
                "parts": [
                    {"name": "Фильтр Eliminator", "part_number": "CS41018", "brand": "Fleetguard", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "54",
                "name": "Фильтр охлаждающей жидкости",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.4,
                "description": "Установка и замена фильтра охлаждающей жидкости",
                "parts": [
                    {"name": "Фильтр охлаждающей жидкости", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "55",
                "name": "Трубка сапуна картера",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Очистка внутренних частей трубок сапуна картера, проверка на отсутствие трещин",
                "parts": []
            },
            {
                "item_number": "56",
                "name": "Крепления всех агрегатов к двигателю, ГПА, радиаторов",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и протяжка креплений агрегатов к двигателю и радиаторов системы охлаждения",
                "parts": []
            },
            {
                "item_number": "57",
                "name": "Торсионный вал, Солнечная шестерня РМК",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Извлечь торсионный вал в сборе с солнечной шестерней и проверить визуально",
                "parts": []
            },
            {
                "item_number": "58",
                "name": "Вращение рулевого колеса",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверить частоту вращения рулевого колеса в крайних положениях (не более 6 об/мин)",
                "parts": []
            },
            {
                "item_number": "59",
                "name": "Болты крепления РМК к картеру заднего моста",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и подтяжка болтов крепления РМК (момент затяжки 500-550 Н.м)",
                "parts": []
            },
            {
                "item_number": "60",
                "name": "Болты крепления пальцев штанги передней подвески",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Проверка и подтяжка болтов пальцев штанги передней подвески (момент 1240-1531 Н.м)",
                "parts": []
            },
            {
                "item_number": "61",
                "name": "Сварные соединения рамы и платформы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Осмотр сварных соединений рамы и платформы на наличие трещин",
                "parts": []
            },
            {
                "item_number": "62",
                "name": "Зарядка газовая цилиндров подвески, гидравлики",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Проверка и зарядка пневмогидроаккумуляторов газовой полостью",
                "parts": []
            },
            {
                "item_number": "63",
                "name": "Фильтр в масляном баке, напорной линии насоса, воздушный фильтр бака",
                "work_type": WorkType.REPLACE,
                "norm_hours": 0.5,
                "description": "Замена фильтрующих элементов гидросистемы",
                "parts": [
                    {"name": "Фильтр гидравлического бака", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "64",
                "name": "Масло объединенной гидравлической системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Отбор проб и фильтрование масла гидравлической системы",
                "parts": []
            },
            {
                "item_number": "65",
                "name": "Ролик педали, толкателя крана управления рабочей тормозной системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Проверка плотности прилегания ролика педали к толкателю",
                "parts": []
            },
            {
                "item_number": "66",
                "name": "Аккумуляторные батареи (ТО-500)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Подтянуть крепления наконечников, проверить уровень электролита и подзарядить",
                "parts": []
            },
            {
                "item_number": "67",
                "name": "Приборы освещения и световой сигнализации",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.3,
                "description": "Выполнить операцию по регулировке света фар",
                "parts": []
            },
            {
                "item_number": "68",
                "name": "Фильтр воздухозаборника кабины",
                "work_type": WorkType.CLEAN,
                "norm_hours": 0.3,
                "description": "Обслуживание фильтрующего элемента воздухозаборника кабины",
                "parts": [
                    {"name": "Фильтр воздухозаборника кабины", "part_number": None, "brand": "БелАЗ", "quantity": 1.0, "unit": "dona", "consumable_type": "filter"}
                ]
            },
            {
                "item_number": "69",
                "name": "Узел динамического замедления GE",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.6,
                "description": "Проверка и очистка узла динамического замедления GE",
                "parts": []
            }
        ]
    },

    # ─────────────────────────────────────────────────────────────
    # III. TXK-1000 (V. Третье техническое обслуживание - 1000 м/ч)
    # ─────────────────────────────────────────────────────────────
    {
        "txk_type": "TXK-1000",
        "hour": 1000,
        "title": "V. Третье техническое обслуживание (1000 м/ч)",
        "section_type": SectionType.RECURRING,
        "sort_order": 3,
        "works": [
            {
                "item_number": "70",
                "name": "Болты крепления тяговых электродвигателей к редукторам",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Протяжка болтов крепления тяговых электродвигателей (момент 800-1000 Н.м)",
                "parts": []
            },
            {
                "item_number": "71",
                "name": "Болты крепления пальца центрального шарнира передней подвески",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Протяжка болтов центрального шарнира передней подвески (момент 1240-1531 Н.м)",
                "parts": []
            },
            {
                "item_number": "72",
                "name": "Болты крепления кронштейнов цилиндров передней подвески",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Протяжка болтов кронштейнов цилиндров передней подвески (момент 814-1006 Н.м)",
                "parts": []
            },
            {
                "item_number": "73",
                "name": "Гайка крепления пальца центрального шарнира задней подвески",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Протяжка гайки центрального шарнира задней подвески (момент 1800-2000 Н.м)",
                "parts": []
            },
            {
                "item_number": "74",
                "name": "Болты крепления корпусов тормозных механизмов передних колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.5,
                "description": "Протяжка корпусов тормозных механизмов передних колес (момент 2000-2400 Н.м)",
                "parts": []
            },
            {
                "item_number": "75",
                "name": "Гайки крепления тормозных механизмов задних колес",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Протяжка гаек тормозных механизмов задних колес (момент 370-450 Н.м)",
                "parts": []
            },
            {
                "item_number": "76",
                "name": "Крепление кабины, элементов оперения, контроллеров",
                "work_type": WorkType.ADJUST,
                "norm_hours": 0.4,
                "description": "Подтянуть крепление кабины, элементов оперения, ходового и тормозного контроллеров",
                "parts": []
            },
            {
                "item_number": "77",
                "name": "Состояние резиновых амортизаторов дизель-генератора",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить состояние резиновых амортизаторов, при отслоении заменить",
                "parts": []
            },
            {
                "item_number": "78",
                "name": "Централизованная автоматическая система смазки",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.4,
                "description": "Проверить работоспособность насосных элементов ЦАСС",
                "parts": []
            },
            {
                "item_number": "79",
                "name": "Генератор 5GTA22 (ТО-1000)",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Очистка сетки воздухозаборника, проверка колец и выводов возбуждения",
                "parts": []
            },
            {
                "item_number": "80",
                "name": "Тестирование ДВС",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Производится на участке диагностики согласно тест-карты 1000 м/ч",
                "parts": []
            },
            {
                "item_number": "81",
                "name": "Тестирование объединенной гидравлической системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Производится на участке диагностики согласно тест-карты 1000 м/ч",
                "parts": []
            },
            {
                "item_number": "82",
                "name": "Тестирование электрической системы",
                "work_type": WorkType.CHECK,
                "norm_hours": 0.5,
                "description": "Производится на участке диагностики согласно тест-карты 1000 м/ч",
                "parts": []
            }
        ]
    }
]


# ═════════════════════════════════════════════════════════════════
# IMPORT — mantiq yagona joyda: app/services/reglament_import.py
#   python import_7613.py             -> yangi ishlarni qo'shadi (mavjudlari o'zgarmaydi)
#   python import_7613.py --dry-run   -> faqat ko'rsatadi
#   python import_7613.py --update    -> mavjud ishlarni ham fayldagidek yangilaydi
# ═════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)
