"""
UAT Monitoring API — FastAPI + SQLAdmin (TZ 2457)

Admin panel qoidalari:
  * Audit talab qilinadigan jadvallar admin panelda FAQAT o'qish uchun.
  * Reglament punktlaridagi har bir o'zgarish ReglamentWorkHistory ga yoziladi (TZ 3.3).
  * Mukofot hozircha qo'lda kiritiladi (TZ 3.15).
"""

import datetime as dt
from datetime import datetime, date, time
import enum
import logging
from logging.handlers import RotatingFileHandler
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import ClassVar

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import inspect, text
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import Response
from wtforms import PasswordField
from wtforms.validators import Optional
from apscheduler.schedulers.background import BackgroundScheduler
from app.services.taksirovka_sync import sync_moto_hours
from app.services.db_backup import backup_database
from app.config import get_settings
from app.core.security import get_password_hash, verify_password
from app.routers.auth import login_rate_key, login_is_blocked, login_register_fail, login_clear_fails
from app.core.utils import now_tashkent
from app.database import SessionLocal, engine
from app.models import (
    ActHistory, ActItem, ActOfAcceptance, BonusScheme, Base, Brigade, Machine,
    MachineConsumable, Consumable, ConsumableModel, MaintenancePlan, MonthlyBrigadeReport, MonthlyReportShiftRow,
    MonthlyReportStatus, MonthlyWorkerSummary, MotoHoursReading, PartItem, Reglament,
    ReglamentSection, ReglamentWork, ReglamentWorkHistory, RepairRecord, SafetyMeasure,
    Shift, ShiftRoster, User, Worker, WorkOrder, WorkOrderHistory, Profession,
    WorkReason, MachineCarryoverWork, AppSettings,
)
from app.routers import (
    acts,
    ai_import,
    auth,
    brigades,
    consumables,
    machines,
    maintenance_plans,
    reglaments,
    reports,
    safety_measures,
    shift_rosters,
    shifts,
    work_orders,
    workers,
    professions,
    roles,
    reasons,
    carryovers,
    settings as settings_router,
)
settings = get_settings()


def _setup_logging() -> None:
    """Konsol + aylanib yoziladigan fayl (24/7 ishda disk to'lib qolmasligi uchun 10 MB x 5)."""
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if settings.LOG_FILE:
        log_path = Path(settings.LOG_FILE)
        if not log_path.is_absolute():
            log_path = Path(__file__).resolve().parent.parent / log_path
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(RotatingFileHandler(log_path, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"))
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )


_setup_logging()
logger = logging.getLogger("uat")

# Admin panelga kira oladigan rollar
PANEL_ROLES = {"admin", "engineer", "manager", "chief", "accountant"}

def flt(*columns):
    """SQLAdmin ustun filtrlari ro'yxatini qaytaradi"""
    return list(columns)


# ═══════════════════════════════════════════════════════════
# STARTUP & LIFESPAN (SEED BUTUNLAY OLIB TASHLANDI)
# ═══════════════════════════════════════════════════════════
def _ensure_current_schema() -> None:
    """
    Baza sxemasi FAQAT Alembic orqali boshqariladi (create_all ishlatilmaydi).
    Server ishga tushganda baza oxirgi migratsiyada (head) ekanligi tekshiriladi:
      * production: mos kelmasa server ishga tushmaydi;
      * development: ogohlantirish yoziladi.
    """
    from alembic.config import Config
    from alembic.runtime.migration import MigrationContext
    from alembic.script import ScriptDirectory

    hint = "Backend papkasida 'alembic upgrade head' buyrug'ini bajaring."
    ini_path = Path(__file__).resolve().parent.parent / "alembic.ini"
    cfg = Config(str(ini_path))
    cfg.set_main_option("script_location", str(ini_path.parent / "alembic"))
    heads = set(ScriptDirectory.from_config(cfg).get_heads())

    with engine.connect() as conn:
        current = set(MigrationContext.configure(conn).get_current_heads())
        has_tables = bool(inspect(conn).get_table_names())

    if current == heads:
        return

    if not has_tables:
        msg = f"Ma'lumotlar bazasi bo'sh. {hint}"
    else:
        msg = (
            f"Baza sxemasi eskirgan: bazada {sorted(current) or 'versiya yo`q'}, "
            f"kodda {sorted(heads)}. {hint}"
        )
    if settings.is_production or not has_tables:
        raise RuntimeError(msg)
    logger.warning("⚠️ %s", msg)

def scheduled_sync_job():
    db = SessionLocal()
    try:
        result = sync_moto_hours(db)
        logger.info(
            "Taksirovka sync: jami=%s, MSSQL=%s, yangilandi=%s, o'zgarmadi=%s, topilmadi=%s",
            result["total_machines"], result["mssql_rows"], result["updated"],
            result["unchanged"], result["not_found"],
        )
        if result["not_found_list"]:
            logger.warning("Topilmagan garaj raqamlari: %s", result["not_found_list"])
    except Exception:
        db.rollback()
        logger.exception("Taksirovka sinxronlashda xatolik")
    finally:
        db.close()


# Fondagi rejalashtiruvchi
scheduler = BackgroundScheduler(timezone="Asia/Tashkent")
# Har kuni 08:30 va 20:30 da avtomatik ishlaydi
scheduler.add_job(
    scheduled_sync_job,
    "cron",
    hour="8,20",
    minute=30,
    id="moto_sync_cron",
    max_instances=1,
    coalesce=True,
    misfire_grace_time=3600,
)


def scheduled_backup_job():
    try:
        backup_database()
    except Exception:
        logger.exception("Bazani zaxiralashda xatolik")


# Har kuni 03:00 da bazaning zaxira nusxasi (oxirgi BACKUP_KEEP_COUNT tasi saqlanadi)
scheduler.add_job(
    scheduled_backup_job,
    "cron",
    hour=3,
    minute=0,
    id="db_backup_cron",
    max_instances=1,
    coalesce=True,
    misfire_grace_time=6 * 3600,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Ma'lumotlar bazasi sxemasi tekshirilmoqda...")
    problems = settings.production_problems()
    if problems and settings.is_production:
        raise RuntimeError("Xavfsizlik sozlamalari xato: " + "; ".join(problems))
    for p in problems + settings.production_warnings():
        logger.warning("⚠️ %s", p)
    _ensure_current_schema()   # sxema faqat Alembic orqali (create_all olib tashlandi)

    if settings.SCHEDULER_ENABLED:
        scheduler.start()
        # Server ishga tushishi bilan 1 marta, fon oqimida (serverni kutdirmaydi)
        scheduler.add_job(scheduled_sync_job, id="moto_sync_startup", max_instances=1)
        logger.info("Taksirovka avto-sinxronizatsiya yoqildi (hozir 1 marta + 08:30 va 20:30)")
    else:
        logger.info("Taksirovka avto-sinxronizatsiya o'chirilgan (SCHEDULER_ENABLED=false)")

    yield

    if scheduler.running:
        scheduler.shutdown(wait=False)
    logger.info("Server to'xtatildi")

app = FastAPI(
    title="UAT Monitoring API",
    description="NKMK Avtomobil transport boshqarmasi — TZ 2457 monitoring tizimi",
    version="3.0.0",
    lifespan=lifespan,
    # Production da API hujjatlari (/docs, /redoc, /openapi.json) yopiq — tizim tuzilishi tashqariga ochilmaydi
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)


# ═══════════════════════════════════════════════════════════
# ADMIN PANEL MUKAMMAL DIZAYNI VA MENYU HOLATINI ESLAB QOLISH (CSS + JS)
# ═══════════════════════════════════════════════════════════
ADMIN_INJECTION = """
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
<style>
    /* Chap navbar umumiy konteyneri */
    .navbar-vertical.navbar-expand-lg { 
        width: 260px !important; 
        background: #090d16 !important; 
        border-right: 1px solid #1e293b !important; 
        font-size: 0.82rem !important;
    }
    .page-wrapper { 
        margin-left: 260px !important; 
        background-color: #f8fafc !important; 
    }
    @media (max-width: 991.98px) { 
        .page-wrapper { margin-left: 0 !important; } 
    }

    /* Logotip va sarlavha */
    .navbar-vertical .navbar-brand { 
        padding: 1.1rem 1.25rem !important; 
        font-size: 1.05rem !important; 
        font-weight: 800 !important; 
        color: #38bdf8 !important; 
        border-bottom: 1px solid #1e293b !important; 
        letter-spacing: -0.02em !important;
    }

    /* Kategoriya (Guruh) sarlavhalari */
    .navbar-vertical .dropdown-toggle {
        font-weight: 700 !important;
        color: #cbd5e1 !important;
        padding: 8px 12px !important;
        margin: 2px 8px !important;
        border-radius: 6px !important;
        font-size: 0.81rem !important;
        transition: all 0.15s ease !important;
    }
    .navbar-vertical .dropdown-toggle:hover {
        background: #1e293b !important;
        color: #ffffff !important;
    }

    /* Ichki menyu elementlari */
    .navbar-vertical .dropdown-menu {
        background: #0d1322 !important;
        border: 1px solid #1e293b !important;
        margin: 2px 8px 4px 8px !important;
        border-radius: 8px !important;
        padding: 4px !important;
    }
    .navbar-vertical .dropdown-item {
        color: #94a3b8 !important;
        padding: 6px 12px 6px 24px !important;
        font-size: 0.79rem !important;
        border-radius: 6px !important;
        font-weight: 500 !important;
    }
    .navbar-vertical .dropdown-item:hover {
        color: #ffffff !important;
        background: #1e293b !important;
    }
    .navbar-vertical .dropdown-item.active {
        background: #2563eb !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    /* Oddiy havolalar */
    .navbar-vertical .nav-link { 
        color: #94a3b8 !important; 
        padding: 8px 12px !important; 
        margin: 2px 8px !important; 
        border-radius: 6px !important; 
        font-size: 0.81rem !important;
        font-weight: 500 !important;
        transition: all 0.15s ease !important; 
    }
    .navbar-vertical .nav-link:hover { 
        color: #ffffff !important; 
        background: #1e293b !important; 
    }
    .navbar-vertical .nav-item.active > .nav-link,
    .navbar-vertical .nav-link.active { 
        background: #2563eb !important; 
        color: #ffffff !important; 
        font-weight: 600 !important; 
    }

    /* Ingichka toza scrollbar */
    .navbar-vertical::-webkit-scrollbar { width: 4px; }
    .navbar-vertical::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }

    /* SQLAdmin tugmalari */
    .btn-primary { background: #2563eb !important; border-color: #2563eb !important; }
</style>

<script>
document.addEventListener("DOMContentLoaded", function() {
    const toggles = document.querySelectorAll('.navbar-vertical .dropdown-toggle');
    
    toggles.forEach(function(btn) {
        const parent = btn.closest('.nav-item') || btn.parentElement;
        const menu = parent.querySelector('.dropdown-menu');
        if (!menu) return;

        const categoryKey = 'sqladmin_cat_' + btn.textContent.trim().replace(/[^a-zA-Z0-9]/g, '_');
        const hasActiveItem = menu.querySelector('.active') !== null;

        if (hasActiveItem) {
            menu.classList.add('show');
            btn.setAttribute('aria-expanded', 'true');
        } else {
            const savedState = localStorage.getItem(categoryKey);
            if (savedState === 'open') {
                menu.classList.add('show');
                btn.setAttribute('aria-expanded', 'true');
            } else {
                menu.classList.remove('show');
                btn.setAttribute('aria-expanded', 'false');
            }
        }

        btn.addEventListener('click', function() {
            setTimeout(function() {
                const isOpen = menu.classList.contains('show');
                localStorage.setItem(categoryKey, isOpen ? 'open' : 'closed');
            }, 150);
        });
    });
});
</script>
"""

class AdminThemeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        content_type = response.headers.get("content-type", "")
        if not (request.url.path.startswith("/admin") and "text/html" in content_type):
            return response
        body = b"".join([chunk async for chunk in response.body_iterator])
        text = body.decode("utf-8", errors="ignore")
        if "</head>" in text:
            text = text.replace("</head>", f"{ADMIN_INJECTION}</head>", 1)
        out = text.encode("utf-8")
        new = Response(content=out, status_code=response.status_code)
        new.raw_headers = [(k, v) for k, v in response.raw_headers if k.lower() != b"content-length"] + [(b"content-length", str(len(out)).encode())]
        return new

app.add_middleware(AdminThemeMiddleware)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Brauzer darajasidagi himoya: clickjacking, MIME-sniffing, referer sizishi."""
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        if request.url.path.startswith("/api/"):
            # API javoblari (token, shaxsiy ma'lumot) brauzer/proksi keshida qolmasin
            response.headers.setdefault("Cache-Control", "no-store")
        return response


app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]
is_wildcard = "*" in origins or not origins

app.add_middleware(
    CORSMiddleware,
    # Agar wildcard bo'lsa ham, allow_origin_regex orqali barcha originlarga + credentials'ga ruxsat beramiz:
    allow_origins=[] if is_wildcard else origins,
    allow_origin_regex=".*" if is_wildcard else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

uploads_path = Path("uploads")
uploads_path.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# ═══════════════════════════════════════════════════════════
# ADMIN AUTENTIFIKATSIYA
# ═══════════════════════════════════════════════════════════
class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = str(form.get("username") or "").strip()
        password = str(form.get("password") or "")

        # Parolni tanlab topishdan himoya (API login bilan bir xil cheklov: 5 xato / 5 daqiqa)
        key = "admin|" + login_rate_key(request, username)
        if login_is_blocked(key):
            return False
        ok = self._check(request, username, password)
        if ok:
            login_clear_fails(key)
        else:
            login_register_fail(key)
        return ok

    def _check(self, request: Request, username: str, password: str) -> bool:
        # compare_digest faqat baytlar bilan ishonchli (lotin bo'lmagan harflarda str TypeError beradi)
        if secrets.compare_digest(username.encode("utf-8"), settings.ADMIN_USERNAME.encode("utf-8")) \
                and secrets.compare_digest(password.encode("utf-8"), settings.ADMIN_PASSWORD.encode("utf-8")):
            request.session.update({"admin_user_id": "root_admin", "admin_role": "admin", "admin_username": username, "admin_can_edit_norms": True})
            return True

        db = SessionLocal()
        try:
            user = db.query(User).filter(User.username == username).first()
            if user and user.is_active and verify_password(password, user.password_hash) and user.role.value in PANEL_ROLES:
                request.session.update({
                    "admin_user_id": str(user.id), "admin_role": user.role.value,
                    "admin_username": user.username, "admin_can_edit_norms": bool(user.can_edit_norms),
                })
                return True
        finally:
            db.close()
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        uid = request.session.get("admin_user_id")
        if not uid:
            return False
        if uid == "root_admin":
            return True
        # Akkaunt bloklangan yoki roli o'zgargan bo'lsa — eski sessiya ham darhol yaroqsiz
        db = SessionLocal()
        try:
            user = db.get(User, int(uid)) if str(uid).isdigit() else None
            if not user or not user.is_active or user.role.value not in PANEL_ROLES:
                request.session.clear()
                return False
            request.session["admin_role"] = user.role.value
            request.session["admin_can_edit_norms"] = bool(user.can_edit_norms)
            return True
        finally:
            db.close()

admin_auth = AdminAuth(secret_key=settings.SECRET_KEY)


# ═══════════════════════════════════════════════════════════
# ADMIN PANEL VIEW KLASSLARI
# ═══════════════════════════════════════════════════════════
def _session_user_id(request: Request) -> int | None:
    raw = request.session.get("admin_user_id", "")
    return int(raw) if str(raw).isdigit() else None

class RoleModelView(ModelView):
    view_roles: ClassVar[set[str]] = PANEL_ROLES
    edit_roles: ClassVar[set[str]] = {"admin"}
    edit_flag: ClassVar[str | None] = None
    page_size = 25
    page_size_options = [25, 50, 100]
    form_excluded_columns = ["created_at", "updated_at"]

    def __init__(self) -> None:
        if not getattr(self, "form_columns", None):
            collections = [r.key for r in inspect(self.model).relationships if r.uselist]
            self.form_excluded_columns = list({*self.form_excluded_columns, *collections})
        super().__init__()

    @staticmethod
    def _role(request: Request) -> str:
        return request.session.get("admin_role", "")

    def is_accessible(self, request: Request) -> bool:
        role = self._role(request)
        return role == "admin" or role in self.view_roles

    def is_visible(self, request: Request) -> bool:
        return self.is_accessible(request)

    def _can_write(self, request: Request) -> bool:
        role = self._role(request)
        if role == "admin" or role in self.edit_roles:
            return True
        return bool(self.edit_flag and request.session.get(f"admin_{self.edit_flag}"))

    def _require_write(self, request: Request) -> None:
        if not self._can_write(request):
            raise ValueError("Bu amalni bajarish uchun huquqingiz yo'q.")

    async def on_model_change(self, data: dict, model, is_created: bool, request: Request) -> None:
        self._require_write(request)

    async def delete_model(self, request: Request, pk) -> None:
        if not self._can_write(request):
            raise HTTPException(status_code=403, detail="Huquq yo'q")
        await super().delete_model(request, pk)

class ReadOnlyView(RoleModelView):
    can_create = False
    can_edit = False
    can_delete = False


# 1. XAVFSIZLIK
class UserAdmin(RoleModelView, model=User):
    view_roles = edit_roles = {"admin"}
    column_list = [User.id, User.username, User.full_name, User.role, User.is_active, User.can_edit_norms, User.can_revise_approved_acts]
    column_searchable_list = [User.username, User.full_name]
    column_filters = flt(User.role, User.is_active)
    form_columns = [User.username, User.full_name, User.role, User.is_active, User.can_edit_norms, User.can_revise_approved_acts, User.password_hash]
    form_overrides = {"password_hash": PasswordField}
    form_args = {"password_hash": {"label": "Parol (tahrirda bo'sh qoldirsangiz o'zgarmaydi)", "validators": [Optional()]}}
    can_delete = False
    name, name_plural = "Foydalanuvchi", "Foydalanuvchilar"
    category, icon = "🔐 Xavfsizlik", "fa-solid fa-user-shield"

    async def on_model_change(self, data: dict, model: User, is_created: bool, request: Request) -> None:
        self._require_write(request)
        raw_password = data.get("password_hash")
        if is_created:
            if not raw_password: raise ValueError("Yangi foydalanuvchi uchun parol majburiy!")
            data["password_hash"] = get_password_hash(raw_password)
        elif raw_password and raw_password != model.password_hash:
            data["password_hash"] = get_password_hash(raw_password)
        else:
            data["password_hash"] = model.password_hash

# 2. TRANSPORT VA TXK
class MachineAdmin(RoleModelView, model=Machine):
    edit_roles = {"admin", "engineer"}
    column_list = [Machine.garage_number, Machine.manufacturer, Machine.model, Machine.status, Machine.moto_hours, Machine.last_txk_hours, Machine.next_txk_hours, Machine.is_active]
    column_searchable_list = [Machine.garage_number, Machine.model, Machine.manufacturer]
    column_filters = flt(Machine.status, Machine.manufacturer, Machine.location, Machine.is_active)
    can_delete = False
    name, name_plural = "Avtosamosval", "Avtosamosvallar"
    category, icon = "🚛 Transport", "fa-solid fa-truck"

class MaintenancePlanAdmin(RoleModelView, model=MaintenancePlan):
    edit_roles = {"admin", "engineer"}
    column_list = [MaintenancePlan.id, MaintenancePlan.plan_date, MaintenancePlan.shift_type, MaintenancePlan.machine, MaintenancePlan.txk_type, MaintenancePlan.status]
    column_filters = flt(MaintenancePlan.plan_date, MaintenancePlan.shift_type, MaintenancePlan.status)
    can_delete = False
    name, name_plural = "Kunlik TXK rejasi", "Kunlik TXK rejalari"
    category, icon = "🚛 Transport", "fa-solid fa-calendar-check"

class MotoHoursReadingAdmin(RoleModelView, model=MotoHoursReading):
    edit_roles = {"admin", "engineer"}
    column_list = [MotoHoursReading.id, MotoHoursReading.machine, MotoHoursReading.reading_date, MotoHoursReading.hours]
    column_filters = flt(MotoHoursReading.reading_date)
    name, name_plural = "Moto-soat ko'rsatkichi", "Moto-soat ko'rsatkichlari"
    category, icon = "🚛 Transport", "fa-solid fa-gauge"

class ConsumableAdmin(RoleModelView, model=Consumable):
    edit_roles = {"admin", "engineer"}
    column_list = [Consumable.id, Consumable.name, Consumable.consumable_type, Consumable.brand, Consumable.part_number, Consumable.unit, Consumable.is_active]
    column_searchable_list = [Consumable.name, Consumable.part_number, Consumable.brand]
    column_filters = flt(Consumable.consumable_type, Consumable.is_active)
    form_excluded_columns = ["created_at", "updated_at", "model_links", "dedupe_key"]
    can_delete = False
    name, name_plural = "Ehtiyot qism (katalog)", "Ehtiyot qismlar katalogi"
    category, icon = "🚛 Transport", "fa-solid fa-boxes-stacked"


class ConsumableModelAdmin(ReadOnlyView, model=ConsumableModel):
    column_list = [ConsumableModel.id, ConsumableModel.consumable, ConsumableModel.manufacturer, ConsumableModel.model, ConsumableModel.quantity, ConsumableModel.interval_hours]
    column_searchable_list = [ConsumableModel.model, ConsumableModel.manufacturer]
    name, name_plural = "Qism → model", "Qismlar modellarda"
    category, icon = "🚛 Transport", "fa-solid fa-link"


class MachineConsumableAdmin(ReadOnlyView, model=MachineConsumable):
    column_list = [MachineConsumable.id, MachineConsumable.machine, MachineConsumable.name, MachineConsumable.consumable_type, MachineConsumable.quantity]
    column_filters = flt(MachineConsumable.consumable_type)
    name, name_plural = "Moy va filtrlar (eski arxiv)", "Moy va filtrlar (eski arxiv)"
    category, icon = "🚛 Transport", "fa-solid fa-oil-can"

class RepairRecordAdmin(RoleModelView, model=RepairRecord):
    edit_roles = {"admin", "engineer"}
    column_list = [RepairRecord.id, RepairRecord.machine, RepairRecord.repair_type, RepairRecord.status, RepairRecord.started_at]
    column_filters = flt(RepairRecord.status, RepairRecord.repair_type)
    can_delete = False
    name, name_plural = "Navbatdan tashqari tamir", "Navbatdan tashqari tamirlar"
    category, icon = "🚛 Transport", "fa-solid fa-wrench"

# 3. KADRLAR VA SMENALAR
class BrigadeAdmin(RoleModelView, model=Brigade):
    edit_roles = {"admin", "manager"}
    column_list = [Brigade.id, Brigade.name, Brigade.leader, Brigade.is_active]
    column_searchable_list = [Brigade.name]
    can_delete = False
    name, name_plural = "Brigada", "Brigadalar"
    category, icon = "👥 Kadrlar", "fa-solid fa-users"

class WorkerAdmin(RoleModelView, model=Worker):
    edit_roles = {"admin", "manager"}
    column_list = [
        Worker.tabel_number, 
        Worker.full_name, 
        Worker.rfid_card,
        Worker.profession, 
        Worker.rank, 
        Worker.brigade, 
        Worker.is_field_worker, 
        Worker.is_active
    ]
    column_searchable_list = [Worker.tabel_number, Worker.full_name, Worker.profession, Worker.rfid_card]
    column_filters = flt(Worker.is_active, Worker.is_field_worker, Worker.rank)
    form_columns = [
        Worker.tabel_number, 
        Worker.full_name, 
        Worker.rfid_card,
        Worker.profession, 
        Worker.position, 
        Worker.department, 
        Worker.rank, 
        Worker.shift_pattern, 
        Worker.shift_start_date, 
        Worker.brigade, 
        Worker.user_id, 
        Worker.is_field_worker, 
        Worker.is_active
    ]
    can_delete = False
    name, name_plural = "Chilangar / Ishchi", "Ishchilar"
    category, icon = "👥 Kadrlar", "fa-solid fa-user-gear"

class ShiftAdmin(ReadOnlyView, model=Shift):
    column_list = [Shift.id, Shift.shift_date, Shift.shift_type, Shift.brigade, Shift.status, Shift.opened_at, Shift.closed_at]
    column_filters = flt(Shift.shift_date, Shift.shift_type, Shift.status)
    name, name_plural = "Smena", "Smenalar"
    category, icon = "👥 Kadrlar", "fa-solid fa-clock"

class ShiftRosterAdmin(ReadOnlyView, model=ShiftRoster):
    column_list = [ShiftRoster.id, ShiftRoster.shift, ShiftRoster.worker, ShiftRoster.tabel_number, ShiftRoster.is_present, ShiftRoster.absence_reason]
    column_filters = flt(ShiftRoster.is_present)
    name, name_plural = "Smena tarkibi", "Smena tarkiblari"
    category, icon = "👥 Kadrlar", "fa-solid fa-clipboard-user"

# 4. REGLAMENTLAR
class ReglamentAdmin(RoleModelView, model=Reglament):
    edit_roles = {"admin"}
    edit_flag = "can_edit_norms"
    column_list = [Reglament.id, Reglament.title, Reglament.manufacturer, Reglament.model, Reglament.version, Reglament.is_active]
    column_searchable_list = [Reglament.title, Reglament.model, Reglament.manufacturer]
    column_filters = flt(Reglament.is_active)
    can_delete = False
    name, name_plural = "Reglament", "Reglamentlar"
    category, icon = "📘 Reglamentlar", "fa-solid fa-book"

class ReglamentSectionAdmin(RoleModelView, model=ReglamentSection):
    edit_roles = {"admin"}
    edit_flag = "can_edit_norms"
    column_list = [ReglamentSection.id, ReglamentSection.reglament, ReglamentSection.txk_type, ReglamentSection.title, ReglamentSection.hour]
    column_filters = flt(ReglamentSection.txk_type, ReglamentSection.hour)
    can_delete = False
    name, name_plural = "Reglament bo'limi", "Reglament bo'limlari"
    category, icon = "📘 Reglamentlar", "fa-solid fa-folder-tree"

class ReglamentWorkAdmin(RoleModelView, model=ReglamentWork):
    edit_roles = {"admin"}
    edit_flag = "can_edit_norms"
    column_list = [ReglamentWork.item_number, ReglamentWork.name, ReglamentWork.work_type, ReglamentWork.norm_hours, ReglamentWork.unit, ReglamentWork.is_active]
    column_searchable_list = [ReglamentWork.item_number, ReglamentWork.name]
    column_filters = flt(ReglamentWork.work_type, ReglamentWork.is_active)
    can_delete = False
    name, name_plural = "Reglament ishi (Punkt)", "Reglament ishlari"
    category, icon = "📘 Reglamentlar", "fa-solid fa-list-check"
    TRACKED = ("item_number", "name", "unit", "norm_hours", "work_type", "is_active")

    @staticmethod
    def _norm(value) -> str | None:
        if value is None: return None
        if isinstance(value, enum.Enum): return value.name
        return str(value)

    async def on_model_change(self, data: dict, model: ReglamentWork, is_created: bool, request: Request) -> None:
        self._require_write(request)
        changes = []
        if not is_created:
            for field in self.TRACKED:
                if field not in data: continue
                old, new = self._norm(getattr(model, field)), self._norm(data[field])
                if old != new:
                    action = "restored" if data[field] else "deactivated" if field == "is_active" else "updated"
                    changes.append((action, field, old, new))
        request.state.reglament_changes = changes

    async def after_model_change(self, data: dict, model: ReglamentWork, is_created: bool, request: Request) -> None:
        username = request.session.get("admin_username", "unknown")
        user_id = _session_user_id(request)
        now = now_tashkent()
        rows = []
        if is_created:
            rows.append(ReglamentWorkHistory(work_id=model.id, action="created", field_name="norm_hours", old_value=None, new_value=self._norm(model.norm_hours), changed_by_id=user_id, changed_by_name=username, changed_at=now))
        else:
            for action, field, old, new in getattr(request.state, "reglament_changes", []):
                rows.append(ReglamentWorkHistory(work_id=model.id, action=action, field_name=field, old_value=old, new_value=new, changed_by_id=user_id, changed_by_name=username, changed_at=now))
        if rows:
            db = SessionLocal()
            try:
                db.add_all(rows)
                db.commit()
            finally:
                db.close()

class PartItemAdmin(RoleModelView, model=PartItem):
    edit_roles = {"admin"}
    edit_flag = "can_edit_norms"
    column_list = [PartItem.id, PartItem.work, PartItem.name, PartItem.part_number, PartItem.quantity, PartItem.unit]
    column_searchable_list = [PartItem.name, PartItem.part_number]
    name, name_plural = "Ehtiyot qism / Material", "Ehtiyot qismlar"
    category, icon = "📘 Reglamentlar", "fa-solid fa-gear"

# 5. ELEKTRON JURNAL VA DALOLATNOMALAR (Faqat ko'rish)
class WorkOrderAdmin(ReadOnlyView, model=WorkOrder):
    column_list = [WorkOrder.order_number, WorkOrder.work_date, WorkOrder.shift_type, WorkOrder.garage_number, WorkOrder.txk_type, WorkOrder.item_number, WorkOrder.work_name, WorkOrder.worker, WorkOrder.norm_hours, WorkOrder.status]
    column_filters = flt(WorkOrder.status, WorkOrder.work_date, WorkOrder.shift_type)
    column_searchable_list = [WorkOrder.order_number, WorkOrder.work_name, WorkOrder.garage_number]
    name, name_plural = "Topshiriq (Naryad)", "Topshiriqlar jurnali"
    category, icon = "📋 Jurnal", "fa-solid fa-clipboard-list"

class WorkOrderHistoryAdmin(ReadOnlyView, model=WorkOrderHistory):
    column_list = [WorkOrderHistory.order, WorkOrderHistory.action, WorkOrderHistory.user_name, WorkOrderHistory.old_status, WorkOrderHistory.new_status, WorkOrderHistory.reason, WorkOrderHistory.timestamp]
    column_filters = flt(WorkOrderHistory.action)
    name, name_plural = "Topshiriq tarixi", "Topshiriq tarixi"
    category, icon = "📋 Jurnal", "fa-solid fa-clock-rotate-left"

class ActOfAcceptanceAdmin(ReadOnlyView, model=ActOfAcceptance):
    column_list = [ActOfAcceptance.act_number, ActOfAcceptance.act_date, ActOfAcceptance.shift_type, ActOfAcceptance.garage_number, ActOfAcceptance.txk_type, ActOfAcceptance.total_norm_hours, ActOfAcceptance.status, ActOfAcceptance.revision_no]
    column_filters = flt(ActOfAcceptance.status, ActOfAcceptance.act_date, ActOfAcceptance.shift_type)
    column_searchable_list = [ActOfAcceptance.act_number, ActOfAcceptance.garage_number]
    name, name_plural = "Smena Dalolatnomasi", "Dalolatnomalar"
    category, icon = "📄 Hujjatlar", "fa-solid fa-file-signature"

class ActItemAdmin(ReadOnlyView, model=ActItem):
    column_list = [ActItem.act, ActItem.item_number, ActItem.work_name, ActItem.norm_hours, ActItem.result, ActItem.worker_name]
    column_filters = flt(ActItem.result)
    name, name_plural = "Dalolatnoma punkti", "Dalolatnoma punktlari"
    category, icon = "📄 Hujjatlar", "fa-solid fa-list-ol"

class ActHistoryAdmin(ReadOnlyView, model=ActHistory):
    column_list = [ActHistory.act, ActHistory.action, ActHistory.user_name, ActHistory.revision_no, ActHistory.old_status, ActHistory.new_status, ActHistory.reason, ActHistory.timestamp]
    column_filters = flt(ActHistory.action)
    name, name_plural = "Dalolatnoma tarixi", "Dalolatnoma tarixi"
    category, icon = "📄 Hujjatlar", "fa-solid fa-timeline"

# 6. OYLIK HISOB-KITOB VA MUKOFOT
def _report_locked(report_id: int | None) -> bool:
    if report_id is None: return False
    db = SessionLocal()
    try:
        report = db.get(MonthlyBrigadeReport, report_id)
        return bool(report and report.status == MonthlyReportStatus.APPROVED)
    finally:
        db.close()

class MonthlyBrigadeReportAdmin(RoleModelView, model=MonthlyBrigadeReport):
    view_roles = {"admin", "manager", "chief", "accountant"}
    edit_roles = {"admin", "accountant"}
    column_list = [MonthlyBrigadeReport.year, MonthlyBrigadeReport.month, MonthlyBrigadeReport.brigade, MonthlyBrigadeReport.total_norm_hours, MonthlyBrigadeReport.coefficient, MonthlyBrigadeReport.bonus_percentage, MonthlyBrigadeReport.total_bonus_amount, MonthlyBrigadeReport.status]
    column_filters = flt(MonthlyBrigadeReport.year, MonthlyBrigadeReport.month, MonthlyBrigadeReport.status)
    form_excluded_columns = ["created_at", "updated_at", "approved_at", "calculated_at"]
    can_delete = False
    name, name_plural = "Oylik brigada hisoboti", "Oylik brigada hisobotlari"
    category, icon = "📊 Hisobot va Mukofot", "fa-solid fa-chart-line"

    async def on_model_change(self, data: dict, model: MonthlyBrigadeReport, is_created: bool, request: Request) -> None:
        self._require_write(request)
        if is_created: return
        if model.status == MonthlyReportStatus.APPROVED and self._role(request) != "admin":
            raise ValueError("Tasdiqlangan hisobotni faqat admin o'zgartira oladi.")
        new_status = data.get("status")
        new_status = getattr(new_status, "name", new_status)
        if str(new_status).lower() == "approved" and model.status != MonthlyReportStatus.APPROVED:
            data["approved_at"] = now_tashkent()
            data["approved_by_id"] = _session_user_id(request)

class MonthlyReportShiftRowAdmin(RoleModelView, model=MonthlyReportShiftRow):
    view_roles = {"admin", "manager", "chief", "accountant"}
    edit_roles = {"admin", "accountant"}
    column_list = [MonthlyReportShiftRow.report, MonthlyReportShiftRow.shift_date, MonthlyReportShiftRow.shift_type, MonthlyReportShiftRow.workers_count, MonthlyReportShiftRow.norm_hours, MonthlyReportShiftRow.bonus_amount, MonthlyReportShiftRow.is_manual_override]
    column_filters = flt(MonthlyReportShiftRow.shift_date, MonthlyReportShiftRow.shift_type)
    can_delete = False
    name, name_plural = "Hisobot: smena qatori", "Hisobot: smena qatorlari"
    category, icon = "📊 Hisobot va Mukofot", "fa-solid fa-table-list"

    async def on_model_change(self, data: dict, model: MonthlyReportShiftRow, is_created: bool, request: Request) -> None:
        self._require_write(request)
        if not is_created and _report_locked(model.report_id) and self._role(request) != "admin":
            raise ValueError("Hisobot tasdiqlangan — o'zgartirib bo'lmaydi.")
        data["is_manual_override"] = True

class MonthlyWorkerSummaryAdmin(RoleModelView, model=MonthlyWorkerSummary):
    view_roles = {"admin", "manager", "chief", "accountant"}
    edit_roles = {"admin", "accountant"}
    column_list = [MonthlyWorkerSummary.report, MonthlyWorkerSummary.tabel_number, MonthlyWorkerSummary.full_name, MonthlyWorkerSummary.shifts_count, MonthlyWorkerSummary.items_count, MonthlyWorkerSummary.norm_hours, MonthlyWorkerSummary.bonus_amount]
    column_searchable_list = [MonthlyWorkerSummary.tabel_number, MonthlyWorkerSummary.full_name]
    can_delete = False
    name, name_plural = "Ishchi oylik yakuni", "Ishchilar oylik yakunlari"
    category, icon = "📊 Hisobot va Mukofot", "fa-solid fa-user-clock"

    async def on_model_change(self, data: dict, model: MonthlyWorkerSummary, is_created: bool, request: Request) -> None:
        self._require_write(request)
        if not is_created and _report_locked(model.report_id) and self._role(request) != "admin":
            raise ValueError("Hisobot tasdiqlangan — o'zgartirib bo'lmaydi.")

class BonusSchemeAdmin(RoleModelView, model=BonusScheme):
    view_roles = {"admin", "manager", "accountant"}
    edit_roles = {"admin", "accountant"}
    column_list = [BonusScheme.id, BonusScheme.name, BonusScheme.source, BonusScheme.valid_from, BonusScheme.valid_to, BonusScheme.is_active]
    can_delete = False
    name, name_plural = "Mukofot qoidasi", "Mukofot qoidalari"
    category, icon = "📊 Hisobot va Mukofot", "fa-solid fa-coins"

# 7. TEXNIKA XAVFSIZLIGI VA AUDIT
class SafetyMeasureAdmin(RoleModelView, model=SafetyMeasure):
    name = "Xavfsizlik qoidasi"
    name_plural = "Mehnat muhofazasi qoidalari"
    icon = "fa-solid fa-shield-halved"

    column_list = [
        SafetyMeasure.id,
        SafetyMeasure.code,
        SafetyMeasure.title,
        SafetyMeasure.is_active,
        SafetyMeasure.created_at,
    ]
    column_searchable_list = [SafetyMeasure.title, SafetyMeasure.code]
    column_sortable_list = [SafetyMeasure.id, SafetyMeasure.code, SafetyMeasure.title, SafetyMeasure.created_at]
    form_columns = [
        SafetyMeasure.code,
        SafetyMeasure.title,
        SafetyMeasure.description,
        SafetyMeasure.content,
        SafetyMeasure.is_active,
    ]

class ProfessionAdmin(RoleModelView, model=Profession):
    edit_roles = {"admin"}
    column_list = [Profession.id, Profession.name, Profession.is_active]
    column_searchable_list = [Profession.name]
    name, name_plural = "Kasb", "Kasblar ro'yxati"
    category, icon = "👥 Kadrlar", "fa-solid fa-id-badge"

class WorkReasonAdmin(RoleModelView, model=WorkReason):
    edit_roles = {"admin"}
    column_list = [WorkReason.id, WorkReason.category, WorkReason.kind, WorkReason.name, WorkReason.is_active]
    column_filters = flt(WorkReason.category, WorkReason.kind, WorkReason.is_active)
    name, name_plural = "Sabab", "Sabablar ma'lumotnomasi"
    category, icon = "📋 Jurnal", "fa-solid fa-triangle-exclamation"

class MachineCarryoverWorkAdmin(RoleModelView, model=MachineCarryoverWork):
    edit_roles = {"admin", "engineer"}
    column_list = [MachineCarryoverWork.id, MachineCarryoverWork.machine, MachineCarryoverWork.work_name, MachineCarryoverWork.norm_hours, MachineCarryoverWork.status]
    column_filters = flt(MachineCarryoverWork.status)
    can_delete = False
    name, name_plural = "Qarz topshiriq", "Qarz topshiriqlar"
    category, icon = "🚛 Transport", "fa-solid fa-arrows-split-up-and-left"

class AppSettingsAdmin(RoleModelView, model=AppSettings):
    edit_roles = {"admin"}
    column_list = [AppSettings.id, AppSettings.near_limit, AppSettings.to_interval, AppSettings.updated_at]
    can_create = False
    can_delete = False
    name, name_plural = "Tizim sozlamalari", "Tizim sozlamalari"
    category, icon = "⚙️ Sozlamalar", "fa-solid fa-sliders"

class ReglamentWorkHistoryAdmin(ReadOnlyView, model=ReglamentWorkHistory):
    column_list = [ReglamentWorkHistory.work, ReglamentWorkHistory.action, ReglamentWorkHistory.field_name, ReglamentWorkHistory.old_value, ReglamentWorkHistory.new_value, ReglamentWorkHistory.changed_by_name, ReglamentWorkHistory.changed_at]
    column_filters = flt(ReglamentWorkHistory.action, ReglamentWorkHistory.field_name)
    name, name_plural = "Reglament o'zgarishlari", "Reglament o'zgarishlari tarixi"
    category, icon = "📜 Audit Tarixi", "fa-solid fa-clock-rotate-left"


# ═══════════════════════════════════════════════════════════
# ADMIN PANELNI YIG'ISH
# ═══════════════════════════════════════════════════════════
admin = Admin(
    app,
    engine,
    title="TXK Monitoring",
    authentication_backend=admin_auth,
)

for view in (
    UserAdmin,
    MachineAdmin, MaintenancePlanAdmin, MotoHoursReadingAdmin, ConsumableAdmin, ConsumableModelAdmin, MachineConsumableAdmin, RepairRecordAdmin, MachineCarryoverWorkAdmin,
    BrigadeAdmin, WorkerAdmin, ProfessionAdmin, ShiftAdmin, ShiftRosterAdmin,
    ReglamentAdmin, ReglamentSectionAdmin, ReglamentWorkAdmin, PartItemAdmin,
    WorkOrderAdmin, WorkOrderHistoryAdmin, WorkReasonAdmin, ActOfAcceptanceAdmin, ActItemAdmin, ActHistoryAdmin,
    MonthlyBrigadeReportAdmin, MonthlyReportShiftRowAdmin, MonthlyWorkerSummaryAdmin, BonusSchemeAdmin,
    SafetyMeasureAdmin, AppSettingsAdmin, ReglamentWorkHistoryAdmin,
):
    admin.add_view(view)


# ═══════════════════════════════════════════════════════════
# API ROUTERLAR (Barcha 14 ta router bir xil /api bilan ulandi)
# ═══════════════════════════════════════════════════════════
app.include_router(auth.router)
app.include_router(machines.router)
app.include_router(maintenance_plans.router)
app.include_router(reglaments.router)
app.include_router(workers.router)
app.include_router(work_orders.router)
app.include_router(shifts.router)          
app.include_router(shift_rosters.router)
app.include_router(acts.router)
app.include_router(reports.router)
app.include_router(brigades.router)
app.include_router(consumables.router)
app.include_router(safety_measures.router)
app.include_router(professions.router)
app.include_router(settings_router.router)
app.include_router(reasons.router)
app.include_router(carryovers.router)
app.include_router(roles.router)
app.include_router(ai_import.router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Kutilmagan xato: to'liq tafsilot logga yoziladi, foydalanuvchiga esa tushunarli JSON."""
    logger.exception("Kutilmagan xato: %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Serverda kutilmagan xatolik yuz berdi. Administrator logni tekshirsin."},
    )


@app.get("/api/health")
def health():
    """Monitoring uchun: baza ulanishi ham tekshiriladi (ishlamasa 503)."""
    db_ok = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health: bazaga ulanib bo'lmadi")
        db_ok = False

    body = {
        "status": "ok" if db_ok else "degraded",
        "database": "ok" if db_ok else "error",
        "scheduler": "running" if scheduler.running else "stopped",
        "system": "TXK UAT Monitoring API",
        "version": app.version,
        "time": now_tashkent().isoformat(timespec="seconds"),
    }
    return JSONResponse(status_code=200 if db_ok else 503, content=body)



