# app/routers/reports.py
import io
import datetime as dt
from urllib.parse import quote
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, case
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

from app.database import get_db
from app.models import (
    Machine, MachineStatus, WorkOrder, WorkStatus, Worker,
    Shift, ShiftStatus, ShiftType, ShiftRoster,
    Brigade, ActOfAcceptance, ActStatus, ActItemResult,
    MonthlyBrigadeReport, MonthlyReportShiftRow, MonthlyWorkerSummary,
    BonusScheme, BonusSource, MonthlyReportStatus, User, UserRole,
    MaintenancePlan, PlanStatus, WorkOrderHistory, MachineCarryoverWork, CarryoverStatus,
)

from app.schemas.dashboard import (
    DashboardStatsOut, BrigadeResultOut, ShiftResultOut, WorkerTaskStatOut
)
from app.schemas.monthly_report import (
    WorkerMonthlyReportOut, WorkerWorkLineOut,
    MonthlyReportGenerate, MonthlyReportUpdate, MonthlyReportAction,
    MonthlyBrigadeReportOut, MonthlyBrigadeReportListOut,
    MonthlyReportShiftRowUpdate, MonthlyWorkerSummaryUpdate,
    BonusSchemeCreate, BonusSchemeUpdate, BonusSchemeOut,
)
from app.core.deps import get_current_user, require_head_or_admin

# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent, today_tashkent

router = APIRouter(prefix="/api/reports", tags=["reports"])

# ═══════ Huquqlar ═══════
# Hisobotni hisoblash (shakllantirish) — hisobotlar sahifasidagi rahbariyat
REPORT_CALC_ROLES = {UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.MANAGER, UserRole.CHIEF, UserRole.ENGINEER}
# Mukofot va qatorlarni qo'lda tahrirlash
REPORT_EDIT_ROLES = {UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.MANAGER}
# Yakuniy tasdiqlash
REPORT_APPROVE_ROLES = {UserRole.ADMIN, UserRole.MANAGER}


def _require_roles(user: User, roles: set, message: str) -> None:
    if user.role not in roles:
        raise HTTPException(status.HTTP_403_FORBIDDEN, message)


# ═══════ DASHBOARD (TZ 3.18) ═══════
@router.get("/dashboard", response_model=DashboardStatsOut)
def get_dashboard_stats(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Rahbariyat uchun axborot paneli (Sof Toshkent vaqti bilan)"""
    today = today_tashkent()
    now = now_tashkent()

    # ── Transport ──
    today_txk = (
        db.query(WorkOrder.machine_id)
        .filter(WorkOrder.work_date == today)
        .distinct()
        .count()
    )
    in_txk = db.query(Machine).filter(
        Machine.is_active == True,
        Machine.status == MachineStatus.IN_TXK
    ).count()
    overdue_txk = db.query(Machine).filter(
        Machine.is_active == True,
        Machine.next_txk_hours.isnot(None),
        Machine.moto_hours >= Machine.next_txk_hours,
    ).count()

    # Joriy smena (bugungi ochiq smenalar)
    current_shift = db.query(Shift).filter(
        Shift.shift_date == today,
        Shift.status == ShiftStatus.OPEN
    ).first()
    current_shift_machines = 0
    if current_shift:
        current_shift_machines = (
            db.query(WorkOrder.machine_id)
            .filter(WorkOrder.shift_id == current_shift.id)
            .distinct()
            .count()
        )

    in_repair = db.query(Machine).filter(
        Machine.is_active == True,
        Machine.status == MachineStatus.REPAIR
    ).count()

    # ── Ishlar ──
    orders_total = db.query(WorkOrder).count()
    orders_accepted = db.query(WorkOrder).filter(WorkOrder.status == WorkStatus.ACCEPTED).count()
    orders_in_progress = db.query(WorkOrder).filter(WorkOrder.status == WorkStatus.IN_PROGRESS).count()
    orders_in_review = db.query(WorkOrder).filter(
        WorkOrder.status.in_([WorkStatus.DONE_BY_WORKER, WorkStatus.CHECKED_BY_MASTER])
    ).count()
    orders_pending = db.query(WorkOrder).filter(
        WorkOrder.status.in_([WorkStatus.PENDING, WorkStatus.ASSIGNED])
    ).count()
    # Qaytarilgan (brak): hozir qayta ishlanishi kutilayotganlar — faqat yopilmagan rejalarda
    orders_rejected = (
        db.query(WorkOrder)
        .outerjoin(MaintenancePlan, WorkOrder.plan_id == MaintenancePlan.id)
        .filter(
            WorkOrder.status == WorkStatus.REJECTED,
            (MaintenancePlan.id.is_(None))
            | MaintenancePlan.status.notin_([PlanStatus.COMPLETED, PlanStatus.CANCELLED]),
        )
        .count()
    )
    # Qaytarishlar hodisasi (ish qayta boshlansa ham yo'qolmaydi) — oxirgi 30 kun
    rejections_30d = db.query(WorkOrderHistory).filter(
        WorkOrderHistory.action == "reject",
        WorkOrderHistory.timestamp >= now - dt.timedelta(days=30),
    ).count()
    orders_skipped = db.query(WorkOrder).filter(WorkOrder.status == WorkStatus.SKIPPED).count()
    # Qoldirilgan (qarz): keyingi TXK ga o'tkazilgan, hali bajarilmagan ishlar
    carryovers_open = db.query(MachineCarryoverWork).filter(
        MachineCarryoverWork.status.in_([CarryoverStatus.OPEN, CarryoverStatus.ASSIGNED])
    ).count()

    # Kechikkan ishlar (due_at < now va hali tugallanmagan)
    orders_overdue = db.query(WorkOrder).filter(
        WorkOrder.due_at.isnot(None),
        WorkOrder.due_at < now,
        WorkOrder.status.in_([
            WorkStatus.PENDING, WorkStatus.ASSIGNED,
            WorkStatus.IN_PROGRESS, WorkStatus.DONE_BY_WORKER,
            WorkStatus.CHECKED_BY_MASTER
        ])
    ).count()

    # ── Me'yor-soat (faqat ACCEPTED + tasdiqlangan akt) ──
    countable_q = (
        db.query(func.coalesce(func.sum(WorkOrder.norm_hours), 0.0))
        .join(ActOfAcceptance, WorkOrder.act_id == ActOfAcceptance.id)
        .filter(
            WorkOrder.status == WorkStatus.ACCEPTED,
            ActOfAcceptance.status == ActStatus.APPROVED
        )
    )

    daily_norm = countable_q.filter(WorkOrder.work_date == today).scalar()
    monthly_norm = countable_q.filter(
        func.extract('year', WorkOrder.work_date) == today.year,
        func.extract('month', WorkOrder.work_date) == today.month,
    ).scalar()

    # ── Brigadalar kesimi ──
    brigades = db.query(Brigade).options(selectinload(Brigade.workers)).filter(Brigade.is_active == True).all()
    brigades_out = []
    for b in brigades:
        b_worker_ids = [w.id for w in b.workers if w.is_active]
        if not b_worker_ids:
            continue

        today_b_norm = (
            db.query(func.coalesce(func.sum(WorkOrder.norm_hours), 0.0))
            .join(ActOfAcceptance, WorkOrder.act_id == ActOfAcceptance.id)
            .filter(
                WorkOrder.worker_id.in_(b_worker_ids),
                WorkOrder.work_date == today,
                WorkOrder.status == WorkStatus.ACCEPTED,
                ActOfAcceptance.status == ActStatus.APPROVED,
            )
            .scalar()
        )
        month_b_norm = (
            db.query(func.coalesce(func.sum(WorkOrder.norm_hours), 0.0))
            .join(ActOfAcceptance, WorkOrder.act_id == ActOfAcceptance.id)
            .filter(
                WorkOrder.worker_id.in_(b_worker_ids),
                func.extract('year', WorkOrder.work_date) == today.year,
                func.extract('month', WorkOrder.work_date) == today.month,
                WorkOrder.status == WorkStatus.ACCEPTED,
                ActOfAcceptance.status == ActStatus.APPROVED,
            )
            .scalar()
        )
        b_total = db.query(WorkOrder).filter(WorkOrder.worker_id.in_(b_worker_ids)).count()
        b_accepted = db.query(WorkOrder).filter(
            WorkOrder.worker_id.in_(b_worker_ids),
            WorkOrder.status == WorkStatus.ACCEPTED
        ).count()

        brigades_out.append(BrigadeResultOut(
            brigade_id=b.id,
            brigade_name=b.name,
            today_norm_hours=round(today_b_norm, 2),
            month_norm_hours=round(month_b_norm, 2),
            orders_total=b_total,
            orders_accepted=b_accepted,
        ))

    # ── Smenalar kesimi ──
    shifts = (
        db.query(Shift)
        .options(joinedload(Shift.brigade))
        .filter(Shift.shift_date == today)
        .order_by(Shift.shift_type)
        .all()
    )
    shifts_out = []
    for s in shifts:
        s_orders = db.query(WorkOrder).options(joinedload(WorkOrder.act)).filter(WorkOrder.shift_id == s.id).all()
        s_total = len(s_orders)
        s_accepted = sum(1 for o in s_orders if o.status == WorkStatus.ACCEPTED)
        s_not_performed = sum(1 for o in s_orders if o.status in [WorkStatus.SKIPPED, WorkStatus.REJECTED])
        s_norm = sum(
            o.norm_hours for o in s_orders
            if o.status == WorkStatus.ACCEPTED and o.act and o.act.status == ActStatus.APPROVED
        )

        shifts_out.append(ShiftResultOut(
            shift_id=s.id,
            shift_date=s.shift_date,
            shift_type=s.shift_type,
            brigade_name=s.brigade.name if s.brigade else None,
            status=s.status,
            orders_total=s_total,
            orders_accepted=s_accepted,
            orders_not_performed=s_not_performed,
            norm_hours=round(s_norm, 2),
        ))

    # ── Ishchilar kesimi ──
    workers_stats = []
    active_workers = db.query(Worker).filter(
        Worker.is_active == True,
        Worker.is_field_worker == True
    ).limit(50).all()

    # Barcha ishchilarning oylik topshiriqlari BITTA so'rovda (N+1 yo'q)
    orders_by_worker: dict[int, list[WorkOrder]] = {w.id: [] for w in active_workers}
    if orders_by_worker:
        month_orders = db.query(WorkOrder).options(joinedload(WorkOrder.act)).filter(
            WorkOrder.worker_id.in_(list(orders_by_worker)),
            WorkOrder.work_date >= today.replace(day=1),
        ).all()
        for o in month_orders:
            orders_by_worker[o.worker_id].append(o)

    for w in active_workers:
        w_orders = orders_by_worker[w.id]

        assigned = sum(1 for o in w_orders if o.status == WorkStatus.ASSIGNED)
        in_prog = sum(1 for o in w_orders if o.status == WorkStatus.IN_PROGRESS)
        in_rev = sum(1 for o in w_orders if o.status in [WorkStatus.DONE_BY_WORKER, WorkStatus.CHECKED_BY_MASTER])
        accepted = sum(1 for o in w_orders if o.status == WorkStatus.ACCEPTED)
        rejected = sum(1 for o in w_orders if o.status == WorkStatus.REJECTED)
        skipped = sum(1 for o in w_orders if o.status == WorkStatus.SKIPPED)
        w_norm = sum(
            o.norm_hours for o in w_orders
            if o.status == WorkStatus.ACCEPTED and o.act and o.act.status == ActStatus.APPROVED
        )

        workers_stats.append(WorkerTaskStatOut(
            worker_id=w.id,
            worker_name=w.full_name,
            tabel_number=w.tabel_number,
            assigned=assigned,
            in_progress=in_prog,
            in_review=in_rev,
            accepted=accepted,
            rejected=rejected,
            skipped=skipped,
            norm_hours=round(w_norm, 2),
        ))

    return DashboardStatsOut(
        as_of=now,
        today_txk_machines_count=today_txk,
        in_txk_machines_count=in_txk,
        overdue_txk_machines_count=overdue_txk,
        current_shift_machines_count=current_shift_machines,
        machines_in_repair=in_repair,
        orders_total=orders_total,
        orders_accepted=orders_accepted,
        orders_in_progress=orders_in_progress,
        orders_in_review=orders_in_review,
        orders_pending=orders_pending,
        orders_rejected=orders_rejected,
        orders_skipped=orders_skipped,
        rejections_30d=rejections_30d,
        carryovers_open=carryovers_open,
        orders_overdue=orders_overdue,
        daily_norm_hours=round(daily_norm, 2) if daily_norm else 0.0,
        monthly_norm_hours=round(monthly_norm, 2) if monthly_norm else 0.0,
        brigades=brigades_out,
        shifts=shifts_out,
        workers=workers_stats,
    )


# ═══════ TZ 3.13 & 3.17: Ishchining oylik hisoboti ═══════
@router.get("/workers/{worker_id}", response_model=WorkerMonthlyReportOut)
def get_worker_monthly_report(
    worker_id: int,
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ishchining oylik elektron ish tarixi"""
    if current_user.role == UserRole.WORKER and (
        not current_user.worker or current_user.worker.id != worker_id
    ):
        raise HTTPException(403, "Faqat o'zingizning hisobotingizni ko'rishingiz mumkin")

    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(404, "Ishchi topilmadi")

    shifts_count = (
        db.query(ShiftRoster)
        .join(Shift, ShiftRoster.shift_id == Shift.id)
        .filter(
            ShiftRoster.worker_id == worker_id,
            func.extract('year', Shift.shift_date) == year,
            func.extract('month', Shift.shift_date) == month,
            ShiftRoster.is_present == True,
        )
        .count()
    )

    orders = (
        db.query(WorkOrder)
        .options(joinedload(WorkOrder.machine), joinedload(WorkOrder.act))
        .filter(
            WorkOrder.worker_id == worker_id,
            func.extract('year', WorkOrder.work_date) == year,
            func.extract('month', WorkOrder.work_date) == month,
            WorkOrder.status == WorkStatus.ACCEPTED,
        )
        .all()
    )

    countable = [o for o in orders if o.act and o.act.status == ActStatus.APPROVED]

    total_norm = sum((o.norm_hours or 0.0) for o in countable)
    machines = list({o.machine.garage_number for o in countable if o.machine})

    works = [
        WorkerWorkLineOut(
            work_date=o.work_date,
            shift_type=o.shift_type,
            garage_number=o.garage_number,
            item_number=o.item_number,
            work_name=o.work_name,
            norm_hours=o.norm_hours or 0.0,
        )
        for o in countable
    ]

    return WorkerMonthlyReportOut(
        worker_id=worker.id,
        tabel_number=worker.tabel_number,
        full_name=worker.full_name,
        profession=worker.profession,
        year=year,
        month=month,
        shifts_count=shifts_count,
        machines=machines,
        items_count=len(countable),
        total_norm_hours=round(total_norm, 2),
        works=works,
    )


# ═══════ TZ 3.14: Brigada oylik hisoboti ═══════
@router.get("/brigade", response_model=list[MonthlyBrigadeReportListOut])
def list_brigade_reports(
    year: int | None = Query(None),
    month: int | None = Query(None),
    brigade_id: int | None = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Brigada hisobotlari ro'yxati"""
    _require_roles(current_user, REPORT_CALC_ROLES, "Brigada hisobotlarini ko'rish uchun huquqingiz yo'q")
    q =db.query(MonthlyBrigadeReport).options(joinedload(MonthlyBrigadeReport.brigade))
    if year:
        q = q.filter(MonthlyBrigadeReport.year == year)
    if month:
        q = q.filter(MonthlyBrigadeReport.month == month)
    if brigade_id:
        q = q.filter(MonthlyBrigadeReport.brigade_id == brigade_id)

    rows = q.order_by(
        MonthlyBrigadeReport.year.desc(),
        MonthlyBrigadeReport.month.desc(),
        MonthlyBrigadeReport.brigade_id
    ).all()

    return [
        MonthlyBrigadeReportListOut(
            id=r.id,
            year=r.year,
            month=r.month,
            brigade_id=r.brigade_id,
            avg_workers_count=r.avg_workers_count,
            total_norm_hours=r.total_norm_hours,
            plan_norm_hours=r.plan_norm_hours,
            completion_percentage=r.completion_percentage,
            bonus_source=r.bonus_source,
            bonus_scheme_id=r.bonus_scheme_id,
            coefficient=r.coefficient,
            bonus_percentage=r.bonus_percentage,
            total_bonus_amount=r.total_bonus_amount,
            status=r.status,
            calculated_by_id=r.calculated_by_id,
            calculated_at=r.calculated_at,
            approved_by_id=r.approved_by_id,
            approved_at=r.approved_at,
            comment=r.comment,
            created_at=r.created_at,
            updated_at=r.updated_at,
            brigade_name=r.brigade.name if r.brigade else None
        )
        for r in rows
    ]


@router.post("/brigade/generate", response_model=MonthlyBrigadeReportOut)
def generate_monthly_brigade_report(
    body: MonthlyReportGenerate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """TZ 3.14: tasdiqlangan dalolatnomalardan brigada hisobotini shakllantirish"""
    _require_roles(current_user, REPORT_CALC_ROLES, "Hisobotni shakllantirish uchun huquqingiz yo'q")

    brigade =db.query(Brigade).filter(Brigade.id == body.brigade_id).first()
    if not brigade:
        raise HTTPException(404, "Brigada topilmadi")

    # Brigadaga tegishli faol ishchilar
    workers = db.query(Worker).filter(
        Worker.brigade_id == body.brigade_id,
        Worker.is_active == True
    ).all()

    # Mavjud hisobotni tekshirish
    report = db.query(MonthlyBrigadeReport).filter(
        MonthlyBrigadeReport.year == body.year,
        MonthlyBrigadeReport.month == body.month,
        MonthlyBrigadeReport.brigade_id == body.brigade_id,
    ).first()

    if not report:
        report = MonthlyBrigadeReport(
            year=body.year,
            month=body.month,
            brigade_id=body.brigade_id,
        )
        db.add(report)
        db.flush()
    else:
        if not body.keep_manual:
            db.query(MonthlyReportShiftRow).filter(
                MonthlyReportShiftRow.report_id == report.id
            ).delete()
            db.query(MonthlyWorkerSummary).filter(
                MonthlyWorkerSummary.report_id == report.id
            ).delete()
            db.flush()

    # Smenalarni hisoblash
    shifts = (
        db.query(Shift)
        .filter(
            Shift.brigade_id == body.brigade_id,
            func.extract('year', Shift.shift_date) == body.year,
            func.extract('month', Shift.shift_date) == body.month,
        )
        .order_by(Shift.shift_date, Shift.shift_type)
        .all()
    )

    total_norm = 0.0
    total_workers_sum = 0

    for s in shifts:
        workers_count = (
            db.query(ShiftRoster)
            .filter(ShiftRoster.shift_id == s.id, ShiftRoster.is_present == True)
            .count()
        )

        s_norm = (
            db.query(func.coalesce(func.sum(ActOfAcceptance.total_norm_hours), 0.0))
            .filter(
                ActOfAcceptance.shift_id == s.id,
                ActOfAcceptance.status == ActStatus.APPROVED,
            )
            .scalar()
        )

        existing_row = db.query(MonthlyReportShiftRow).filter(
            MonthlyReportShiftRow.report_id == report.id,
            MonthlyReportShiftRow.shift_date == s.shift_date,
            MonthlyReportShiftRow.shift_type == s.shift_type,
        ).first()

        if existing_row and existing_row.is_manual_override and body.keep_manual:
            total_norm += existing_row.norm_hours
            total_workers_sum += existing_row.workers_count
            continue

        if existing_row:
            existing_row.shift_id = s.id
            existing_row.workers_count = workers_count
            existing_row.norm_hours = round(s_norm, 2)
        else:
            row = MonthlyReportShiftRow(
                report_id=report.id,
                shift_id=s.id,
                shift_date=s.shift_date,
                shift_type=s.shift_type,
                workers_count=workers_count,
                norm_hours=round(s_norm, 2),
            )
            db.add(row)

        total_norm += s_norm
        total_workers_sum += workers_count

    # Har bir ishchi bo'yicha xulosani shakllantirish
    for w in workers:
        w_orders = (
            db.query(WorkOrder)
            .options(joinedload(WorkOrder.act))
            .filter(
                WorkOrder.worker_id == w.id,
                func.extract('year', WorkOrder.work_date) == body.year,
                func.extract('month', WorkOrder.work_date) == body.month,
                WorkOrder.status == WorkStatus.ACCEPTED,
            )
            .all()
        )

        countable = [o for o in w_orders if o.act and o.act.status == ActStatus.APPROVED]

        w_shifts = set(o.shift_id for o in countable if o.shift_id)
        w_machines = set(o.machine_id for o in countable if o.machine_id)
        w_norm = sum(o.norm_hours or 0.0 for o in countable)

        existing_summary = db.query(MonthlyWorkerSummary).filter(
            MonthlyWorkerSummary.report_id == report.id,
            MonthlyWorkerSummary.worker_id == w.id,
        ).first()

        if existing_summary:
            existing_summary.tabel_number = w.tabel_number
            existing_summary.full_name = w.full_name
            existing_summary.shifts_count = len(w_shifts)
            existing_summary.machines_count = len(w_machines)
            existing_summary.items_count = len(countable)
            existing_summary.norm_hours = round(w_norm, 2)
        else:
            summary = MonthlyWorkerSummary(
                report_id=report.id,
                worker_id=w.id,
                tabel_number=w.tabel_number,
                full_name=w.full_name,
                shifts_count=len(w_shifts),
                machines_count=len(w_machines),
                items_count=len(countable),
                norm_hours=round(w_norm, 2),
            )
            db.add(summary)

    # Yakuniy hisob-kitoblar (Toshkent vaqti bilan)
    avg_workers = (total_workers_sum / len(shifts)) if shifts else 0.0

    report.avg_workers_count = round(avg_workers, 2)
    report.total_norm_hours = round(total_norm, 2)
    report.status = MonthlyReportStatus.CALCULATED
    report.calculated_by_id = current_user.id
    report.calculated_at = now_tashkent()

    db.commit()
    db.refresh(report)

    return _report_to_out(report)


@router.get("/brigade/{report_id}", response_model=MonthlyBrigadeReportOut)
def get_brigade_report(report_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Brigada hisoboti batafsil"""
    _require_roles(current_user, REPORT_CALC_ROLES, "Brigada hisobotini ko'rish uchun huquqingiz yo'q")
    report =db.query(MonthlyBrigadeReport).options(
        joinedload(MonthlyBrigadeReport.brigade),
        joinedload(MonthlyBrigadeReport.shift_rows),
        joinedload(MonthlyBrigadeReport.worker_rows),
    ).filter(MonthlyBrigadeReport.id == report_id).first()

    if not report:
        raise HTTPException(404, "Hisobot topilmadi")
    return _report_to_out(report)


@router.patch("/brigade/{report_id}", response_model=MonthlyBrigadeReportOut)
def update_brigade_report(
    report_id: int,
    body: MonthlyReportUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Hisobotga qo'lda mukofot ko'rsatkichlarini kiritish"""
    _require_roles(current_user, REPORT_EDIT_ROLES, "Mukofot ko'rsatkichlarini faqat hisobchi yoki rahbar kiritadi")

    report =db.query(MonthlyBrigadeReport).filter(MonthlyBrigadeReport.id == report_id).first()
    if not report:
        raise HTTPException(404, "Hisobot topilmadi")

    if report.status == MonthlyReportStatus.APPROVED:
        raise HTTPException(400, "Tasdiqlangan hisobotni tahrirlab bo'lmaydi")

    update_data = body.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(report, k, v)

    db.commit()
    db.refresh(report)
    return _report_to_out(report)


@router.patch("/brigade/{report_id}/shift-rows/{row_id}", response_model=MonthlyBrigadeReportOut)
def update_shift_row(
    report_id: int,
    row_id: int,
    body: MonthlyReportShiftRowUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Smena qatorini qo'lda tahrirlash"""
    _require_roles(current_user, REPORT_EDIT_ROLES, "Hisobot qatorlarini faqat hisobchi yoki rahbar tahrirlaydi")

    report =db.query(MonthlyBrigadeReport).filter(MonthlyBrigadeReport.id == report_id).first()
    if not report:
        raise HTTPException(404, "Hisobot topilmadi")
    if report.status == MonthlyReportStatus.APPROVED:
        raise HTTPException(400, "Tasdiqlangan hisobotni tahrirlab bo'lmaydi")

    row = db.query(MonthlyReportShiftRow).filter(
        MonthlyReportShiftRow.id == row_id,
        MonthlyReportShiftRow.report_id == report_id,
    ).first()
    if not row:
        raise HTTPException(404, "Smena qatori topilmadi")

    update_data = body.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(row, k, v)
    row.is_manual_override = True

    db.commit()
    db.refresh(report)
    return _report_to_out(report)


@router.patch("/brigade/{report_id}/worker-rows/{row_id}", response_model=MonthlyBrigadeReportOut)
def update_worker_row(
    report_id: int,
    row_id: int,
    body: MonthlyWorkerSummaryUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ishchi qatorini qo'lda tahrirlash (mukofot)"""
    _require_roles(current_user, REPORT_EDIT_ROLES, "Mukofotni faqat hisobchi yoki rahbar kiritadi")

    report =db.query(MonthlyBrigadeReport).filter(MonthlyBrigadeReport.id == report_id).first()
    if not report:
        raise HTTPException(404, "Hisobot topilmadi")
    if report.status == MonthlyReportStatus.APPROVED:
        raise HTTPException(400, "Tasdiqlangan hisobotni tahrirlab bo'lmaydi")

    row = db.query(MonthlyWorkerSummary).filter(
        MonthlyWorkerSummary.id == row_id,
        MonthlyWorkerSummary.report_id == report_id,
    ).first()
    if not row:
        raise HTTPException(404, "Ishchi qatori topilmadi")

    if body.bonus_amount is not None:
        row.bonus_amount = body.bonus_amount

    db.commit()
    db.refresh(report)
    return _report_to_out(report)


@router.post("/brigade/{report_id}/action", response_model=MonthlyBrigadeReportOut)
def report_action(
    report_id: int,
    body: MonthlyReportAction,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Hisobotni tasdiqlash yoki qayta ochish (Toshkent vaqti bilan)"""
    report = db.query(MonthlyBrigadeReport).filter(MonthlyBrigadeReport.id == report_id).first()
    if not report:
        raise HTTPException(404, "Hisobot topilmadi")

    now = now_tashkent()

    if body.action == "approve":
        _require_roles(current_user, REPORT_APPROVE_ROLES, "Hisobotni faqat mas'ul rahbar yoki admin tasdiqlaydi")
        if report.status != MonthlyReportStatus.CALCULATED:
            raise HTTPException(400, "Faqat CALCULATED holatdagi hisobotni tasdiqlash mumkin")
        report.status = MonthlyReportStatus.APPROVED
        report.approved_by_id = current_user.id
        report.approved_at = now

    elif body.action == "reopen":
        _require_roles(current_user, {UserRole.ADMIN}, "Tasdiqlangan hisobotni faqat admin qayta ochadi")
        if report.status != MonthlyReportStatus.APPROVED:
            raise HTTPException(400, "Faqat APPROVED holatdagi hisobotni qayta ochish mumkin")
        report.status = MonthlyReportStatus.CALCULATED
        report.approved_by_id = None
        report.approved_at = None
        report.comment = body.comment

    else:
        raise HTTPException(400, "Noto'g'ri amal")

    db.commit()
    db.refresh(report)
    return _report_to_out(report)


# ═══════ TZ 3.15: Mukofot qoidalari ═══════
@router.get("/bonus-schemes", response_model=list[BonusSchemeOut])
def list_bonus_schemes(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Mukofot qoidalari ro'yxati"""
    return db.query(BonusScheme).order_by(BonusScheme.valid_from.desc()).all()


@router.post("/bonus-schemes", response_model=BonusSchemeOut, status_code=status.HTTP_201_CREATED)
def create_bonus_scheme(
    body: BonusSchemeCreate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Yangi mukofot qoidasi"""
    scheme = BonusScheme(**body.model_dump())
    db.add(scheme)
    db.commit()
    db.refresh(scheme)
    return scheme


@router.patch("/bonus-schemes/{scheme_id}", response_model=BonusSchemeOut)
def update_bonus_scheme(
    scheme_id: int,
    body: BonusSchemeUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Mukofot qoidasini tahrirlash"""
    scheme = db.query(BonusScheme).filter(BonusScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(404, "Mukofot qoidasi topilmadi")

    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(scheme, k, v)

    db.commit()
    db.refresh(scheme)
    return scheme


@router.delete("/bonus-schemes/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bonus_scheme(
    scheme_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Mukofot qoidasini o'chirish (soft delete)"""
    scheme = db.query(BonusScheme).filter(BonusScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(404, "Mukofot qoidasi topilmadi")

    scheme.is_active = False
    db.commit()


# ═══════ TZ 3.19 & 3.20: Hisobotlarni eksport qilish (IDEAL VERSIYA) ═══════
@router.get("/brigade/{report_id}/export/excel")
def export_brigade_report_excel(
    report_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """TZ 3.19, 3.20: Brigada oylik hisobotini mukammal Excel formatida yuklab olish"""
    _require_roles(current_user, REPORT_CALC_ROLES, "Hisobotni yuklab olish uchun huquqingiz yo'q")
    report =db.query(MonthlyBrigadeReport).options(
        joinedload(MonthlyBrigadeReport.brigade),
        joinedload(MonthlyBrigadeReport.shift_rows),
        joinedload(MonthlyBrigadeReport.worker_rows)
    ).filter(MonthlyBrigadeReport.id == report_id).first()
    
    if not report:
        raise HTTPException(404, "Hisobot topilmadi")
        
    wb = Workbook()
    ws = wb.active
    ws.title = f"{report.year}-{report.month} Hisobot"
    
    # ── STILLAR VA RANG PALITRASI ──
    font_main_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    font_section_title = Font(name="Calibri", size=11, bold=True, color="1E3A8A")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=10, bold=True)
    font_regular = Font(name="Calibri", size=10)
    
    fill_main_title = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")  # To'q ko'k
    fill_shift_head = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")  # Moviy
    fill_worker_head = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid") # To'q yashil/Teal
    fill_section_bg = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid") # Ochiq kulrang
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    
    border_thin = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1")
    )
    
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")
    
    # ── 1. ASOSIY SARLAVHA (BANNER) ──
    ws.merge_cells("A1:G1")
    title_cell = ws.cell(row=1, column=1)
    title_cell.value = "BRIGADA BO'YICHA OYLIK ME'YOR-SOAT VA MUKOFOT HISOBOTI"
    title_cell.font = font_main_title
    title_cell.fill = fill_main_title
    title_cell.alignment = align_center
    ws.row_dimensions[1].height = 36
    
    # ── 2. PASPORT VA METRIKALAR ──
    ws.append([]) # 2-qator bo'sh
    
    metadata = [
        ("Brigada nomi:", report.brigade.name if report.brigade else "Noma'lum"),
        ("Hisobot davri:", f"{report.year}-yil, {report.month}-oy"),
        ("Jami me'yor-soat:", f"{report.total_norm_hours} soat"),
        ("Reja ko'rsatkichi:", f"{report.plan_norm_hours or 0} soat"),
        ("Bajarilish foizi:", f"{report.completion_percentage or 0}%"),
        ("Mukofot koeffitsiyenti:", report.coefficient or 0.0),
        ("Jami mukofot miqdori:", f"{report.total_bonus_amount or 0} so'm"),
        ("Hisobot holati:", "Tasdiqlangan" if report.status == MonthlyReportStatus.APPROVED else "Hisoblangan"),
    ]
    
    start_row = 3
    for idx, (label, val) in enumerate(metadata):
        r = start_row + idx
        c_lbl = ws.cell(row=r, column=1, value=label)
        c_lbl.font = font_bold
        c_lbl.alignment = align_left
        
        c_val = ws.cell(row=r, column=2, value=val)
        c_val.font = font_regular
        c_val.alignment = align_left
    
    ws.append([]) # Bo'sh qator
    
    # ── 3. SMENALAR KESIMIDAGI JADVAL ──
    r_shift_title = ws.max_row + 1
    ws.merge_cells(f"A{r_shift_title}:F{r_shift_title}")
    s_title = ws.cell(row=r_shift_title, column=1, value="1. SMENALAR KESIMIDAGI TAQSIMOT")
    s_title.font = font_section_title
    s_title.fill = fill_section_bg
    s_title.alignment = align_left
    ws.row_dimensions[r_shift_title].height = 24
    
    shift_headers = ["Sana", "Smena turi", "Ishchilar soni", "Me'yor-soat (+h)", "Mukofot miqdori", "Izoh"]
    ws.append(shift_headers)
    r_shift_head = ws.max_row
    ws.row_dimensions[r_shift_head].height = 22
    
    for col_idx in range(1, 7):
        cell = ws.cell(row=r_shift_head, column=col_idx)
        cell.font = font_header
        cell.fill = fill_shift_head
        cell.alignment = align_center
        cell.border = border_thin
        
    for idx, row in enumerate(report.shift_rows):
        ws.append([
            str(row.shift_date),
            "Kunduzgi" if row.shift_type == ShiftType.DAY else "Tungi",
            row.workers_count,
            row.norm_hours,
            row.bonus_amount or 0.0,
            row.note or ""
        ])
        curr_row = ws.max_row
        ws.row_dimensions[curr_row].height = 20
        for col_idx in range(1, 7):
            cell = ws.cell(row=curr_row, column=col_idx)
            cell.font = font_regular
            cell.alignment = align_center
            cell.border = border_thin
            if idx % 2 == 1:
                cell.fill = fill_zebra
                
    ws.append([]) # Bo'sh qator
    
    # ── 4. ISHCHILAR KESIMIDAGI JADVAL (REYTING) ──
    r_worker_title = ws.max_row + 1
    ws.merge_cells(f"A{r_worker_title}:G{r_worker_title}")
    w_title = ws.cell(row=r_worker_title, column=1, value="2. ISHCHILAR (CHILANGARLAR) KESIMIDAGI TAQSIMOT")
    w_title.font = font_section_title
    w_title.fill = fill_section_bg
    w_title.alignment = align_left
    ws.row_dimensions[r_worker_title].height = 24
    
    worker_headers = ["Tabel №", "Chilangar F.I.SH", "Smenalar soni", "Mashinalar soni", "Bajarilgan ishlar", "Jami me'yor-soat", "Mukofot miqdori"]
    ws.append(worker_headers)
    r_worker_head = ws.max_row
    ws.row_dimensions[r_worker_head].height = 22
    
    for col_idx in range(1, 8):
        cell = ws.cell(row=r_worker_head, column=col_idx)
        cell.font = font_header
        cell.fill = fill_worker_head
        cell.alignment = align_center
        cell.border = border_thin
        
    # Ishchilarni eng ko'p soat ishlaganiga qarab saralaymiz
    sorted_workers = sorted(report.worker_rows, key=lambda x: (x.norm_hours or 0), reverse=True)
    
    for idx, w in enumerate(sorted_workers):
        ws.append([
            f"#{w.tabel_number}",
            w.full_name,
            f"{w.shifts_count} ta",
            f"{w.machines_count} ta",
            f"{w.items_count} ta",
            w.norm_hours,
            w.bonus_amount or 0.0
        ])
        curr_row = ws.max_row
        ws.row_dimensions[curr_row].height = 20
        for col_idx in range(1, 8):
            cell = ws.cell(row=curr_row, column=col_idx)
            cell.font = font_bold if col_idx == 6 else font_regular
            cell.alignment = align_left if col_idx == 2 else align_center
            cell.border = border_thin
            if idx % 2 == 1:
                cell.fill = fill_zebra
                
    # ── 5. XATOSIZ AVTOMATIK USTUN KANGLIKLARI (Auto-fit) ──
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        
        # 1 va 2-qator (birlashgan banner) hisobga olinmaydi:
        for row_idx in range(3, ws.max_row + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            if cell.value and type(cell).__name__ != 'MergedCell':
                max_len = max(max_len, len(str(cell.value)))
                
        # Matn sig'ishi uchun qulay kenglik
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)
        
    file_stream = io.BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)
    
    brigade_name = report.brigade.name if report.brigade else 'Brigada'
    filename = f"Brigada_Hisoboti_{brigade_name}_{report.year}_{report.month}.xlsx"
    # HTTP sarlavhasi faqat latin-1: kirill/maxsus belgili nom uchun RFC 5987 (filename*) ishlatiladi
    ascii_name = filename.encode("ascii", "ignore").decode() or "Brigada_Hisoboti.xlsx"
    ascii_name = ascii_name.replace('"', "").replace("\\", "")
    disposition = f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename)}"

    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": disposition}
    )

# ═══════ Yordamchi funksiyalar ═══════
def _report_to_out(report: MonthlyBrigadeReport) -> MonthlyBrigadeReportOut:
    """Hisobotni to'liq output ga o'tkazish"""
    base = MonthlyBrigadeReportListOut(
        id=report.id,
        year=report.year,
        month=report.month,
        brigade_id=report.brigade_id,
        avg_workers_count=report.avg_workers_count,
        total_norm_hours=report.total_norm_hours,
        plan_norm_hours=report.plan_norm_hours,
        completion_percentage=report.completion_percentage,
        bonus_source=report.bonus_source,
        bonus_scheme_id=report.bonus_scheme_id,
        coefficient=report.coefficient,
        bonus_percentage=report.bonus_percentage,
        total_bonus_amount=report.total_bonus_amount,
        status=report.status,
        calculated_by_id=report.calculated_by_id,
        calculated_at=report.calculated_at,
        approved_by_id=report.approved_by_id,
        approved_at=report.approved_at,
        comment=report.comment,
        created_at=report.created_at,
        updated_at=report.updated_at,
        brigade_name=report.brigade.name if report.brigade else None,
    )

    return MonthlyBrigadeReportOut(
        **base.model_dump(),
        shift_rows=report.shift_rows,
        worker_rows=report.worker_rows,
    )