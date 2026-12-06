import logging
import pyodbc
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Machine, MotoHoursReading

log = logging.getLogger(__name__)

# Kirill -> lotin o'xshash harflar
_CYR2LAT = str.maketrans({
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X", "У": "Y",
})


def norm_gar(value) -> str:
    """Garaj raqamini solishtirish uchun yagona ko'rinishga keltiradi."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    s = str(value).strip().upper().replace(" ", "").replace("\u00a0", "")
    s = s.translate(_CYR2LAT)
    if s.isdigit():
        s = s.lstrip("0") or "0"
    return s


MSSQL_QUERY = """
WITH ranked AS (
    SELECT
        [ГарНомер], [Площадка], [ЗаездМЧ], [НаработкаМЧ],
        [ВремяВыезда], [КодСмены], [Номер],
        ROW_NUMBER() OVER (
            PARTITION BY [ГарНомер]
            ORDER BY [ВремяВыезда] DESC, [ЗаездМЧ] DESC
        ) AS rn
    FROM [central].[dbo].[taksirovka] WITH (NOLOCK)
    WHERE [ЗаездМЧ] IS NOT NULL
      AND [ЗаездМЧ] > 0
      AND [ВремяВыезда] IS NOT NULL
      AND [ВремяВыезда] >= DATEADD(day, -?, GETDATE())
)
SELECT [ГарНомер], [Площадка], [ЗаездМЧ], [НаработкаМЧ],
       [ВремяВыезда], [КодСмены], [Номер]
FROM ranked
WHERE rn = 1;
"""


def _connect():
    s = get_settings()
    if not (s.MSSQL_SERVER and s.MSSQL_USER and s.MSSQL_PASSWORD):
        raise RuntimeError("MSSQL_SERVER / MSSQL_USER / MSSQL_PASSWORD .env da to'ldirilmagan")

    pwd = s.MSSQL_PASSWORD.replace("}", "}}")
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={s.MSSQL_SERVER};"
        "DATABASE=central;"
        f"UID={s.MSSQL_USER};"
        "PWD={" + pwd + "};"
        "ApplicationIntent=ReadOnly;"
    )
    return pyodbc.connect(conn_str, timeout=15)


def sync_moto_hours(db: Session, days_back: int = 365) -> dict:
    # 1. MS SQL: BITTA so'rov, har bir mashina uchun eng oxirgi yozuv
    with _connect() as conn:
        cursor = conn.cursor()
        cursor.execute(MSSQL_QUERY, days_back)
        rows = cursor.fetchall()

    mssql_map = {}
    for row in rows:
        key = norm_gar(row[0])
        if key and key not in mssql_map:
            mssql_map[key] = row

    # 2. Lokal baza: aktiv texnikalar (1 so'rov)
    machines = db.scalars(select(Machine).where(Machine.is_active.is_(True))).all()

    # 3. Tarix jadvali: kerakli davr uchun BITTA so'rov (N+1 yo'q)
    matched_dates = [
        mssql_map[norm_gar(m.garage_number)][4].date()
        for m in machines
        if norm_gar(m.garage_number) in mssql_map
    ]
    readings_map = {}
    if matched_dates:
        min_date = min(matched_dates)
        existing = db.scalars(
            select(MotoHoursReading).where(MotoHoursReading.reading_date >= min_date)
        ).all()
        readings_map = {(r.machine_id, r.reading_date): r for r in existing}

    updated, unchanged, not_found = 0, 0, []

    for machine in machines:
        row = mssql_map.get(norm_gar(machine.garage_number))

        if row is None:
            not_found.append(machine.garage_number)
            continue

        _, ploshadka, zaezd_mch, narabotka, vremya_vyezda, kod_smeny, nomer = row
        new_hours = float(zaezd_mch)
        reading_date = vremya_vyezda.date()

        # Joriy qiymat faqat o'sganda yangilanadi
        if new_hours > (machine.moto_hours or 0):
            machine.moto_hours = new_hours
            machine.moto_hours_updated_at = vremya_vyezda
            if ploshadka:
                machine.location = str(ploshadka)[:80]
            updated += 1
        else:
            unchanged += 1

        # Tarix: shu kun uchun yozuv bo'lsin
        note = f"Smena {kod_smeny}, Putyovka №{nomer} (+{float(narabotka or 0)} m/s)"[:255]
        reading = readings_map.get((machine.id, reading_date))
        if reading:
            if new_hours > reading.hours:
                reading.hours = new_hours
                reading.note = note
        else:
            new_reading = MotoHoursReading(
                machine_id=machine.id,
                reading_date=reading_date,
                hours=new_hours,
                note=note,
            )
            db.add(new_reading)
            readings_map[(machine.id, reading_date)] = new_reading

    db.commit()

    if not_found:
        log.warning("MSSQL da topilmagan texnikalar (%d): %s", len(not_found), not_found)

    return {
        "total_machines": len(machines),
        "mssql_rows": len(mssql_map),
        "updated": updated,
        "unchanged": unchanged,
        "not_found": len(not_found),
        "not_found_list": not_found,
    }

# main.py / machines.py dagi eski nom bilan import qiladigan joylar uchun
sync_muruntau_moto_hours = sync_moto_hours