"""
app/services/txk_cycle.py

TXK jadvali — MOTO-SOAT HISOBLAGICHI BO'YICHA (konchilik texnikasidagi amaliyot).

QOIDALAR
  1. TXK nuqtalari hisoblagichning 250 ga karrali qiymatlarida: 250, 500, 750, 1000, ...
     Kechikib (1300) yoki erta (1200) qilingan TXK jadvalni SURMAYDI: 1250 dagi TXK qachon
     qilinmasin, keyingisi baribir 1500 da. Shu bilan 500/1000/2000 soatlik ehtiyot qismli
     ishlar (moy, filtr) kechikishlar yig'ilib siljib ketmaydi.

  2. Nuqtaning TURI texnika reglamentidan aniqlanadi: shu nuqtani QOLDIQSIZ bo'ladigan
     ENG KATTA takroriy (RECURRING) bo'lim. Masalan, bo'limlar 250/500/1000/1500/2000/6000 bo'lsa:
         1500 -> TXK-1500,  3000 -> TXK-1500,  4000 -> TXK-2000,  6000 -> TXK-6000.
     Reja yaratilganda ishlar yig'iladi (maintenance_plans._generate_regular_orders):
     TXK-1500 = 250 + 500 + 1500 bo'limlari. Reglament bo'lmasa — 250/500/1000.
     250 ga karrali bo'lmagan bo'limlar (TXK-50, TXK-600) jadvalga kirmaydi, lekin yig'ilishda
     qo'shiladi (har qanday TXK ularga bo'linadi).

  3. Texnika holati:
       last_txk_*  — oxirgi bajarilgan TXK (haqiqiy soati, turi, sanasi);
       next_txk_*  — birinchi xizmat ko'rsatilmagan nuqta (kechikish shundan o'lchanadi);
       "kerakli TXK" (due) — moto-soat bir nechta nuqtadan o'tib ketgan bo'lsa, ular ichidagi
                             ENG TO'LIQ TXK (masalan, o'tkazib yuborilgan TXK-1000 yo'qolmaydi).

  4. Bajarilgan TXK qaysi nuqtaga tegishli — shu turdagi, oldingi qoplangandan keyingi va
     bajarilgan soatdan (250 gacha erta bo'lishi mumkin) oldingi eng oxirgi nuqta.
     Undan keyin, haqiqiy soatgacha bo'lgan nuqtalar faqat ishlari shu TXK ga kirsa qoplanadi
     (masalan, TXK-2000 oradagi TXK-250/500 larni qoplaydi, TXK-1500 ni esa yo'q).
     Bir TXK ikki marta (reja yopilishi + akt tasdig'i) qayd etilsa, nuqta o'zgarmaydi.
     Eskiroq TXK (oldingi nuqta) qayta tasdiqlansa — hech narsa o'zgarmaydi.
"""
from __future__ import annotations

import datetime as dt
import math
import re
from dataclasses import dataclass

STEP = 250
DEFAULT_GRID: dict[int, str] = {250: "TXK-250", 500: "TXK-500", 1000: "TXK-1000"}
MAX_SERVE_DISTANCE = 500   # qo'lda kiritishda: tur nuqtadan shundan ko'p farq qilsa — xato
EARLY_TOLERANCE = STEP     # TXK nuqtadan shuncha soat OLDIN ham bajarilishi mumkin


def txk_hour(txk_type: str | None) -> int | None:
    """'TXK-500' -> 500, 'TXK-2500-Mavsumiy' -> 2500"""
    if not txk_type:
        return None
    m = re.search(r"\d+", txk_type)
    return int(m.group()) if m else None


# ═══════════════ TEXNIKA JADVALI ═══════════════

@dataclass(frozen=True)
class Schedule:
    grid: dict[int, str]          # soat -> bo'lim turi nomi (faqat 250 ga karrali takroriylar)

    @property
    def max_hour(self) -> int:
        return max(self.grid)

    @property
    def min_hour(self) -> int:
        return min(self.grid)

    def point_type(self, point: int) -> str | None:
        """Nuqtaning TXK turi (shu nuqtada TXK bo'lmasa None)."""
        if point <= 0 or point % STEP:
            return None
        divisors = [h for h in self.grid if point % h == 0]
        return self.grid[max(divisors)] if divisors else None

    def point_rank(self, point: int) -> int:
        """Nuqtadagi TXK ning "kattaligi" (bo'luvchi bo'lim soati); TXK yo'q bo'lsa 0."""
        divisors = [h for h in self.grid if point % h == 0]
        return max(divisors) if divisors else 0

    def next_point_after(self, hours: float) -> int:
        """hours dan KEYINGI birinchi TXK nuqtasi."""
        p = (math.floor(hours / STEP) + 1) * STEP
        p = max(p, STEP)
        while self.point_type(p) is None:   # min_hour ga karrali nuqta albatta topiladi
            p += STEP
        return p

    def nearest_point(self, hours: float, txk_type: str | None = None) -> int | None:
        """Soatga eng yaqin TXK nuqtasi (txk_type berilsa — faqat shu turdagi)."""
        base = max(STEP, int(round(hours / STEP)) * STEP)
        span = max(self.max_hour, STEP * 4)
        best = None
        for k in range(0, span // STEP + 1):
            for p in ((base - k * STEP), (base + k * STEP)):
                if p < STEP:
                    continue
                t = self.point_type(p)
                if t is None or (txk_type is not None and t != txk_type):
                    continue
                if best is None or abs(p - hours) < abs(best - hours) or (
                    abs(p - hours) == abs(best - hours) and p < best
                ):
                    best = p
            if best is not None and k * STEP > abs(best - hours):
                break
        return best

    def type_hours(self) -> list[tuple[int, str]]:
        return sorted(self.grid.items())


def schedule_for(machine) -> Schedule:
    """Texnika reglamentidan jadval (takroriy, 250 ga karrali bo'limlar)."""
    grid: dict[int, str] = {}
    reglament = getattr(machine, "reglament", None)
    sections = list(getattr(reglament, "sections", None) or []) if reglament else []
    for s in sorted(sections, key=lambda s: (s.hour or 0, getattr(s, "sort_order", 0) or 0, s.id or 0)):
        kind = getattr(s.section_type, "value", str(s.section_type)).lower()
        if kind != "recurring" or not s.hour or s.hour <= 0 or s.hour % STEP:
            continue
        grid.setdefault(int(s.hour), s.txk_type or f"TXK-{s.hour}")
    return Schedule(grid or dict(DEFAULT_GRID))


def served_point(sched: Schedule, txk_type: str | None, hours: float, after: int | None = None) -> int:
    """
    Bajarilgan TXK qaysi nuqtaga tegishli.
      * Shu turdagi, oldingi qoplangan nuqtadan (after) KEYINGI va bajarilgan soatdan
        (EARLY_TOLERANCE gacha erta bajarilishi mumkin) OLDINGI eng oxirgi nuqta —
        kechikib qilingan TXK o'z nuqtasiga, o'tkazib yuborilganlar ichidan tanlangani — o'shanga.
      * Bunday nuqta bo'lmasa (juda erta bajarilgan): after dan keyingi birinchi shu turdagi nuqta.
      * Tur jadvalda bo'lmasa (masalan, "Dastlabki"): soatga eng yaqin nuqta.
    Hech qachon kelajakdagi uzoq nuqta tanlanmaydi.
    """
    if txk_type not in sched.grid.values():
        return sched.nearest_point(hours)
    lo = (after or 0) + STEP
    hi = int(math.floor((hours + EARLY_TOLERANCE) / STEP)) * STEP
    for p in range(hi, lo - 1, -STEP):
        if p >= STEP and sched.point_type(p) == txk_type:
            return p
    p = max(lo, STEP)
    limit = p + sched.max_hour * 2 + STEP
    while p <= limit:
        if sched.point_type(p) == txk_type:
            return p
        p += STEP
    return sched.nearest_point(hours, txk_type) or sched.nearest_point(hours)


# ═══════════════ HOLATNI HISOBLASH ═══════════════

def last_served_point(machine, sched: Schedule | None = None) -> int | None:
    """
    Oxirgi TXK qaysi nuqtaga tegishli. Saqlangan next_txk_hours dan tiklanadi:
    next = qoplangan nuqtadan keyingi birinchi nuqta, demak oxirgi TXK shu next dan oldingi
    eng oxirgi mos nuqta.
    """
    if machine.last_txk_hours is None:
        return None
    sched = sched or schedule_for(machine)
    nxt = machine.next_txk_hours
    if nxt is not None:
        hi = int(nxt) - STEP
        for p in range(hi, STEP - 1, -STEP):
            if sched.point_type(p) == machine.last_txk_type or (
                machine.last_txk_type not in sched.grid.values() and sched.point_type(p)
            ):
                return p
    return served_point(sched, machine.last_txk_type, machine.last_txk_hours)


def _covered(machine, sched: Schedule) -> int | None:
    """Oxirgi TXK bilan qoplangan nuqta (next dan bitta oldingi nuqta)."""
    if machine.last_txk_hours is None or machine.next_txk_hours is None:
        return None
    p = int(machine.next_txk_hours) - STEP
    while p >= STEP and sched.point_type(p) is None:
        p -= STEP
    return max(p, 0)


@dataclass
class DueTxk:
    hours: int
    txk_type: str
    overdue_by: float         # > 0 — shuncha soat kechikkan (birinchi o'tkazib yuborilgan nuqtadan)
    is_forecast: bool         # oxirgi TXK kiritilmagan — hisoblagich bo'yicha taxmin


def due_txk(machine, sched: Schedule | None = None) -> DueTxk:
    """
    Hozir rejalashtirilishi kerak bo'lgan TXK.
    Moto-soat bir nechta nuqtadan o'tgan bo'lsa — ular ichidagi eng to'liq (katta) TXK.
    """
    sched = sched or schedule_for(machine)
    moto = machine.moto_hours or 0.0
    if machine.next_txk_hours is None or machine.last_txk_hours is None:
        p = sched.next_point_after(moto)
        return DueTxk(p, sched.point_type(p), 0.0, True)

    first = int(machine.next_txk_hours)
    if moto < first:
        return DueTxk(first, machine.next_txk_type or sched.point_type(first), 0.0, False)

    best = first
    p = first
    while p <= moto:
        if sched.point_type(p) and sched.point_rank(p) >= sched.point_rank(best):
            best = p
        p += STEP
    return DueTxk(best, sched.point_type(best), round(moto - first, 1), False)


def _set_last(machine, sched: Schedule, point: int, hours: float, txk_date: dt.date | None, txk_type: str) -> None:
    hours = round(float(hours), 1)
    machine.last_txk_hours = hours
    machine.last_txk_date = txk_date
    machine.last_txk_type = txk_type
    # Kechikib bajarilgan TXK oradagi nuqtalarni ham qoplaydi, LEKIN faqat ishlari shu TXK ga
    # kirganlarini (yig'ilish: bo'lim soati bajarilgan nuqta soatini bo'lsa). Masalan, 2000 nuqtasi
    # uchun 3100 da bajarilgan TXK-2000 3000 dagi TXK-1500 ni qoplamaydi — u navbatda qoladi.
    served_rank = sched.point_rank(point)
    nxt = point + STEP
    while True:
        if sched.point_type(nxt) is not None:
            rank = sched.point_rank(nxt)
            if nxt > hours or served_rank % rank != 0:
                break
        nxt += STEP
    machine.next_txk_hours = float(nxt)
    machine.next_txk_type = sched.point_type(nxt)


def apply_txk_performed(
    machine,
    txk_type: str,
    txk_hours: float,
    txk_date: dt.date | None,
) -> bool:
    """
    TXK bajarilganini qayd etadi: texnika TXK dan chiqarilganda (reja "complete")
    va dalolatnoma yakuniy tasdiqlanganda chaqiriladi.
    True — qo'llandi, False — eskiroq TXK bo'lgani uchun o'tkazib yuborildi.
    """
    if txk_hours is None:
        return False
    sched = schedule_for(machine)
    prev = last_served_point(machine, sched)
    cov = _covered(machine, sched)
    # O'sha TXK ning qayta qayd etilishi (reja yopildi -> akt tasdiqlandi): nuqta o'zgarmaydi
    if (
        prev is not None and machine.last_txk_type == txk_type
        and abs(txk_hours - (machine.last_txk_hours or 0)) < STEP
    ):
        point = prev
    elif machine.last_txk_hours is not None and txk_hours < machine.last_txk_hours:
        return False                           # eskiroq TXK (masalan, eski akt qayta tasdiqlandi)
    else:
        point = served_point(sched, txk_type, txk_hours, after=cov)
    if point is None:
        return False

    if prev is not None:
        if point < prev:
            return False                       # eski TXK (masalan, eski akt qayta tasdiqlandi)
        if point == prev and txk_hours < (machine.last_txk_hours or 0):
            return False                       # o'sha TXK, lekin eskiroq soat bilan
    recorded_type = sched.point_type(point) if txk_type not in sched.grid.values() else txk_type
    if point == prev and txk_date is None:
        txk_date = machine.last_txk_date
    _set_last(machine, sched, point, txk_hours, txk_date, recorded_type or txk_type)
    return True


# ═══════════════ QO'LDA MOSLASH (Motochas nazorati) ═══════════════

class CalibrationError(ValueError):
    pass


def calibrate_cycle(
    machine,
    txk_hours: float,
    txk_type: str | None = None,
    txk_date: dt.date | None = None,
) -> None:
    """
    "Oxirgi TXK shu moto-soatda bajarilgan" — turi ko'rsatilmasa, soatga eng yaqin nuqtadan
    avtomatik aniqlanadi. Orqaga ham o'zgartirish mumkin (xato kiritilganini tuzatish uchun).
    """
    if txk_hours is None or txk_hours < 0:
        raise CalibrationError("Oxirgi TXK moto-soati manfiy bo'lmasligi kerak")
    current = machine.moto_hours or 0.0
    if txk_hours > current + 0.5:
        raise CalibrationError(
            f"Oxirgi TXK moto-soati ({txk_hours:g}) joriy moto-soatdan ({current:g}) katta bo'lishi mumkin emas"
        )
    if txk_date and txk_date > dt.date.today() + dt.timedelta(days=1):
        raise CalibrationError("Oxirgi TXK sanasi kelajakda bo'lishi mumkin emas")

    sched = schedule_for(machine)
    if txk_type:
        if txk_type not in sched.grid.values():
            raise CalibrationError(f"{txk_type} bu texnika reglamentining TXK jadvalida yo'q")
        point = served_point(sched, txk_type, txk_hours)
        if point is None or abs(point - txk_hours) > MAX_SERVE_DISTANCE:
            raise CalibrationError(
                f"{txk_type} {txk_hours:g} m/ch ga to'g'ri kelmaydi (eng yaqin nuqtasi: {point})"
            )
    else:
        point = sched.nearest_point(txk_hours)
        txk_type = sched.point_type(point)
    _set_last(machine, sched, point, txk_hours, txk_date, txk_type)


def clear_cycle(machine) -> None:
    """Moslashni bekor qilish: keyingi TXK yana hisoblagich bo'yicha taxmin qilinadi."""
    machine.last_txk_hours = None
    machine.last_txk_date = None
    machine.last_txk_type = None
    machine.next_txk_hours = None
    machine.next_txk_type = None
