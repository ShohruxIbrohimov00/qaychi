"""
TXK (reglament bo'yicha ta'mir) tarixini tozalash — sinov paytida yaratilgan ishlarni o'chirish.

O'CHIRILADI:
    maintenance_plans        — TXK rejalari
    work_orders              — topshiriqlar (ishlar)
    work_order_history       — topshiriqlar tarixi
    acts_of_acceptance       — dalolatnomalar
    act_items, act_history   — dalolatnoma qatorlari va tarixi
    machine_carryover_works  — qoldirilgan ishlar (qarzlar)
    + --with-reports bilan: oylik brigada hisobotlari (ular shu ishlardan hisoblangan)

QOLADI (tegilmaydi):
    texnikalar, moto-soat tarixi, reglamentlar (bo'lim/ish/ehtiyot qism), reglament o'zgarish
    tarixi, ehtiyot qismlar katalogi, ishchilar, brigadalar, smenalar, foydalanuvchilar,
    sabablar, xavfsizlik choralari, sozlamalar, qo'shimcha ta'mirlar (repair_records).

Texnikalar "TXK kutmoqda" / "TXK da" holatida qolib ketmasligi uchun "Ishlamoqda" ga qaytariladi.
Oxirgi/keyingi TXK soatlari o'zgarmaydi — kerak bo'lsa "Motochas" sahifasida to'g'rilang.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\clear_repair_history.py                   # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\clear_repair_history.py --apply           # o'chiradi
    myenv\\Scripts\\python.exe scripts\\clear_repair_history.py --apply --with-reports

--apply avval bazaning to'liq nusxasini oladi: app.db yonida app.db.before_clear_YYYYMMDD_HHMMSS.
Backend xizmatini to'xtatib ishga tushirish tavsiya etiladi (NSSM: nssm stop <xizmat>).
"""
import argparse
import datetime as dt
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import inspect, text  # noqa: E402

from app.database import engine  # noqa: E402

# O'chirish tartibi muhim: avval bog'liq (bola) jadvallar
CORE_STEPS = [
    ("work_order_history", "DELETE FROM work_order_history"),
    ("act_items", "DELETE FROM act_items"),
    ("act_history", "DELETE FROM act_history"),
    (None, "UPDATE work_orders SET carryover_id = NULL, act_id = NULL"),
    ("machine_carryover_works", "DELETE FROM machine_carryover_works"),
    ("work_orders", "DELETE FROM work_orders"),
    ("acts_of_acceptance", "DELETE FROM acts_of_acceptance"),
    (None, "UPDATE maintenance_plans SET continued_from_id = NULL"),
    ("maintenance_plans", "DELETE FROM maintenance_plans"),
]
REPORT_STEPS = [
    ("monthly_worker_summaries", "DELETE FROM monthly_worker_summaries"),
    ("monthly_report_shift_rows", "DELETE FROM monthly_report_shift_rows"),
    ("monthly_brigade_reports", "DELETE FROM monthly_brigade_reports"),
]
STATUS_RESET = (
    "UPDATE machines SET status = 'OPERATION' "
    "WHERE status IN ('WAITING_TXK', 'IN_TXK', 'waiting_txk', 'in_txk')"
)
KEEP_CHECK = ["machines", "reglaments", "reglament_sections", "reglament_works", "part_items",
              "consumables", "workers", "brigades", "shifts", "users", "repair_records"]


def count(conn, table: str) -> int | None:
    if not inspect(conn).has_table(table):
        return None
    return conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


def backup_sqlite() -> str | None:
    url = engine.url
    if url.get_backend_name() != "sqlite" or not url.database:
        print("⚠️  Baza SQLite emas — zaxirani o'zingiz oling.")
        return None
    src_path = os.path.abspath(url.database)
    dst_path = f"{src_path}.before_clear_{dt.datetime.now():%Y%m%d_%H%M%S}"
    src = sqlite3.connect(src_path)
    dst = sqlite3.connect(dst_path)
    with dst:
        src.backup(dst)  # WAL ichidagi yozuvlar bilan birga to'liq nusxa
    dst.close()
    src.close()
    return dst_path


def main() -> None:
    ap = argparse.ArgumentParser(description="TXK ta'mir tarixini tozalash")
    ap.add_argument("--apply", action="store_true", help="haqiqatan o'chirish (aks holda faqat ko'rsatadi)")
    ap.add_argument("--with-reports", action="store_true", help="oylik brigada hisobotlarini ham o'chirish")
    args = ap.parse_args()

    steps = CORE_STEPS + (REPORT_STEPS if args.with_reports else [])

    print(f"Baza: {engine.url.render_as_string(hide_password=True)}\n")
    with engine.connect() as conn:
        print("O'CHIRILADI:")
        for table, _ in steps:
            if table:
                n = count(conn, table)
                print(f"  {table:28} {'(jadval yo`q)' if n is None else n}")
        n_status = conn.execute(text(
            "SELECT COUNT(*) FROM machines WHERE status IN ('WAITING_TXK','IN_TXK','waiting_txk','in_txk')"
        )).scalar()
        print(f"  texnika holati → Ishlamoqda   {n_status}")
        if not args.with_reports:
            n_rep = count(conn, "monthly_brigade_reports")
            if n_rep:
                print(f"\n  (oylik hisobotlar: {n_rep} ta — qoldiriladi; o'chirish uchun --with-reports)")
        print("\nQOLADI:")
        before_keep = {t: count(conn, t) for t in KEEP_CHECK}
        for t, n in before_keep.items():
            if n is not None:
                print(f"  {t:28} {n}")

    if not args.apply:
        print("\nBu faqat ko'rinish. O'chirish uchun: --apply")
        return

    backup = backup_sqlite()
    if backup:
        print(f"\n💾 Zaxira: {backup}")

    with engine.begin() as conn:  # bitta tranzaksiya: xato bo'lsa hech narsa o'chmaydi
        for table, sql in steps:
            if table and not inspect(conn).has_table(table):
                continue
            res = conn.execute(text(sql))
            if table:
                print(f"  🗑  {table}: {res.rowcount}")
        res = conn.execute(text(STATUS_RESET))
        print(f"  🔄 texnika holati tiklandi: {res.rowcount}")

        after_keep = {t: count(conn, t) for t in KEEP_CHECK}
        if after_keep != before_keep:
            raise SystemExit(f"❌ Qolishi kerak bo'lgan jadvallar o'zgardi — bekor qilindi: {after_keep}")

    print("\n✅ Tayyor. Endi reglamentlarni tahrirlash/o'chirish mumkin.")


if __name__ == "__main__":
    main()
