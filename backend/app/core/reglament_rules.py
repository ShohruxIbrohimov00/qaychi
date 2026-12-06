# app/core/reglament_rules.py
"""
Reglament davriyliklari va punkt raqamlari uchun yagona qoidalar.

Davriyliklar ro'yxati — FAQAT SHU YERDA o'zgartiriladi.
Ro'yxatning TARTIBI muhim: har bir davriylik o'z o'rniga (indeksiga) qarab
100 talik punkt raqamlari diapazonini oladi.

    250  -> 1..99   (99 ta ish)
    500  -> 100..199 (100 ta ish)
    1000 -> 200..299 (100 ta ish)
    1500 -> 300..399 (100 ta ish)
    ...

Yangi davriylik qo'shilsa, ro'yxatning OXIRIGA qo'shing (o'rtasiga qo'shsangiz
mavjud davriyliklarning diapazonlari siljib ketadi).
Frontenddagi lib/reglament-rules.ts bilan bir xil saqlang.
"""
from __future__ import annotations

ALLOWED_INTERVALS: list[int] = [
    250, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000,
    # Ishlab chiqaruvchi qo'llanmalaridan import qilingan qo'shimcha davriyliklar (faqat oxiriga qo'shiladi)
    10, 50, 100, 600, 4500, 5000, 6000, 8000, 9000, 10000, 12000, 15000, 16000,
]

ITEMS_PER_INTERVAL = 100


def is_valid_interval(hour) -> bool:
    try:
        return int(hour) in ALLOWED_INTERVALS and int(hour) == float(hour)
    except (TypeError, ValueError):
        return False


def item_range(hour: int) -> tuple[int, int]:
    """Davriylik uchun ruxsat etilgan punkt raqamlari diapazoni (lo, hi) — ikkala chegara kiradi."""
    if not is_valid_interval(hour):
        raise ValueError(f"{hour} soatlik davriylik ruxsat etilmagan")
    idx = ALLOWED_INTERVALS.index(int(hour))
    lo = 1 if idx == 0 else idx * ITEMS_PER_INTERVAL
    hi = idx * ITEMS_PER_INTERVAL + ITEMS_PER_INTERVAL - 1
    return lo, hi


def interval_error(hour) -> str | None:
    """Xato bo'lsa matn, aks holda None."""
    if not is_valid_interval(hour):
        allowed = ", ".join(str(h) for h in ALLOWED_INTERVALS)
        return f"Davriylik {hour} soat ruxsat etilmagan. Ruxsat etilganlari: {allowed}"
    return None


def capacity_of(hour: int) -> int:
    """Davriylik bo'limining maksimal sig'imi (250 soatda 99 ta, qolganlarida 100 ta)."""
    if not is_valid_interval(hour):
        return 0
    lo, hi = item_range(int(hour))
    return hi - lo + 1


def capacity_error(hour, count: int) -> str | None:
    """Ishlar soni davriylik sig'imidan oshsa xato matni, aks holda None."""
    err = interval_error(hour)
    if err:
        return err
    lo, hi = item_range(int(hour))
    cap = hi - lo + 1
    if count > cap:
        return (
            f"{int(hour)} soatlik bo'limga ko'pi bilan {cap} ta ish sig'adi "
            f"(punkt raqamlari {lo}–{hi}), hozir {count} ta bo'lmoqda."
        )
    return None


def number_for_position(hour, position: int) -> int:
    """Bo'limdagi 0-dan boshlanuvchi o'rin (index) bo'yicha punkt raqamini qaytaradi."""
    lo, hi = item_range(int(hour))
    pos = int(position)
    num = lo + pos
    if not (lo <= num <= hi):
        raise ValueError(
            f"{hour} soatlik davriylikda {pos}-o'rin uchun joy yo'q (diapazon {lo}–{hi})"
        )
    return num


def item_number_error(hour, item_number) -> str | None:
    """Punkt raqami shu davriylik diapazoniga tushmasa xato matni, aks holda None."""
    err = interval_error(hour)
    if err:
        return err
    raw = str(item_number).strip() if item_number is not None else ""
    if not raw.isdigit():
        return f"Punkt raqami faqat butun son bo'lishi kerak (kiritildi: '{raw}')"
    lo, hi = item_range(int(hour))
    n = int(raw)
    if not (lo <= n <= hi):
        return f"{hour} soatlik davriylik uchun punkt raqami {lo} dan {hi} gacha bo'lishi kerak (kiritildi: {n})"
    return None


def normalize_item_number(item_number) -> str:
    """'007' -> '7' (faqat raqamli qiymatlar uchun)."""
    raw = str(item_number).strip()
    return str(int(raw)) if raw.isdigit() else raw