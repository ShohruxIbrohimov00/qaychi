# app/services/shift_link.py
"""
Topshiriq va dalolatnomalarni SMENA va BRIGADA bilan bog'lash.

Hisobotlar (oylik brigada hisoboti, dashboard smena kesimi) `shift_id` / `brigade_id`
orqali hisoblanadi, shuning uchun bu maydonlar albatta to'ldirilishi kerak.

Qoida: ish qaysi smenada BAJARILSA, o'sha smenaga tegishli. TXK bir necha smenaga
cho'zilishi mumkin, shuning uchun reja sanasi emas, joriy OCHIQ smena ustun turadi.
"""
from __future__ import annotations

import datetime as dt
from collections import Counter

from sqlalchemy.orm import Session

from app.core.utils import now_tashkent
from app.models import ActOfAcceptance, Shift, ShiftStatus, ShiftType, WorkOrder

# Smena 12 soat; shundan ancha uzoq ochiq turgan smena "yopilmay qolib ketgan" (eskirgan) hisoblanadi.
# Eskirgan smena JORIY smena sifatida ishlatilmaydi: aks holda bugungi ishlar oy oldingi smenaga
# (va boshqa brigadaga) yozilib, oylik brigada hisobotini buzadi. Uni usta "Smena" sahifasida yopadi.
STALE_SHIFT_HOURS = 16


def stale_cutoff() -> dt.datetime:
    return now_tashkent() - dt.timedelta(hours=STALE_SHIFT_HOURS)


def is_stale(shift: Shift) -> bool:
    return shift.status == ShiftStatus.OPEN and shift.opened_at is not None and shift.opened_at < stale_cutoff()


def stale_open_shifts(db: Session) -> list[Shift]:
    """Yopilmay qolib ketgan (eskirgan) ochiq smenalar — eng eskisi birinchi."""
    return (
        db.query(Shift)
        .filter(Shift.status == ShiftStatus.OPEN, Shift.opened_at < stale_cutoff())
        .order_by(Shift.opened_at, Shift.id)
        .all()
    )


def current_open_shift(db: Session) -> Shift | None:
    """Hozir ochiq turgan eng oxirgi smena (eskirgan — yopilmay qolib ketganlar hisobga olinmaydi)."""
    return (
        db.query(Shift)
        .filter(Shift.status == ShiftStatus.OPEN, Shift.opened_at >= stale_cutoff())
        .order_by(Shift.opened_at.desc(), Shift.id.desc())
        .first()
    )


def shift_for_date(db: Session, work_date: dt.date, shift_type: ShiftType) -> Shift | None:
    """Sana va smena turi bo'yicha smena (avval ochiq, keyin eng oxirgi ochilgani)."""
    return (
        db.query(Shift)
        .filter(Shift.shift_date == work_date, Shift.shift_type == shift_type)
        .order_by((Shift.status == ShiftStatus.OPEN).desc(), Shift.opened_at.desc(), Shift.id.desc())
        .first()
    )


def shift_at(db: Session, moment: dt.datetime) -> Shift | None:
    """Berilgan vaqtda ochiq bo'lgan smena (opened_at <= moment <= closed_at yoki hali ochiq)."""
    candidates = (
        db.query(Shift)
        .filter(Shift.opened_at.isnot(None), Shift.opened_at <= moment)
        .order_by(Shift.opened_at.desc())
        .limit(5)
        .all()
    )
    for s in candidates:
        if s.closed_at is None or s.closed_at >= moment:
            return s
    return None


def link_order_to_current_shift(db: Session, wo: WorkOrder) -> None:
    """
    Topshiriqni hozirgi ochiq smenaga bog'laydi (biriktirish yoki boshlash paytida).
    Ochiq smena bo'lmasa — topshiriq sanasi/smena turiga mos smena.
    """
    shift = current_open_shift(db) or shift_for_date(db, wo.work_date, wo.shift_type)
    if shift:
        wo.shift_id = shift.id
        wo.brigade_id = shift.brigade_id


def shift_for_act(db: Session, act_date: dt.date, shift_type: ShiftType,
                  work_orders: list[WorkOrder]) -> Shift | None:
    """
    Dalolatnoma smenasi: topshiriqlarning eng ko'p uchraydigan smenasi,
    bo'lmasa sana/smena turi bo'yicha topilgan smena.
    """
    ids = [wo.shift_id for wo in work_orders if wo.shift_id]
    if ids:
        most_common_id = Counter(ids).most_common(1)[0][0]
        shift = db.get(Shift, most_common_id)
        if shift:
            return shift
    return shift_for_date(db, act_date, shift_type)


def link_act_to_shift(db: Session, act: ActOfAcceptance, work_orders: list[WorkOrder]) -> None:
    if act.shift_id and act.brigade_id:
        return
    shift = shift_for_act(db, act.act_date, act.shift_type, work_orders)
    if shift:
        act.shift_id = act.shift_id or shift.id
        act.brigade_id = act.brigade_id or shift.brigade_id
