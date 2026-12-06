import datetime as dt

from pydantic import BaseModel

from app.models import ShiftStatus, ShiftType


class BrigadeResultOut(BaseModel):
    brigade_id: int
    brigade_name: str
    today_norm_hours: float
    month_norm_hours: float
    orders_total: int
    orders_accepted: int


class ShiftResultOut(BaseModel):
    shift_id: int
    shift_date: dt.date
    shift_type: ShiftType
    brigade_name: str | None = None
    status: ShiftStatus
    orders_total: int
    orders_accepted: int
    orders_not_performed: int
    norm_hours: float


class WorkerTaskStatOut(BaseModel):
    worker_id: int
    worker_name: str
    tabel_number: str
    assigned: int
    in_progress: int
    in_review: int            # done_by_worker + checked_by_master
    accepted: int
    rejected: int
    skipped: int
    norm_hours: float


class DashboardStatsOut(BaseModel):
    """3.18: rahbariyat uchun axborot paneli."""
    as_of: dt.datetime
    # Transport
    today_txk_machines_count: int
    in_txk_machines_count: int
    overdue_txk_machines_count: int
    current_shift_machines_count: int
    machines_in_repair: int
    # Ishlar
    orders_total: int
    orders_accepted: int
    orders_in_progress: int
    orders_in_review: int
    orders_pending: int
    orders_rejected: int          # hozir qayta ishlanishi kerak bo'lgan qaytarilgan ishlar
    orders_skipped: int
    rejections_30d: int = 0       # oxirgi 30 kundagi qaytarishlar soni (tarixdan)
    carryovers_open: int = 0      # keyingi TXK ga qoldirilgan, hali bajarilmagan ishlar
    orders_overdue: int
    # Me'yor-soat (faqat tasdiqlangan)
    daily_norm_hours: float
    monthly_norm_hours: float
    # Kesimlar
    brigades: list[BrigadeResultOut] = []
    shifts: list[ShiftResultOut] = []
    workers: list[WorkerTaskStatOut] = []