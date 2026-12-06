"""
UAT Monitoring — SQLAlchemy 2.0 modellar (TZ: avtosamosvallar TXK elektron jurnali)

Asosiy qoidalar:
  * Sana/vaqt: DB da UTC (func.now()), Toshkent = UTC+5. Tungi smenada `shift_date` —
    smena BOSHLANGAN sana.
  * Audit talab qilinadigan jadvallar (mashina, ishchi, reglament, topshiriq, dalolatnoma)
    HECH QACHON o'chirilmaydi — `is_active` (soft delete) ishlatiladi. Shuning uchun
    ularga cascade delete qo'yilmagan.
  * Hisobotga ta'sir qiluvchi qiymatlar (norma-soat, punkt nomi, tabel, brigada)
    topshiriq/dalolatnomada SNAPSHOT sifatida saqlanadi: reglament yoki ishchi keyin
    o'zgarsa ham eski hisoblar buzilmaydi.
  * Norma-soat hisobga FAQAT: WorkOrder.status == ACCEPTED va unga tegishli
    ActOfAcceptance.status == APPROVED bo'lganda kiradi (TZ 3.12, 3.14).
  * Mukofot formulasi hozircha qo'lda kiritiladi (BonusSource.MANUAL); keyinchalik
    formula (BonusSource.FORMULA) qo'shiladi — maydonlar shunga tayyor.
"""

from __future__ import annotations
import datetime as dt
import enum
from sqlalchemy import SmallInteger  
from sqlalchemy import (
    JSON, Boolean, CheckConstraint, Date, DateTime, Enum, Float, ForeignKey,
    Integer, MetaData, String, Text, UniqueConstraint, func,
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, validates
from sqlalchemy import event, inspect as sa_inspect

from app.core.utils import now_tashkent

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=convention)


class CreatedMixin:
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=now_tashkent, server_default=func.now())


class TimestampMixin(CreatedMixin):
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime, default=now_tashkent, server_default=func.now(), onupdate=now_tashkent
    )


# ═══════════════════════════════════════════════════════════
# ENUM'LAR
# ═══════════════════════════════════════════════════════════

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    ENGINEER = "engineer"        # Texnik bo'lim muhandisi (3.1)
    MASTER = "master"            # TXK uchastkasi smena ustasi (3.2, 3.4, 3.6)
    INSPECTOR = "inspector"      # Texnik holat nazoratchisi (3.7)
    CHIEF = "chief"              # Smena boshlig'i (3.10)
    MANAGER = "manager"          # Mas'ul rahbar (3.10, 3.18)
    WORKER = "worker"            # Ta'mirlovchi chilangar (3.5)
    ACCOUNTANT = "accountant"    # MT3VaIXB — me'yor-soat va mukofot hisobi (3.14)
    KIOSK = "kiosk"    


class MachineStatus(str, enum.Enum):
    OPERATION = "operation"
    WAITING_TXK = "waiting_txk"
    IN_TXK = "in_txk"
    REPAIR = "repair"
    INACTIVE = "inactive"


class PlanStatus(str, enum.Enum):
    PLANNED = "planned"          # Muhandis rejalashtirdi
    CONFIRMED = "confirmed"      # Muhandis tasdiqladi (2.1)
    ACCEPTED = "accepted"        # Usta qabul qildi (3.2)
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class SectionType(str, enum.Enum):
    INITIAL = "initial"
    RECURRING = "recurring"


class WorkType(str, enum.Enum):
    CHECK = "check"
    LUBRICATE = "lubricate"
    REPLACE = "replace"
    CLEAN = "clean"
    ADJUST = "adjust"


class ShiftType(str, enum.Enum):
    DAY = "day"
    NIGHT = "night"


class ShiftPattern(str, enum.Enum):
    FIVE_DAY = "five_day"
    ROTATING = "rotating"
    CUSTOM = "custom"


class ShiftStatus(str, enum.Enum):
    OPEN = "open"                # Usta smenani ochdi (3.2-1)
    CLOSED = "closed"            # Smena yopildi — dalolatnoma shakllanadi (3.8)


class WorkStatus(str, enum.Enum):
    """
    Ish (punkt) darajasidagi bosqichlar. Tasdiqlash (approve) ish darajasida EMAS —
    u dalolatnoma darajasida (ActStatus.APPROVED).
    """
    PENDING = "pending"                  # Reglamentdan shakllandi, ishchiga biriktirilmagan (2.2)
    ASSIGNED = "assigned"                # Ishchiga biriktirildi (3.4)
    IN_PROGRESS = "in_progress"          # "Ishni boshlash" (3.5)
    DONE_BY_WORKER = "done_by_worker"    # "Ishni yakunlash" (3.5)
    CHECKED_BY_MASTER = "checked_by_master"  # Usta qabul qildi (3.6)
    ACCEPTED = "accepted"                # Texnik nazorat qabul qildi (3.7) — hisobga kiradi
    REJECTED = "rejected"                # Usta yoki TN qaytardi (sabab majburiy)
    SKIPPED = "skipped"                  # Bajarilmadi (3.9)


class ActStatus(str, enum.Enum):
    DRAFT = "draft"                      # 1. Shakllantirildi
    PENDING_MASTER = "pending_master"    # 2. Usta tekshiruvida
    PENDING_CHIEF = "pending_chief"      # 3. Smena boshlig'i tekshiruvida
    PENDING_TN = "pending_tn"            # 4. Texnik nazorat tekshiruvida
    PENDING_MANAGER = "pending_manager"  # 5. Mas'ul rahbar tasdig'ida
    APPROVED = "approved"                # 6. Tasdiqlandi
    REJECTED = "rejected"                # Qayta ishlashga qaytarildi (3.11)


class ActItemResult(str, enum.Enum):
    PERFORMED = "performed"
    NOT_PERFORMED = "not_performed"      # "53, 54-punktlar bajarilmadi" (3.9)
    CARRIED_OVER = "carried_over"        # Keyingi smenada davom etadi (TXK bir necha smenaga cho'zilsa)

class CarryoverStatus(str, enum.Enum):
    OPEN = "open"            # qarz ochiq: keyingi TXK ga qo'shilishi kutilmoqda
    ASSIGNED = "assigned"    # keyingi rejaga topshiriq sifatida qo'shildi
    CLOSED = "closed"        # bajarildi
    CANCELLED = "cancelled"  # kerak emas (reglamentdan o'chirilgan yoki muhandis bekor qilgan)

class BonusSource(str, enum.Enum):
    MANUAL = "manual"                    # Qo'lda kiritilgan
    FORMULA = "formula"                  # Keyinchalik: avtomatik formula

class ReasonCategory(str, enum.Enum):
    WORKER = "worker"    # ishchi
    MASTER = "master"    # usta
    TN = "tn"            # texnik nazorat


class ReasonKind(str, enum.Enum):
    NOT_DONE = "not_done"    # ish bajarilmadi
    REJECTED = "rejected"    # noto'g'ri bajarilgan, qaytarildi

class MonthlyReportStatus(str, enum.Enum):
    DRAFT = "draft"
    CALCULATED = "calculated"
    APPROVED = "approved"


# ═══════════════════════════════════════════════════════════
# 1. FOYDALANUVCHILAR
# ═══════════════════════════════════════════════════════════

class User(CreatedMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.ENGINEER, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Cheklangan huquqlar (3.3, 3.11)
    can_edit_norms: Mapped[bool] = mapped_column(Boolean, default=False)           # me'yoriy vaqtni o'zgartirish
    can_revise_approved_acts: Mapped[bool] = mapped_column(Boolean, default=False)  # tasdiqlangan aktni qaytarish

    # JWT tokenlar versiyasi: parol / rol / faollik o'zgarsa yoki foydalanuvchi chiqsa oshiriladi —
    # shu paytgacha berilgan BARCHA tokenlar darhol yaroqsiz bo'ladi.
    token_version: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)

    worker: Mapped["Worker | None"] = relationship(
        "Worker",
        back_populates="user",
        uselist=False,
        foreign_keys="[Worker.user_id]"
    )



class RoleMetadata(CreatedMixin, Base):
    """Tizim rollarining interfeysda ko'rinadigan nomi va tavsifi."""

    __tablename__ = "role_metadata"

    id: Mapped[int] = mapped_column(primary_key=True)

    # UserRole enumidagi o'zgarmas qiymat:
    # admin, engineer, master va hokazo.
    code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        index=True,
        nullable=False,
    )

    # Interfeysda ko'rinadigan nom
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Rol vazifasining tavsifi
    description: Mapped[str] = mapped_column(
        String(500),
        default="",
        nullable=False,
    )


# ═══════════════════════════════════════════════════════════
# 2. BRIGADA VA ISHCHILAR
# ═══════════════════════════════════════════════════════════

class Brigade(CreatedMixin, Base):
    __tablename__ = "brigades"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    leader_id: Mapped[int | None] = mapped_column(
        ForeignKey("workers.id", use_alter=True, name="fk_brigade_leader_id")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    leader: Mapped["Worker | None"] = relationship(foreign_keys="[Brigade.leader_id]")
    workers: Mapped[list["Worker"]] = relationship(
        back_populates="brigade", foreign_keys="[Worker.brigade_id]"
    )
    shifts: Mapped[list["Shift"]] = relationship(back_populates="brigade")
    monthly_reports: Mapped[list["MonthlyBrigadeReport"]] = relationship(back_populates="brigade")


class Worker(CreatedMixin, Base):
    __tablename__ = "workers"

    id: Mapped[int] = mapped_column(primary_key=True)
    tabel_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    profession: Mapped[str] = mapped_column(String(120))

    #✅ YANGI QO'SHILDI
    rfid_card: Mapped[str | None] = mapped_column(String(64), unique=True, index=True, nullable=True)
    position: Mapped[str | None] = mapped_column(String(120))

    department: Mapped[str | None] = mapped_column(String(120))
    rank: Mapped[int] = mapped_column(Integer, default=3)

    shift_pattern: Mapped[ShiftPattern] = mapped_column(Enum(ShiftPattern), default=ShiftPattern.FIVE_DAY)
    shift_start_date: Mapped[dt.date | None] = mapped_column(Date)

    brigade_id: Mapped[int | None] = mapped_column(ForeignKey("brigades.id"), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_field_worker: Mapped[bool] = mapped_column(Boolean, default=True)  # True = topshiriq oladi

    brigade: Mapped["Brigade | None"] = relationship(
        back_populates="workers", foreign_keys="[Worker.brigade_id]"
    )
    work_orders: Mapped[list["WorkOrder"]] = relationship(
        back_populates="worker", foreign_keys="[WorkOrder.worker_id]"
    )
    rosters: Mapped[list["ShiftRoster"]] = relationship(
        back_populates="worker", foreign_keys="[ShiftRoster.worker_id]"
    )
    user: Mapped["User | None"] = relationship(
        "User",
        back_populates="worker",
        foreign_keys="[Worker.user_id]"
    )

    @validates("rfid_card")
    def validate_rfid(self, key, value):
        """Bo'sh satr yuborilsa, bazaga NULL (None) qilib yozadi, UNIQUE buzilmaydi"""
        if value is not None and isinstance(value, str):
            val = value.strip()
            return val if val else None
        return None

class Profession(CreatedMixin, Base):
    __tablename__ = "professions"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        index=True,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

# ═══════════════════════════════════════════════════════════
# 3. SMENA VA SMENA TARKIBI (TZ 3.2)
# ═══════════════════════════════════════════════════════════

class Shift(CreatedMixin, Base):
    """Usta "smenani ochadi" (3.2-1) va smena yakunida yopadi (3.8)."""
    __tablename__ = "shifts"
    __table_args__ = (UniqueConstraint("shift_date", "shift_type", "brigade_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    shift_date: Mapped[dt.date] = mapped_column(Date, index=True)   # smena boshlangan sana
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))
    brigade_id: Mapped[int] = mapped_column(ForeignKey("brigades.id"), index=True)
    master_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    status: Mapped[ShiftStatus] = mapped_column(Enum(ShiftStatus), default=ShiftStatus.OPEN, index=True)

    opened_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    closed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    planned_end_at: Mapped[dt.datetime | None] = mapped_column(DateTime)  # "kechikayotgan" topshiriqlar uchun (3.18)
    notes: Mapped[str | None] = mapped_column(Text)

    brigade: Mapped["Brigade"] = relationship(back_populates="shifts")
    roster: Mapped[list["ShiftRoster"]] = relationship(back_populates="shift", cascade="all, delete-orphan")
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="shift")
    acts: Mapped[list["ActOfAcceptance"]] = relationship(back_populates="shift")
    master: Mapped["User | None"] = relationship("User", foreign_keys="[Shift.master_id]")

    @property
    def present_workers_count(self) -> int:
        return sum(1 for r in self.roster if r.is_present)


class ShiftRoster(CreatedMixin, Base):
    """Smena tarkibi. brigade_id — hisobga olinadigan brigada (snapshot)."""
    __tablename__ = "shift_rosters"
    __table_args__ = (UniqueConstraint("shift_id", "worker_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id"), index=True)
    worker_id: Mapped[int] = mapped_column(ForeignKey("workers.id"), index=True)
    brigade_id: Mapped[int | None] = mapped_column(ForeignKey("brigades.id"), index=True)
    tabel_number: Mapped[str] = mapped_column(String(50))   # snapshot

    is_present: Mapped[bool] = mapped_column(Boolean, default=True)
    absence_reason: Mapped[str | None] = mapped_column(String(255))
    replacement_worker_id: Mapped[int | None] = mapped_column(ForeignKey("workers.id"))

    shift: Mapped["Shift"] = relationship(back_populates="roster")
    worker: Mapped["Worker"] = relationship(foreign_keys="[ShiftRoster.worker_id]", back_populates="rosters")
    replacement_worker: Mapped["Worker | None"] = relationship(foreign_keys="[ShiftRoster.replacement_worker_id]")


# ═══════════════════════════════════════════════════════════
# 4. TEXNIKA VA MOTO-SOATLAR (TZ 3.1, 3.16)
# ═══════════════════════════════════════════════════════════

class Machine(TimestampMixin, Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(primary_key=True)
    garage_number: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    manufacturer: Mapped[str] = mapped_column(String(80))
    model: Mapped[str] = mapped_column(String(80), index=True)
    location: Mapped[str] = mapped_column(String(80), default="Markaziy kon")

    # Joriy umumiy moto-soat; tarix — MotoHoursReading jadvalida
    moto_hours: Mapped[float] = mapped_column(Float, default=0.0)
    moto_hours_updated_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    # Mashinaning joriy katta sikli boshlangan mutlaq moto-soat nuqtasi
    # Masalan, 4000-lik TXK tasdiqlanganda bu qiymat 4000 (yoki o'sha paytdagi 4015) ga tenglashadi
    cycle_start_hours: Mapped[float | None] = mapped_column(Float, default=0.0)

    # Oxirgi va keyingi TXK ko'rsatkichlari
    last_txk_hours: Mapped[float | None] = mapped_column(Float)
    last_txk_date: Mapped[dt.date | None] = mapped_column(Date)
    last_txk_type: Mapped[str | None] = mapped_column(String(50))
    next_txk_hours: Mapped[float | None] = mapped_column(Float)
    next_txk_type: Mapped[str | None] = mapped_column(String(50))

    status: Mapped[MachineStatus] = mapped_column(Enum(MachineStatus), default=MachineStatus.OPERATION, index=True)
    reglament_id: Mapped[int | None] = mapped_column(ForeignKey("reglaments.id"))
    group: Mapped[str | None] = mapped_column(String(50))
    machine_type: Mapped[str | None] = mapped_column(String(50))
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Bog'lanishlar (Relationships)
    reglament: Mapped["Reglament | None"] = relationship(back_populates="machines")
    readings: Mapped[list["MotoHoursReading"]] = relationship(back_populates="machine", cascade="all, delete-orphan")
    consumables: Mapped[list["MachineConsumable"]] = relationship(back_populates="machine", cascade="all, delete-orphan")
    maintenance_plans: Mapped[list["MaintenancePlan"]] = relationship(back_populates="machine")
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="machine")
    acts: Mapped[list["ActOfAcceptance"]] = relationship(back_populates="machine")
    repair_records: Mapped[list["RepairRecord"]] = relationship(back_populates="machine")
    carryovers: Mapped[list["MachineCarryoverWork"]] = relationship(back_populates="machine")

    # ════════════════ PROPERTILAR (HISOBLANUVCHI QIYMATLAR) ════════════════

    @property
    def display_name(self) -> str:
        return f"{self.manufacturer} {self.model} #{self.garage_number}"

    @property
    def is_txk_overdue(self) -> bool:
        """Navbatdagi TXK vaqti o'tib ketganmi?"""
        return self.next_txk_hours is not None and self.moto_hours >= self.next_txk_hours

    @property
    def hours_to_next_txk(self) -> float | None:
        """Navbatdagi TXKgacha qolgan soat (manfiy bo'lsa kechikkan)"""
        if self.next_txk_hours is None:
            return None
        return round(self.next_txk_hours - self.moto_hours, 2)

    @property
    def cycle_progress_hours(self) -> float:
        """
        Katta sikldagi qoldiq moto-soat.
        Masalan: moto_hours=2021389, cycle_start_hours=2000000, cycle=1000 bo'lsa:
        elapsed = 21389
        21389 % 1000 = 389.0 m/ch qaytaradi!
        """
        limit = self.reglament_cycle_hours
        base = self.cycle_start_hours or 0.0
        elapsed = max(0.0, self.moto_hours - base)

        if limit and limit > 0:
            # To'g'ridan-to'g'ri qoldiqni olamiz
            rem = elapsed % limit
            # Agar ayni 1000, 2000 kabi sikl marrasiga yetgan bo'lsa limitni o'zini (1000) ko'rsatadi,
            # boshqa barcha holatda qoldiqni (masalan 389) qaytaradi
            return round(limit if rem == 0 and elapsed > 0 else rem, 1)

        return round(elapsed, 1)

    @property
    def reglament_cycle_hours(self) -> int | None:
        """
        Texnikaga biriktirilgan reglamentning ENG KATTA soati (2000, 4000, 5000...).
        Reglament bo'lmasa None qaytaradi.
        """
        if not self.reglament:
            return None
        # Agar reglament modelida cycle_hours ustuni bo'lsa va 0 dan katta bo'lsa:
        if getattr(self.reglament, "cycle_hours", None):
            return self.reglament.cycle_hours
        # Aks holda uning barcha bo'limlari ichidagi eng katta hour:
        if self.reglament.sections:
            valid_hours = [s.hour for s in self.reglament.sections if s.hour and s.hour > 0]
            return max(valid_hours) if valid_hours else None
        return None

        
class MotoHoursReading(CreatedMixin, Base):
    __tablename__ = "moto_hours_readings"
    __table_args__ = (UniqueConstraint("machine_id", "reading_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    reading_date: Mapped[dt.date] = mapped_column(Date, index=True)
    hours: Mapped[float] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(255))
    recorded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))

    machine: Mapped["Machine"] = relationship(back_populates="readings")


class MachineConsumable(CreatedMixin, Base):
    """
    ⚠️ ESKI (arxiv) jadval: bitta qism har bir texnikaga nusxalanib saqlanardi.
    Endi Consumable (katalog) + ConsumableModel (modelga bog'lanish) ishlatiladi.
    Ma'lumotlar scripts/migrate_consumables.py orqali ko'chiriladi; bu jadval faqat o'qish uchun.
    """
    __tablename__ = "machine_consumables"

    id: Mapped[int] = mapped_column(primary_key=True)
    
    # Eski yozuvlar bilan moslik uchun saqlab qolamiz, lekin ixtiyoriy qilamiz
    machine_id: Mapped[int | None] = mapped_column(
        ForeignKey("machines.id"), 
        index=True, 
        nullable=True
    )
    
    # YANGI: Model darajasidagi bog'lanish
    manufacturer: Mapped[str | None] = mapped_column(String(80), index=True)
    model: Mapped[str | None] = mapped_column(String(80), index=True)
    
    name: Mapped[str] = mapped_column(String(200))
    consumable_type: Mapped[str] = mapped_column(String(20))   # filter / oil / grease ...
    brand: Mapped[str | None] = mapped_column(String(100))
    part_number: Mapped[str | None] = mapped_column(String(50))
    unit: Mapped[str] = mapped_column(String(20), default="dona")
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    interval_hours: Mapped[int] = mapped_column(Integer)

    machine: Mapped["Machine | None"] = relationship(back_populates="consumables")


class Consumable(TimestampMixin, Base):
    """
    Ehtiyot qism / moy / filtr KATALOGI — har bir mahsulot faqat BIR MARTA yoziladi.
    Qaysi modellarda ishlatilishi ConsumableModel orqali (bir qism — ko'p model).
    """
    __tablename__ = "consumables"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    consumable_type: Mapped[str] = mapped_column(String(20))      # oil / filter / sapol / other
    brand: Mapped[str | None] = mapped_column(String(100))
    part_number: Mapped[str | None] = mapped_column(String(50))
    unit: Mapped[str] = mapped_column(String(20), default="dona")
    # Takrorlanishga qarshi kalit: nom + tur + brend + katalog raqami (normallashtirilgan)
    dedupe_key: Mapped[str] = mapped_column(String(400), unique=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    model_links: Mapped[list["ConsumableModel"]] = relationship(
        back_populates="consumable", cascade="all, delete-orphan", order_by="ConsumableModel.id"
    )


class ConsumableModel(CreatedMixin, Base):
    """Ehtiyot qismning texnika MODELIga bog'lanishi: shu modelda qancha va qaysi davriylikda."""
    __tablename__ = "consumable_models"
    __table_args__ = (UniqueConstraint("consumable_id", "model_key", "interval_hours"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    consumable_id: Mapped[int] = mapped_column(ForeignKey("consumables.id", ondelete="CASCADE"), index=True)
    manufacturer: Mapped[str] = mapped_column(String(80))
    model: Mapped[str] = mapped_column(String(80))
    model_key: Mapped[str] = mapped_column(String(200), index=True)   # app/core/model_key.py
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    interval_hours: Mapped[int] = mapped_column(Integer)

    consumable: Mapped["Consumable"] = relationship(back_populates="model_links")


# ═══════════════════════════════════════════════════════════
# 5. REGLAMENT (TZ 3.3)
#    Reglament = marka/model; uning bo'limlari = TXK turi; punktlar = ishlar.
#    Bitta mashinada bir nechta TXK turi shu orqali qo'llab-quvvatlanadi.
# ═══════════════════════════════════════════════════════════

class Reglament(TimestampMixin, Base):
    __tablename__ = "reglaments"
    
    # DIQQAT: UniqueConstraint olib tashlandi yoki izohga olindi!
    # __table_args__ = (UniqueConstraint("manufacturer", "model", "version"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    manufacturer: Mapped[str] = mapped_column(String(80))
    model: Mapped[str] = mapped_column(String(80), index=True)
    version: Mapped[str] = mapped_column(String(20), default="1")
    cycle_hours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    sections: Mapped[list["ReglamentSection"]] = relationship(back_populates="reglament", cascade="all, delete-orphan")
    machines: Mapped[list["Machine"]] = relationship(back_populates="reglament")
    

class ReglamentSection(Base):
    __tablename__ = "reglament_sections"

    id: Mapped[int] = mapped_column(primary_key=True)
    reglament_id: Mapped[int] = mapped_column(ForeignKey("reglaments.id"), index=True)
    txk_type: Mapped[str] = mapped_column(String(50), index=True)   # "TXK-1", "TXK-2" ...
    hour: Mapped[int] = mapped_column(Integer)                      # 250, 500, 1000
    title: Mapped[str] = mapped_column(String(200))
    section_type: Mapped[SectionType] = mapped_column(Enum(SectionType))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    reglament: Mapped["Reglament"] = relationship(back_populates="sections")
    works: Mapped[list["ReglamentWork"]] = relationship(back_populates="section", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('reglament_id', 'section_type', 'hour', name='uq_reglament_section'),
    )


class ReglamentWork(Base):
    __tablename__ = "reglament_works"
    __table_args__ = (UniqueConstraint("section_id", "item_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    section_id: Mapped[int] = mapped_column(ForeignKey("reglament_sections.id"), index=True)
    item_number: Mapped[str] = mapped_column(String(30), index=True)   # punkt raqami
    name: Mapped[str] = mapped_column(String(300))
    work_type: Mapped[WorkType] = mapped_column(Enum(WorkType))
    unit: Mapped[str] = mapped_column(String(30), default="soat")
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)
    description: Mapped[str | None] = mapped_column(Text)
    reference_page: Mapped[str | None] = mapped_column(String(30))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)    # soft delete

    safety_measure_id: Mapped[int | None] = mapped_column(ForeignKey("safety_measures.id"), nullable=True, index=True)

    section: Mapped["ReglamentSection"] = relationship(back_populates="works")
    parts: Mapped[list["PartItem"]] = relationship(back_populates="work", cascade="all, delete-orphan")
    history: Mapped[list["ReglamentWorkHistory"]] = relationship(back_populates="work", cascade="all, delete-orphan")
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="reglament_work")

    safety_measure: Mapped["SafetyMeasure | None"] = relationship()

class PartItem(Base):
    __tablename__ = "part_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("reglament_works.id"), index=True)
    # Katalogdagi aniq ehtiyot qism (nom/raqam quyida snapshot sifatida ham saqlanadi)
    consumable_id: Mapped[int | None] = mapped_column(
        ForeignKey("consumables.id", ondelete="SET NULL"), index=True, nullable=True
    )
    name: Mapped[str] = mapped_column(String(200))
    part_number: Mapped[str | None] = mapped_column(String(50))
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    unit: Mapped[str] = mapped_column(String(20), default="dona")

    work: Mapped["ReglamentWork"] = relationship(back_populates="parts")
    consumable: Mapped["Consumable | None"] = relationship()

class ReglamentWorkHistory(Base):
    """Reglament punktidagi BARCHA o'zgarishlar tarixi (3.3): qo'shish, o'zgartirish, o'chirish."""
    __tablename__ = "reglament_work_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("reglament_works.id"), index=True)
    action: Mapped[str] = mapped_column(String(20))              # created / updated / deactivated / restored
    field_name: Mapped[str | None] = mapped_column(String(50))   # norm_hours, name, unit, item_number ...
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    changed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    changed_by_name: Mapped[str] = mapped_column(String(120))
    reason: Mapped[str | None] = mapped_column(String(255))
    changed_at: Mapped[dt.datetime] = mapped_column(DateTime, default=now_tashkent, server_default=func.now())

    work: Mapped["ReglamentWork"] = relationship(back_populates="history")


# ═══════════════════════════════════════════════════════════
# 6. KUNLIK TXK REJASI (TZ 2.1, 3.1, 3.2)
# ═══════════════════════════════════════════════════════════

class MaintenancePlan(CreatedMixin, Base):
    """
    Muhandis tasdiqlaydigan, usta qabul qiladigan TXK ro'yxati qatori.
    TXK bir necha smenaga cho'zilsa, keyingi smenadagi reja `continued_from_id`
    orqali oldingisiga bog'lanadi.
    """
    __tablename__ = "maintenance_plans"
    __table_args__ = (UniqueConstraint("plan_date", "shift_type", "machine_id", "txk_type"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_date: Mapped[dt.date] = mapped_column(Date, index=True)
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    txk_type: Mapped[str] = mapped_column(String(50))
    moto_hours: Mapped[float] = mapped_column(Float)      # reja tuzilgan paytdagi moto-soat (snapshot)
    status: Mapped[PlanStatus] = mapped_column(Enum(PlanStatus), default=PlanStatus.PLANNED, index=True)

    engineer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    confirmed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    master_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    accepted_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    continued_from_id: Mapped[int | None] = mapped_column(ForeignKey("maintenance_plans.id"))
    notes: Mapped[str | None] = mapped_column(Text)

    machine: Mapped["Machine"] = relationship(back_populates="maintenance_plans")
    continued_from: Mapped["MaintenancePlan | None"] = relationship(
        remote_side="[MaintenancePlan.id]", foreign_keys="[MaintenancePlan.continued_from_id]"
    )
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="plan")
    act: Mapped["ActOfAcceptance | None"] = relationship(back_populates="plan", uselist=False)


# ═══════════════════════════════════════════════════════════
# 7. ELEKTRON TOPSHIRIQLAR JURNALI (TZ 3.4, 3.4.1, 3.5, 3.6, 3.7)
# ═══════════════════════════════════════════════════════════

class WorkOrder(CreatedMixin, Base):
    """3.4.1 jurnalining barcha 18 bandi (18-band — WorkOrderHistory)."""
    __tablename__ = "work_orders"
    __table_args__ = (UniqueConstraint("plan_id", "reglament_work_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)   # 1
    work_date: Mapped[dt.date] = mapped_column(Date, index=True)                     # 2 (sana)
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))

    plan_id: Mapped[int | None] = mapped_column(ForeignKey("maintenance_plans.id"), index=True)
    shift_id: Mapped[int | None] = mapped_column(ForeignKey("shifts.id"), index=True)
    brigade_id: Mapped[int | None] = mapped_column(ForeignKey("brigades.id"), index=True)  # hisob uchun snapshot

    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)   # 4
    garage_number: Mapped[str] = mapped_column(String(20))                           # 3 (snapshot)
    txk_type: Mapped[str] = mapped_column(String(50))                                # 5

    reglament_work_id: Mapped[int | None] = mapped_column(
        ForeignKey("reglament_works.id", ondelete="SET NULL"), index=True
    )
    item_number: Mapped[str | None] = mapped_column(String(30))                      # 6 (snapshot)
    work_name: Mapped[str] = mapped_column(String(300))                              # 7 (snapshot)
    work_type: Mapped[WorkType] = mapped_column(Enum(WorkType))
    unit: Mapped[str] = mapped_column(String(30), default="soat")
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)                    # snapshot

    worker_id: Mapped[int | None] = mapped_column(ForeignKey("workers.id"), index=True)  # 8
    worker_tabel_number: Mapped[str | None] = mapped_column(String(50))              # 9 (snapshot)
    assigned_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))       # 10
    assigned_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    due_at: Mapped[dt.datetime | None] = mapped_column(DateTime)                     # kechikish nazorati (3.18)

    started_at: Mapped[dt.datetime | None] = mapped_column(DateTime)                 # 11
    completed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)               # 12
    status: Mapped[WorkStatus] = mapped_column(Enum(WorkStatus), default=WorkStatus.PENDING, index=True)  # 13

    checked_by_master_id: Mapped[int | None] = mapped_column(ForeignKey("users.id")) # 14
    checked_by_master_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    checked_by_tn_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))     # 15
    checked_by_tn_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    tn_inspection_result: Mapped[str | None] = mapped_column(String(100))

    rejection_reason: Mapped[str | None] = mapped_column(Text)                       # 16 (oxirgisi; to'liq — history)
    rejection_count: Mapped[int] = mapped_column(Integer, default=0)
    reason_id: Mapped[int | None] = mapped_column(ForeignKey("work_reasons.id"), index=True)
    approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime)                # 17 (TN qabul qilgan vaqt)
    comment: Mapped[str | None] = mapped_column(Text)

    act_id: Mapped[int | None] = mapped_column(ForeignKey("acts_of_acceptance.id"), index=True)

    # Bu topshiriq qarzdan (oldingi TXK da bajarilmagan ishdan) hosil bo'lgan bo'lsa
    carryover_id: Mapped[int | None] = mapped_column(
        ForeignKey("machine_carryover_works.id", use_alter=True, name="fk_work_orders_carryover_id"),
        index=True,
    )

    plan: Mapped["MaintenancePlan | None"] = relationship(back_populates="work_orders")
    carryover: Mapped["MachineCarryoverWork | None"] = relationship(
        back_populates="work_orders", foreign_keys="[WorkOrder.carryover_id]"
    )
    shift: Mapped["Shift | None"] = relationship(back_populates="work_orders")
    machine: Mapped["Machine"] = relationship(back_populates="work_orders")
    worker: Mapped["Worker | None"] = relationship(back_populates="work_orders", foreign_keys="[WorkOrder.worker_id]")
    reglament_work: Mapped["ReglamentWork | None"] = relationship(back_populates="work_orders")
    act: Mapped["ActOfAcceptance | None"] = relationship(back_populates="work_orders")
    history: Mapped[list["WorkOrderHistory"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", order_by="WorkOrderHistory.id"
    )

    # ⬇️ MANA SHU 3 TA QATORNI QO'SHIB QO'YING:
    assigned_by: Mapped["User | None"] = relationship("User", foreign_keys="[WorkOrder.assigned_by_id]")
    checked_by_master: Mapped["User | None"] = relationship("User", foreign_keys="[WorkOrder.checked_by_master_id]")
    checked_by_tn: Mapped["User | None"] = relationship("User", foreign_keys="[WorkOrder.checked_by_tn_id]")
    reason: Mapped["WorkReason | None"] = relationship("WorkReason")

    @property
    def is_carryover(self) -> bool:
        return self.carryover_id is not None

    @property
    def is_countable(self) -> bool:
        """Norma-soat hisobiga kirish sharti (3.12). Dalolatnoma holati servisda ham tekshiriladi."""
        return (
            self.status == WorkStatus.ACCEPTED
            and self.act is not None
            and self.act.status == ActStatus.APPROVED
        )


class WorkOrderHistory(Base):
    """Topshiriq o'zgarishlari tarixi (3.4.1-18): har bir status o'tishi va tahrir."""
    __tablename__ = "work_order_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("work_orders.id"), index=True)
    action: Mapped[str] = mapped_column(String(30))   # created, assigned, reassigned, started, completed,
                                                      # master_checked, tn_accepted, rejected, skipped, edited
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    user_name: Mapped[str] = mapped_column(String(120))
    old_status: Mapped[str | None] = mapped_column(String(30))
    new_status: Mapped[str | None] = mapped_column(String(30))
    field_changed: Mapped[str | None] = mapped_column(String(100))
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(Text)
    reason_id: Mapped[int | None] = mapped_column(ForeignKey("work_reasons.id"))
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=now_tashkent, server_default=func.now())

    order: Mapped["WorkOrder"] = relationship(back_populates="history")

class MachineCarryoverWork(TimestampMixin, Base):
    """
    Bajarilmay qolgan (ehtiyot qismi bor) ish "qarzi". Mashina keyingi TXK ga
    kirganda shu ish avtomatik topshiriq sifatida qo'shiladi (turidan qat'i nazar).
    Ish bajarilmaguncha bitta yozuv qayta-qayta ishlatiladi (times_carried oshadi).
    """
    __tablename__ = "machine_carryover_works"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    reglament_work_id: Mapped[int | None] = mapped_column(
        ForeignKey("reglament_works.id", ondelete="SET NULL"), index=True
    )

    # Qaysi topshiriq / aktdan kelib chiqqan (audit uchun)
    source_work_order_id: Mapped[int | None] = mapped_column(
        ForeignKey("work_orders.id", ondelete="SET NULL")
    )
    source_act_id: Mapped[int | None] = mapped_column(
        ForeignKey("acts_of_acceptance.id", ondelete="SET NULL")
    )
    origin_txk_type: Mapped[str] = mapped_column(String(50))   # masalan "TXK-500"

    # SNAPSHOT: reglament keyin o'zgarsa ham qarz buzilmaydi
    item_number: Mapped[str | None] = mapped_column(String(30))
    work_name: Mapped[str] = mapped_column(String(300))
    work_type: Mapped[WorkType] = mapped_column(Enum(WorkType))
    unit: Mapped[str] = mapped_column(String(30), default="soat")
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)

    status: Mapped[CarryoverStatus] = mapped_column(
        Enum(CarryoverStatus), default=CarryoverStatus.OPEN, index=True
    )
    times_carried: Mapped[int] = mapped_column(Integer, default=0)  # necha marta ko'chirilgan
    reason: Mapped[str | None] = mapped_column(Text)                # masalan "ehtiyot qism yo'q"
    closed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    machine: Mapped["Machine"] = relationship(back_populates="carryovers")
    reglament_work: Mapped["ReglamentWork | None"] = relationship()
    work_orders: Mapped[list["WorkOrder"]] = relationship(
        back_populates="carryover", foreign_keys="[WorkOrder.carryover_id]"
    )


# ═══════════════════════════════════════════════════════════
# 8. SMENA DALOLATNOMASI (TZ 3.8 – 3.11, 3.16)
# ═══════════════════════════════════════════════════════════

class ActOfAcceptance(TimestampMixin, Base):
    """Bitta reja (mashina + TXK turi + smena) uchun bitta dalolatnoma; qayta ishlansa revision_no oshadi."""
    __tablename__ = "acts_of_acceptance"
    __table_args__ = (UniqueConstraint("plan_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    act_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    act_date: Mapped[dt.date] = mapped_column(Date, index=True)
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))

    plan_id: Mapped[int] = mapped_column(ForeignKey("maintenance_plans.id"), index=True)
    shift_id: Mapped[int | None] = mapped_column(ForeignKey("shifts.id"), index=True)
    brigade_id: Mapped[int | None] = mapped_column(ForeignKey("brigades.id"), index=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    txk_type: Mapped[str] = mapped_column(String(50))
    moto_hours: Mapped[float] = mapped_column(Float, default=0.0)
    garage_number: Mapped[str] = mapped_column(String(20))      # snapshot

    workers_count: Mapped[int] = mapped_column(Integer, default=0)
    total_norm_hours: Mapped[float] = mapped_column(Float, default=0.0)
    unperformed_summary: Mapped[str | None] = mapped_column(Text)   # "53, 54-punktlar bajarilmadi" (3.9, generatsiya)
    tn_vehicle_inspection: Mapped[str | None] = mapped_column(Text) # transport ko'rigi natijasi (3.7-2)
    is_final: Mapped[bool] = mapped_column(Boolean, default=True)   # False = TXK keyingi smenada davom etadi

    status: Mapped[ActStatus] = mapped_column(Enum(ActStatus), default=ActStatus.DRAFT, index=True)
    revision_no: Mapped[int] = mapped_column(Integer, default=0)

    creator_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    master_checked_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    master_checked_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    chief_approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    chief_approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    tn_checked_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    tn_checked_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    manager_approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    manager_approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    # Qaytarish (3.11)
    rejected_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    rejected_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    returned_to_status: Mapped[ActStatus | None] = mapped_column(Enum(ActStatus))

    plan: Mapped["MaintenancePlan"] = relationship(back_populates="act")
    shift: Mapped["Shift | None"] = relationship(back_populates="acts")
    machine: Mapped["Machine"] = relationship(back_populates="acts")
    items: Mapped[list["ActItem"]] = relationship(
        back_populates="act", cascade="all, delete-orphan", order_by="ActItem.sort_order"
    )
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="act")
    history: Mapped[list["ActHistory"]] = relationship(
        back_populates="act", cascade="all, delete-orphan", order_by="ActHistory.id"
    )

    # ⬇️ MANA SHU QATORLARNI QO'SHIB QO'YING:
    brigade: Mapped["Brigade | None"] = relationship("Brigade")
    creator: Mapped["User | None"] = relationship("User", foreign_keys="[ActOfAcceptance.creator_id]")
    master_checked_by: Mapped["User | None"] = relationship("User", foreign_keys="[ActOfAcceptance.master_checked_by_id]")
    chief_approved_by: Mapped["User | None"] = relationship("User", foreign_keys="[ActOfAcceptance.chief_approved_by_id]")
    tn_checked_by: Mapped["User | None"] = relationship("User", foreign_keys="[ActOfAcceptance.tn_checked_by_id]")
    manager_approved_by: Mapped["User | None"] = relationship("User", foreign_keys="[ActOfAcceptance.manager_approved_by_id]")


class ActItem(Base):
    """
    Dalolatnoma qatori: reglament punkti snapshoti + natija (3.9).
    Reglament keyin o'zgarsa ham dalolatnoma o'zgarmaydi.
    """
    __tablename__ = "act_items"
    __table_args__ = (UniqueConstraint("act_id", "txk_type", "item_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    act_id: Mapped[int] = mapped_column(ForeignKey("acts_of_acceptance.id"), index=True)
    work_order_id: Mapped[int | None] = mapped_column(ForeignKey("work_orders.id", ondelete="SET NULL"))
    reglament_work_id: Mapped[int | None] = mapped_column(ForeignKey("reglament_works.id", ondelete="SET NULL"))

    txk_type: Mapped[str] = mapped_column(String(50), default="")   
    is_carryover: Mapped[bool] = mapped_column(Boolean, default=False)  
    item_number: Mapped[str] = mapped_column(String(30))
    work_name: Mapped[str] = mapped_column(String(300))
    unit: Mapped[str] = mapped_column(String(30), default="soat")
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)
    result: Mapped[ActItemResult] = mapped_column(Enum(ActItemResult), default=ActItemResult.NOT_PERFORMED)

    worker_id: Mapped[int | None] = mapped_column(ForeignKey("workers.id"))
    worker_tabel_number: Mapped[str | None] = mapped_column(String(50))
    worker_name: Mapped[str | None] = mapped_column(String(120))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    act: Mapped["ActOfAcceptance"] = relationship(back_populates="items")


class ActHistory(Base):
    """Dalolatnoma audit jurnali (3.11): kim, qachon, avvalgi/yangi qiymat, sabab."""
    __tablename__ = "act_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    act_id: Mapped[int] = mapped_column(ForeignKey("acts_of_acceptance.id"), index=True)
    action: Mapped[str] = mapped_column(String(50))   # created, submitted, master_checked, chief_approved,
                                                      # tn_checked, manager_approved, rejected, reopened, edited
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    user_name: Mapped[str] = mapped_column(String(120))
    revision_no: Mapped[int] = mapped_column(Integer, default=0)

    old_status: Mapped[str | None] = mapped_column(String(50))
    new_status: Mapped[str | None] = mapped_column(String(50))
    field_changed: Mapped[str | None] = mapped_column(String(100))  # masalan "item:53.result", "total_norm_hours"
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(Text)
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=now_tashkent, server_default=func.now())

    act: Mapped["ActOfAcceptance"] = relationship(back_populates="history")


# ═══════════════════════════════════════════════════════════
# 9. OYLIK HISOB-KITOB VA MUKOFOT (TZ 3.13 – 3.15)
#    Mukofot hozircha qo'lda kiritiladi; formula keyin BonusScheme orqali ulanadi.
# ═══════════════════════════════════════════════════════════

class BonusScheme(CreatedMixin, Base):
    """
    Mukofot qoidasi (3.15). Hozir source=MANUAL: qiymatlar hisobotda qo'lda kiritiladi.
    Keyinchalik source=FORMULA: `formula` va `parameters` to'ldiriladi.
    """
    __tablename__ = "bonus_schemes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    source: Mapped[BonusSource] = mapped_column(Enum(BonusSource), default=BonusSource.MANUAL)
    formula: Mapped[str | None] = mapped_column(Text)            # kelajakda
    parameters: Mapped[dict | None] = mapped_column(JSON)        # kelajakda: koeffitsient, shkala va h.k.
    valid_from: Mapped[dt.date | None] = mapped_column(Date)
    valid_to: Mapped[dt.date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class MonthlyBrigadeReport(TimestampMixin, Base):
    """
    "Hisobot oyi uchun brigada (smena) a'zolari tomonidan me'yorlashtirilgan
    naryad-topshiriqlarni bajarish ko'rsatkichlari va mukofot miqdori" jadvali (3.14).
    Sarlavha: oy × brigada. Smena qatorlari — MonthlyReportShiftRow.
    """
    __tablename__ = "monthly_brigade_reports"
    __table_args__ = (
        UniqueConstraint("year", "month", "brigade_id"),
        CheckConstraint("month BETWEEN 1 AND 12", name="month_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    year: Mapped[int] = mapped_column(Integer)
    month: Mapped[int] = mapped_column(Integer)
    brigade_id: Mapped[int] = mapped_column(ForeignKey("brigades.id"), index=True)

    avg_workers_count: Mapped[float] = mapped_column(Float, default=0.0)   # ishchilarning o'rtacha soni
    total_norm_hours: Mapped[float] = mapped_column(Float, default=0.0)    # = tasdiqlangan ishlar yig'indisi
    plan_norm_hours: Mapped[float | None] = mapped_column(Float)           # qo'lda (ixtiyoriy)
    completion_percentage: Mapped[float | None] = mapped_column(Float)

    # Mukofot (hozircha qo'lda)
    bonus_source: Mapped[BonusSource] = mapped_column(Enum(BonusSource), default=BonusSource.MANUAL)
    bonus_scheme_id: Mapped[int | None] = mapped_column(ForeignKey("bonus_schemes.id"))
    coefficient: Mapped[float | None] = mapped_column(Float)               # belgilangan koeffitsient (qo'lda)
    bonus_percentage: Mapped[float | None] = mapped_column(Float)
    total_bonus_amount: Mapped[float | None] = mapped_column(Float)

    status: Mapped[MonthlyReportStatus] = mapped_column(
        Enum(MonthlyReportStatus), default=MonthlyReportStatus.DRAFT, index=True
    )
    calculated_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    calculated_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    approved_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    comment: Mapped[str | None] = mapped_column(Text)

    brigade: Mapped["Brigade"] = relationship(back_populates="monthly_reports")
    bonus_scheme: Mapped["BonusScheme | None"] = relationship()
    shift_rows: Mapped[list["MonthlyReportShiftRow"]] = relationship(
        back_populates="report",
        cascade="all, delete-orphan",
        order_by=lambda: (MonthlyReportShiftRow.shift_date, MonthlyReportShiftRow.shift_type),
    )
    worker_rows: Mapped[list["MonthlyWorkerSummary"]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class MonthlyReportShiftRow(Base):
    """Har bir smena uchun qator: ishchilar soni, me'yor-soat, mukofot (3.14: 1–4)."""
    __tablename__ = "monthly_report_shift_rows"
    __table_args__ = (UniqueConstraint("report_id", "shift_date", "shift_type"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("monthly_brigade_reports.id"), index=True)
    shift_id: Mapped[int | None] = mapped_column(ForeignKey("shifts.id"))
    shift_date: Mapped[dt.date] = mapped_column(Date)
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))

    workers_count: Mapped[int] = mapped_column(Integer, default=0)        # roster'dan; qo'lda tahrirlanishi mumkin
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)         # tasdiqlangan aktlardan
    bonus_amount: Mapped[float | None] = mapped_column(Float)             # qo'lda kiritiladi
    is_manual_override: Mapped[bool] = mapped_column(Boolean, default=False)
    note: Mapped[str | None] = mapped_column(String(255))

    report: Mapped["MonthlyBrigadeReport"] = relationship(back_populates="shift_rows")


class MonthlyWorkerSummary(Base):
    """Ishchi kesimidagi oylik yakun (3.13) — hisobot yopilganda qotiriladi (snapshot)."""
    __tablename__ = "monthly_worker_summaries"
    __table_args__ = (UniqueConstraint("report_id", "worker_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("monthly_brigade_reports.id"), index=True)
    worker_id: Mapped[int] = mapped_column(ForeignKey("workers.id"), index=True)
    tabel_number: Mapped[str] = mapped_column(String(50))
    full_name: Mapped[str] = mapped_column(String(120))

    shifts_count: Mapped[int] = mapped_column(Integer, default=0)
    machines_count: Mapped[int] = mapped_column(Integer, default=0)
    items_count: Mapped[int] = mapped_column(Integer, default=0)
    norm_hours: Mapped[float] = mapped_column(Float, default=0.0)
    bonus_amount: Mapped[float | None] = mapped_column(Float)             # qo'lda

    report: Mapped["MonthlyBrigadeReport"] = relationship(back_populates="worker_rows")


# ═══════════════════════════════════════════════════════════
# 10. NAVBATDAN TASHQARI TA'MIR VA XAVFSIZLIK (qo'shimcha)
# ═══════════════════════════════════════════════════════════

class RepairRecord(CreatedMixin, Base):
    __tablename__ = "repair_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    repair_type: Mapped[str] = mapped_column(String(20), default="extra")   # planned / extra
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    master_name: Mapped[str | None] = mapped_column(String(120))
    reason: Mapped[str | None] = mapped_column(Text)
    act_number: Mapped[str | None] = mapped_column(String(50))
    started_at: Mapped[dt.datetime] = mapped_column(DateTime, default=now_tashkent, server_default=func.now())
    closed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    machine: Mapped["Machine"] = relationship(back_populates="repair_records")


class WorkReason(TimestampMixin, Base):
    """Ish bajarilmaslik / qaytarish sabablari. HECH QACHON o'chirilmaydi (tarix): faqat is_active=False."""
    __tablename__ = "work_reasons"
    __table_args__ = (UniqueConstraint("category", "kind", "name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[ReasonCategory] = mapped_column(Enum(ReasonCategory), index=True)
    kind: Mapped[ReasonKind] = mapped_column(Enum(ReasonKind), index=True)
    name: Mapped[str] = mapped_column(String(200))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class SafetyMeasure(TimestampMixin, Base):
    __tablename__ = "safety_measures"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(300), index=True)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    content: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    hazard_group: Mapped[int] = mapped_column(
        SmallInteger, default=2, server_default="2", index=True
    )
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)




class AppSettings(Base):
    """
    Tizimning global interfeys sozlamalari.
    Faqat bitta qator (id=1) saqlanadi.
    """
    __tablename__ = "app_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    
    # Ish turlari konfiguratsiyasi (JSON formatda saqlanadi)
    work_types_json: Mapped[list] = mapped_column(JSON, default=list)
    
    # Limitlar
    near_limit: Mapped[float] = mapped_column(Float, default=30.0)
    to_interval: Mapped[float] = mapped_column(Float, default=250.0)
    
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime, default=now_tashkent, server_default=func.now(), onupdate=now_tashkent
    )





# ═══════ Xavfsizlik: parol, rol yoki faollik o'zgarsa eski tokenlar bekor qilinadi ═══════
# Hamma joyda ishlaydi: API, admin panel, skriptlar (kod qayerdan o'zgartirganidan qat'i nazar).
_TOKEN_SENSITIVE_FIELDS = ("password_hash", "role", "is_active")


@event.listens_for(User, "before_update")
def _bump_token_version_on_sensitive_change(mapper, connection, target):
    state = sa_inspect(target)
    if any(state.attrs[f].history.has_changes() for f in _TOKEN_SENSITIVE_FIELDS):
        target.token_version = (target.token_version or 0) + 1
