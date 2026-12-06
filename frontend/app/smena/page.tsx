"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  UsersIcon, UserXIcon, SunIcon, MoonIcon, CheckCircle2Icon,
  Loader2, RefreshCwIcon, PlusIcon, ArrowRightIcon, LogOutIcon,
  AlertTriangleIcon, XCircleIcon, ShieldAlertIcon
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { DatePicker } from "@/components/ui/date-picker";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter,
  DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { getSession } from "@/services/auth";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
export interface ShiftRosterItem {
  id: number;
  shift_id: number;
  worker_id: number;
  tabel_number: string;
  is_present: boolean;
  absence_reason?: string | null;
  replacement_worker_id?: number | null;
  worker_name?: string | null;
  worker_profession?: string | null;
  replacement_worker_name?: string | null;
}

export interface Shift {
  id: number;
  shift_date: string;
  shift_type: "day" | "night";
  brigade_id: number;
  brigade_name?: string | null;
  master_name?: string | null;
  status: "open" | "closed";
  opened_at?: string | null;
  closed_at?: string | null;
  present_workers_count: number;
  notes?: string | null;
  roster: ShiftRosterItem[];
}

export interface Brigade {
  id: number;
  name: string;
  leader_name?: string | null;
  workers_count: number;
}

export interface Worker {
  id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  rank: number;
  brigade_id?: number | null;
  shift_pattern: string;
  is_field_worker: boolean;
}

interface NewRosterEntry {
  worker_id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  rank: number;
  is_present: boolean;
  absence_reason: string;
  replacement_worker_id: number | null;
}

const fmt = (s: string, vars: Record<string, string | number>) =>
  s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? ""));

export default function ShiftsManagementPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);
  const dateLocale = locale === "ru" ? "ru-RU" : "uz-UZ";

  const [shifts, setShifts] = useState<Shift[]>([]);
  const [brigades, setBrigades] = useState<Brigade[]>([]);
  const [allWorkers, setAllWorkers] = useState<Worker[]>([]);
  const [loading, setLoading] = useState(true);

  const [selectedDate, setSelectedDate] = useState<Date | undefined>(new Date());
  const [selectedShiftType, setSelectedShiftType] = useState<"day" | "night">("day");
  const [currentTime, setCurrentTime] = useState(new Date());

  const [activeShift, setActiveShift] = useState<Shift | null>(null);
  // Yopilmay qolib ketgan eski smenalar (16 soatdan ortiq ochiq) — ogohlantirish va yopish uchun
  const [staleShifts, setStaleShifts] = useState<Shift[]>([]);
  const [userRole, setUserRole] = useState<string>("master");

  const isInitialSyncDone = useRef(false);
  const activeParamsRef = useRef({ dateStr: "", shift: "day" });

  // Markaziy chiroyli xabarnoma (Alert o'rniga)
  const [notice, setNotice] = useState<{
    open: boolean;
    type: "success" | "error" | "warning";
    title: string;
    message: string;
  }>({
    open: false,
    type: "success",
    title: "",
    message: "",
  });

  const showNotice = (type: "success" | "error" | "warning", title: string, message: string) => {
    setNotice({ open: true, type, title, message });
  };

  useEffect(() => {
    const s = getSession();
    if (s?.user) {
      setUserRole((s.user.role || "").toLowerCase());
    }
  }, []);

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 60000);
    return () => clearInterval(timer);
  }, []);

  const dateStr = useMemo(() => {
    const d = selectedDate || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }, [selectedDate]);

  activeParamsRef.current = { dateStr, shift: selectedShiftType };

  // Modallar
  const [openModal, setOpenModal] = useState(false);
  const [closeModal, setCloseModal] = useState(false);
  const [closeNotes, setCloseNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const [newBrigadeId, setNewBrigadeId] = useState<string>("");
  const [newRoster, setNewRoster] = useState<NewRosterEntry[]>([]);
  const [newShiftNotes, setNewShiftNotes] = useState("");

  const [absenceModalItem, setAbsenceModalItem] = useState<ShiftRosterItem | null>(null);
  const [absenceReason, setAbsenceReason] = useState("");
  const [replacementWorkerId, setReplacementWorkerId] = useState<string>("none");

  const shiftLabel = (type: "day" | "night") =>
    type === "day" ? t("sh_day_cap") : t("sh_night_cap");

  /* ═══════════════ VAQT VA SANA TEKSHIRUVI ═══════════════ */
  const isPastDate = useMemo(() => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const selected = selectedDate ? new Date(selectedDate) : new Date();
    selected.setHours(0, 0, 0, 0);
    return selected < today;
  }, [selectedDate]);

  const isTimeLateForShift = useMemo(() => {
    const hour = currentTime.getHours();
    if (selectedShiftType === "day") {
      return hour > 14;
    }
    return false;
  }, [currentTime, selectedShiftType]);

  /* ═══════════════ MA'LUMOTLARNI YUKLASH ═══════════════ */
  const loadData = async (
    targetDate = activeParamsRef.current.dateStr,
    targetShift = activeParamsRef.current.shift,
    showLoader = false
  ) => {
    if (!targetDate) return;
    try {
      if (showLoader) setLoading(true);

      const [bRes, wRes, sRes, stRes] = await Promise.all([
        api.get<Brigade[]>("/api/brigades?active_only=true").catch(() => []),
        api.get<Worker[]>("/api/workers?active_only=true&field_workers_only=true").catch(() => []),
        api.get<Shift[]>(`/api/shifts?shift_date=${targetDate}&shift_type=${targetShift}`).catch(() => []),
        api.get<Shift[]>("/api/shifts/stale").catch(() => [] as Shift[]),
      ]);

      setBrigades(bRes || []);
      setAllWorkers(wRes || []);
      setShifts(sRes || []);
      setStaleShifts(stRes || []);
      // Bir sanada bir nechta smena bo'lishi mumkin (masalan, biri yopilgan, biri ochiq) — OCHIG'I ko'rsatiladi
      const list = sRes || [];
      setActiveShift(list.find((s) => s.status === "open") ?? list[0] ?? null);
    } catch (e) {
      console.error(e);
    } finally {
      if (showLoader) setLoading(false);
    }
  };

  /* ═══════════════ AKTIV SMENANI TEKSHIRISH ═══════════════ */
  const checkAndSyncActiveShift = async () => {
    try {
      const active = await api.get<Shift | null>("/api/shifts/current/active");
      if (active && active.status === "open") {
        setActiveShift(active);
        const [y, m, d] = active.shift_date.split("-").map(Number);
        setSelectedDate(new Date(y, m - 1, d));
        setSelectedShiftType(active.shift_type);
        return active;
      }
    } catch (err) {
      console.warn(err);
    }
    return null;
  };

  useEffect(() => {
    let isCancelled = false;

    const initialize = async () => {
      setLoading(true);
      let targetDateStr = dateStr;
      let targetShift: "day" | "night" = selectedShiftType;

      const active = await checkAndSyncActiveShift();
      if (active) {
        targetDateStr = active.shift_date;
        targetShift = active.shift_type;
      }

      if (!isCancelled) {
        await loadData(targetDateStr, targetShift, false);
        setLoading(false);
        isInitialSyncDone.current = true;
      }
    };

    initialize();

    const timer = setInterval(() => {
      if (isInitialSyncDone.current) {
        loadData(activeParamsRef.current.dateStr, activeParamsRef.current.shift, false);
      }
    }, 30000);

    return () => {
      isCancelled = true;
      clearInterval(timer);
    };
  }, []);

  useEffect(() => {
    if (!isInitialSyncDone.current) return;
    loadData(dateStr, selectedShiftType, true);
  }, [dateStr, selectedShiftType]);

  const handleBrigadeChange = (bIdStr: string) => {
    setNewBrigadeId(bIdStr);
    const bId = Number(bIdStr);
    if (!bId) { setNewRoster([]); return; }

    const brigadeWorkers = allWorkers.filter((w) => w.brigade_id === bId);
    setNewRoster(
      brigadeWorkers.map((w) => ({
        worker_id: w.id,
        tabel_number: w.tabel_number,
        full_name: w.full_name,
        profession: w.profession,
        rank: w.rank,
        is_present: true,
        absence_reason: "",
        replacement_worker_id: null,
      }))
    );
  };

  /* ═══════════════ SMENA OCHISH ═══════════════ */
  const handleOpenShiftSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (isPastDate) {
      return showNotice("warning", tr("Sana xatosi", "Ошибка даты"), t("sh_alert_past_date"));
    }
    if (!newBrigadeId) {
      return showNotice("warning", tr("Brigada tanlanmadi", "Бригада не выбрана"), t("sh_alert_pick_brigade"));
    }
    if (newRoster.length === 0) {
      return showNotice("warning", tr("Ishchilar yo'q", "Нет рабочих"), t("sh_alert_no_workers"));
    }

    const invalidAbsence = newRoster.some(
      (r) => !r.is_present && (!r.absence_reason || r.absence_reason.length < 3)
    );
    if (invalidAbsence) {
      return showNotice("warning", tr("Sabab kiritilmadi", "Причина не указана"), t("sh_alert_absence_reason"));
    }

    setSubmitting(true);
    try {
      await api.post("/api/shifts/open", {
        shift_date: dateStr,
        shift_type: selectedShiftType,
        brigade_id: Number(newBrigadeId),
        notes: newShiftNotes.trim() || undefined,
        roster: newRoster.map((r) => ({
          worker_id: r.worker_id,
          is_present: r.is_present,
          absence_reason: !r.is_present ? r.absence_reason : undefined,
          replacement_worker_id:
            !r.is_present && r.replacement_worker_id ? Number(r.replacement_worker_id) : undefined,
        })),
      });

      showNotice("success", tr("Smena ochildi!", "Смена открыта!"), t("sh_alert_opened_ok"));
      setOpenModal(false);
      setNewBrigadeId("");
      setNewRoster([]);
      setNewShiftNotes("");
      await checkAndSyncActiveShift();
      await loadData();
    } catch (err: any) {
      showNotice("error", tr("Ochib bo'lmadi", "Не удалось открыть"), err?.response?.data?.detail || err?.message || t("sh_alert_open_fail"));
    } finally {
      setSubmitting(false);
    }
  };

  /* ═══════════════ SMENANI YOPISH ═══════════════ */
  const handleCloseShiftSubmit = async () => {
    if (!activeShift) return;
    setSubmitting(true);
    try {
      const res = await api.post<any>(`/api/shifts/${activeShift.id}/close`, {
        notes: closeNotes.trim() || undefined,
      });

      showNotice("success", tr("Smena yopildi!", "Смена закрыта!"), fmt(t("sh_alert_closed_ok"), { n: res?.act_ids?.length || 0 }));
      setCloseModal(false);
      setCloseNotes("");
      await loadData();
    } catch (err: any) {
      showNotice("error", tr("Yopib bo'lmadi", "Не удалось закрыть"), err?.response?.data?.detail || err?.message);
    } finally {
      setSubmitting(false);
    }
  };

  const submitMarkAbsence = async () => {
    if (!absenceModalItem) return;
    if (!absenceReason.trim() || absenceReason.trim().length < 3) {
      return showNotice("warning", tr("Diqqat", "Внимание"), t("sh_alert_absence_full"));
    }
    try {
      await api.post(`/api/shift-rosters/${absenceModalItem.id}/absence`, {
        absence_reason: absenceReason.trim(),
        replacement_worker_id:
          replacementWorkerId && replacementWorkerId !== "none" ? Number(replacementWorkerId) : null,
      });
      setAbsenceModalItem(null);
      setAbsenceReason("");
      setReplacementWorkerId("none");
      await loadData();
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    }
  };

  const handleMarkPresent = async (rosterId: number) => {
    try {
      await api.post(`/api/shift-rosters/${rosterId}/present`, {});
      await loadData();
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    }
  };

  const timeFmt = (iso: string) =>
    new Date(iso).toLocaleTimeString(dateLocale, { hour: "2-digit", minute: "2-digit" });

  const canManageShifts = userRole === "master" || userRole === "admin";

  return (
    <div className="max-w-[1700px] mx-auto space-y-3.5 pb-16 text-xs p-2 sm:p-4">
      
      {/* 0. YOPILMAY QOLGAN ESKI SMENA OGOHLANTIRISHI */}
      {staleShifts.length > 0 && (
        <div className="p-3.5 rounded-xl border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/40 text-amber-900 dark:text-amber-200 space-y-2">
          <div className="flex items-center gap-2 font-bold text-[13px]">
            <AlertTriangleIcon className="size-4 shrink-0" />
            {tr("Yopilmay qolgan smena bor", "Есть незакрытая смена")}
          </div>
          <p className="text-[11.5px]">
            {tr(
              "Bu smena yopilmaguncha yangi smena ochib bo'lmaydi. Yopilganda shu smenaning dalolatnomalari shakllanadi (allaqachon bor dalolatnomalar takrorlanmaydi).",
              "Пока эта смена не закрыта, новую открыть нельзя. При закрытии формируются акты этой смены (существующие акты не дублируются)."
            )}
          </p>
          {staleShifts.map((s) => (
            <div key={s.id} className="flex flex-wrap items-center gap-2 text-[12px]">
              <span className="font-mono font-bold">#{s.id}</span>
              <span>
                {s.shift_date.split("-").reverse().join(".")} ·{" "}
                {s.shift_type === "day" ? tr("kunduzgi", "дневная") : tr("tungi", "ночная")} ·{" "}
                {s.brigade_name || "—"}
              </span>
              {canManageShifts && (
                <Button
                  size="sm"
                  className="h-7 px-3 text-[11px] font-bold bg-rose-600 hover:bg-rose-700 text-white"
                  onClick={() => {
                    setActiveShift(s);
                    setCloseModal(true);
                  }}
                >
                  {tr("Shu smenani yopish", "Закрыть эту смену")}
                </Button>
              )}
            </div>
          ))}
        </div>
      )}

      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shadow-md shrink-0">
            <UsersIcon className="size-5" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-slate-100 leading-tight">
              {t("sh_title")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {t("sh_sub")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <Button
            variant="outline"
            size="sm"
            onClick={async () => {
              await checkAndSyncActiveShift();
              await loadData();
            }}
            className="h-9 text-xs font-bold border-slate-200 dark:border-slate-700"
          >
            <RefreshCwIcon className="size-3.5 mr-1 text-slate-500 dark:text-slate-400" /> {t("btn_refresh")}
          </Button>

          {activeShift && activeShift.status === "open" ? (
            <div className="flex items-center gap-2">
              <Badge className="bg-emerald-100 dark:bg-emerald-500/15 text-emerald-800 dark:text-emerald-300 border-emerald-300 dark:border-emerald-500/40 font-bold text-xs px-3 py-1.5 flex items-center gap-1.5">
                <CheckCircle2Icon className="size-3.5" />
                <span>
                  {fmt(t("sh_active_badge"), {
                    b: activeShift.brigade_name ?? "",
                    type: activeShift.shift_type === "day" ? t("sh_day_lc") : t("sh_night_lc"),
                  })}
                </span>
              </Badge>

              {canManageShifts && (
                <Button onClick={() => setCloseModal(true)} className="h-9 px-4 bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-sm">
                  <LogOutIcon className="size-4 mr-1.5" /> {t("sh_btn_close_shift")}
                </Button>
              )}
            </div>
          ) : (
            canManageShifts && (
              <Button
                onClick={() => setOpenModal(true)}
                disabled={isPastDate}
                className={cn(
                  "h-9 px-4 font-bold text-xs shadow-sm flex items-center gap-2",
                  isPastDate
                    ? "bg-slate-300 dark:bg-slate-700 text-slate-500 dark:text-slate-400 cursor-not-allowed"
                    : "bg-blue-600 hover:bg-blue-700 text-white"
                )}
              >
                <PlusIcon className="size-4" /> {t("sh_btn_open_shift")}
              </Button>
            )
          )}
        </div>
      </div>

      {/* 2. SANA VA SMENA TOOLBARI */}
      <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2 flex-wrap">
          <div className="w-36">
            <DatePicker date={selectedDate} setDate={setSelectedDate} className="h-9 text-xs font-bold" />
          </div>

          <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-800 p-1 rounded-xl">
            <button
              onClick={() => setSelectedShiftType("day")}
              className={cn(
                "px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-all",
                selectedShiftType === "day"
                  ? "bg-amber-500 text-white shadow-sm"
                  : "text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <SunIcon className="size-3.5" /> {t("sh_day_range")}
            </button>
            <button
              onClick={() => setSelectedShiftType("night")}
              className={cn(
                "px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-all",
                selectedShiftType === "night"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <MoonIcon className="size-3.5" /> {t("sh_night_range")}
            </button>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {isTimeLateForShift && !activeShift && (
            <div className="flex items-center gap-1.5 text-[11px] text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-500/10 px-2.5 py-1.5 rounded-lg border border-amber-200 dark:border-amber-500/30">
              <AlertTriangleIcon className="size-3.5 shrink-0" />
              <span>{t("sh_time_rule_day")}</span>
            </div>
          )}

          <div>
            {activeShift ? (
              <Badge
                className={cn(
                  "text-[11px] font-bold px-2.5 py-1",
                  activeShift.status === "open"
                    ? "bg-emerald-50 dark:bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border-emerald-300 dark:border-emerald-500/40"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-300 dark:border-slate-600"
                )}
              >
                {activeShift.status === "open" ? t("sh_status_open") : t("sh_status_closed")}
              </Badge>
            ) : (
              <Badge variant="outline" className="text-[11px] text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-500/10 border-amber-300 dark:border-amber-500/40">
                {t("sh_status_not_opened")}
              </Badge>
            )}
          </div>
        </div>
      </div>

      {/* 3. FAOL SMENA REKVIZITLARI */}
      {activeShift && (
        <Card className="p-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-sm rounded-xl">
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-5 gap-4 text-xs">
            <div>
              <span className="text-slate-400 dark:text-slate-500 block text-[11px] uppercase font-semibold">{t("sh_lbl_brigade")}</span>
              <strong className="text-slate-900 dark:text-slate-100 text-[14px]">{activeShift.brigade_name || t("sh_unknown")}</strong>
            </div>
            <div>
              <span className="text-slate-400 dark:text-slate-500 block text-[11px] uppercase font-semibold">{t("sh_lbl_master")}</span>
              <strong className="text-slate-900 dark:text-slate-100 text-[14px]">{activeShift.master_name || t("sh_master_default")}</strong>
            </div>
            <div>
              <span className="text-slate-400 dark:text-slate-500 block text-[11px] uppercase font-semibold">{t("sh_lbl_present_now")}</span>
              <strong className="text-emerald-700 dark:text-emerald-300 font-mono text-[14px] font-bold">
                {fmt(t("sh_present_of"), { p: activeShift.present_workers_count, n: activeShift.roster.length })}
              </strong>
            </div>
            <div>
              <span className="text-slate-400 dark:text-slate-500 block text-[11px] uppercase font-semibold">{t("sh_lbl_opened_at")}</span>
              <span className="font-mono text-slate-700 dark:text-slate-200 text-[13px]">
                {activeShift.opened_at ? timeFmt(activeShift.opened_at) : "—"}
              </span>
            </div>
            <div>
              <span className="text-slate-400 dark:text-slate-500 block text-[11px] uppercase font-semibold">{t("sh_lbl_closed_at")}</span>
              <span
                className={cn(
                  "font-mono text-[13px]",
                  activeShift.closed_at
                    ? "text-rose-700 dark:text-rose-300 font-bold"
                    : "text-slate-400 dark:text-slate-500 italic"
                )}
              >
                {activeShift.closed_at ? timeFmt(activeShift.closed_at) : t("sh_still_open")}
              </span>
            </div>
          </div>
        </Card>
      )}

      {/* 4. ASOSIY JADVAL: CHILANGARLAR DAVOMATI */}
      <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
        <div className="p-3.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/40 flex items-center justify-between">
          <h2 className="font-bold text-slate-900 dark:text-slate-100 text-xs">
            {t("sh_roster_title")}{" "}
            {activeShift ? fmt(t("sh_roster_count"), { n: activeShift.roster.length }) : ""}
          </h2>
        </div>

        <div className="overflow-x-auto">
          {!activeShift ? (
            <div className="p-16 text-center text-slate-400 dark:text-slate-500 space-y-3">
              <UsersIcon className="size-10 text-slate-300 dark:text-slate-600 mx-auto" />
              <p className="text-[13px] font-medium text-slate-600 dark:text-slate-300">
                {t("sh_not_opened_msg")}
              </p>
              {!isPastDate && canManageShifts && (
                <Button onClick={() => setOpenModal(true)} className="bg-blue-600 hover:bg-blue-700 text-white h-9 px-4 text-xs font-bold">
                  <PlusIcon className="size-4 mr-1.5" /> {t("sh_btn_open_now")}
                </Button>
              )}
            </div>
          ) : (
            <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                <tr>
                  <th className="py-2.5 px-4 w-14 text-center">{t("col_num" as any)}</th>
                  <th className="py-2.5 px-4 w-24">{t("sh_col_tabel" as any)}</th>
                  <th className="py-2.5 px-4 min-w-[200px]">{t("sh_col_fio" as any)}</th>
                  <th className="py-2.5 px-4 min-w-[160px]">{t("sh_col_profession" as any)}</th>
                  <th className="py-2.5 px-4 w-20 text-center">{t("sh_col_rank" as any) || "Razryad"}</th>
                  <th className="py-2.5 px-4 w-32 text-center">{t("sh_col_state" as any)}</th>
                  <th className="py-2.5 px-4 min-w-[220px]">{t("sh_col_absence" as any)}</th>
                  <th className="py-2.5 px-4 w-28 text-right">{t("col_action" as any)}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {activeShift.roster.map((r, idx) => {
                // Xodimning razryadini aniqlaymiz:
                const workerRank = (r as any).worker_rank ?? (r as any).rank ?? allWorkers.find(w => w.id === r.worker_id)?.rank ?? "—";

                return (
                  <tr
                    key={r.id}
                    className={cn(
                      "hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors",
                      !r.is_present && "bg-rose-50/20 dark:bg-rose-500/5"
                    )}
                  >
                    <td className="py-3 px-4 text-center text-slate-400 dark:text-slate-500 font-mono text-[11px]">{idx + 1}</td>
                    <td className="py-3 px-4">
                      <Badge variant="outline" className="font-mono bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 dark:border-slate-700 text-[11px]">
                        #{r.tabel_number}
                      </Badge>
                    </td>
                    <td className="py-3 px-4 font-bold text-slate-900 dark:text-slate-100">{r.worker_name}</td>
                    <td className="py-3 px-4 text-slate-600 dark:text-slate-300">{r.worker_profession}</td>
                    
                    {/* ✅ YANGI ALOHIDA RAZRYAD KATAGI */}
                    <td className="py-3 px-4 text-center">
                      <Badge variant="outline" className="font-mono text-xs px-2 py-0.5 border-slate-300 dark:border-slate-700 font-bold bg-slate-50 dark:bg-slate-800">
                        {workerRank !== "—" ? `${workerRank}-R` : "—"}
                      </Badge>
                    </td>

                    <td className="py-3 px-4 text-center">
                      {r.is_present ? (
                        <Badge className="bg-emerald-50 dark:bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border-emerald-200 dark:border-emerald-500/30 font-bold text-[10.5px]">
                          <CheckCircle2Icon className="size-3 mr-1 text-emerald-600 dark:text-emerald-400" /> {t("sh_in_shift" as any)}
                        </Badge>
                      ) : (
                        <Badge className="bg-rose-50 dark:bg-rose-500/10 text-rose-800 dark:text-rose-300 border-rose-200 dark:border-rose-500/30 font-bold text-[10.5px]">
                          <UserXIcon className="size-3 mr-1 text-rose-600 dark:text-rose-400" /> {t("sh_absent" as any)}
                        </Badge>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      {!r.is_present ? (
                        <div className="space-y-0.5">
                          <span className="text-rose-700 dark:text-rose-300 font-medium block">
                            {t("sh_reason_prefix" as any)} {r.absence_reason || t("sh_not_specified" as any)}
                          </span>
                          {r.replacement_worker_name && (
                            <span className="text-[10.5px] text-blue-600 dark:text-blue-300 flex items-center gap-1 font-mono">
                              <ArrowRightIcon className="size-3" /> {t("sh_replaced_by" as any)} {r.replacement_worker_name}
                            </span>
                          )}
                        </div>
                      ) : (
                        <span className="text-slate-400 dark:text-slate-500 italic">—</span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-right">
                      {activeShift.status === "open" && canManageShifts &&
                        (r.is_present ? (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setAbsenceModalItem(r);
                              setAbsenceReason("");
                              setReplacementWorkerId("none");
                            }}
                            className="h-7 px-2 text-[10.5px] text-rose-600 dark:text-rose-300 border-rose-200 dark:border-rose-500/30 hover:bg-rose-50 dark:hover:bg-rose-500/10 font-bold"
                          >
                            {t("sh_btn_mark_absent" as any)}
                          </Button>
                        ) : (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleMarkPresent(r.id)}
                            className="h-7 px-2 text-[10.5px] text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-500/30 hover:bg-emerald-50 dark:hover:bg-emerald-500/10 font-bold"
                          >
                            {t("sh_btn_mark_present" as any)}
                          </Button>
                        ))}
                    </td>
                  </tr>
                );
              })}
              </tbody>
            </table>
          )}
        </div>
      </Card>

      {/* ═══════════════ MODAL: YANGI SMENA OCHISH ═══════════════ */}
      {openModal && (
        <Dialog open onOpenChange={setOpenModal}>
          <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
            <form onSubmit={handleOpenShiftSubmit}>
              <DialogHeader className="mb-4">
                <DialogTitle className="text-base font-bold flex items-center gap-2">
                  <UsersIcon className="size-5 text-blue-600 dark:text-blue-400" /> {t("sh_open_modal_title")}
                </DialogTitle>
                <DialogDescription asChild>
                  <div className="text-xs text-slate-500 dark:text-slate-400 pt-1">
                    {t("sh_open_modal_desc")}
                  </div>
                </DialogDescription>
              </DialogHeader>

              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-3 p-3.5 bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl">
                  <div>
                    <Label className="text-[12px] text-slate-500 dark:text-slate-400 mb-1 block">{t("sh_lbl_shift_date")}</Label>
                    <div className="font-bold text-slate-900 dark:text-slate-100 text-sm font-mono mt-1">{dateStr}</div>
                  </div>
                  <div>
                    <Label className="text-[12px] text-slate-500 dark:text-slate-400 mb-1 block">{t("sh_lbl_shift_type")}</Label>
                    <div className="font-bold text-slate-900 dark:text-slate-100 text-sm mt-1 flex items-center gap-1.5">
                      {selectedShiftType === "day" ? (
                        <SunIcon className="size-4 text-amber-500" />
                      ) : (
                        <MoonIcon className="size-4 text-indigo-500" />
                      )}
                      {shiftLabel(selectedShiftType)}
                    </div>
                  </div>
                  <div>
                    <Label className="text-[12px] text-slate-700 dark:text-slate-200 mb-1 block font-bold">{t("sh_lbl_duty_brigade")}</Label>
                    <Select value={newBrigadeId} onValueChange={handleBrigadeChange}>
                      <SelectTrigger className="h-9 font-bold bg-white dark:bg-slate-900">
                        <SelectValue placeholder={t("sh_pick_brigade_ph")} />
                      </SelectTrigger>
                      <SelectContent>
                        {brigades.map((b) => (
                          <SelectItem key={b.id} value={String(b.id)} className="font-semibold">
                            {fmt(t("sh_brigade_opt"), { name: b.name, n: b.workers_count })}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                {newRoster.length > 0 && (
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <Label className="text-xs font-bold text-slate-800 dark:text-slate-100">
                        {fmt(t("sh_new_roster_title"), {
                          p: newRoster.filter((r) => r.is_present).length,
                          n: newRoster.length,
                        })}
                      </Label>
                    </div>
                    <div className="border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden max-h-72 overflow-y-auto">
                      <table className="w-full text-left border-collapse text-xs">
                        <thead className="bg-slate-50 dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400 font-semibold sticky top-0">
                          <tr>
                            <th className="py-2 px-3 w-16 text-center">{t("sh_col_came")}</th>
                            <th className="py-2 px-3 w-20">{t("sh_col_tabel_short")}</th>
                            <th className="py-2 px-3">{t("sh_col_fio")}</th>
                            <th className="py-2 px-3">{t("sh_col_profession")}</th>
                            <th className="py-2 px-3 min-w-[200px]">{t("sh_col_absent_reason")}</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                          {newRoster.map((r, i) => (
                            <tr
                              key={r.worker_id}
                              className={cn(
                                "hover:bg-slate-50 dark:hover:bg-slate-800/50",
                                !r.is_present && "bg-rose-50/40 dark:bg-rose-500/10"
                              )}
                            >
                              <td className="py-2.5 px-3 text-center">
                                <input
                                  type="checkbox"
                                  checked={r.is_present}
                                  onChange={(e) => {
                                    const checked = e.target.checked;
                                    setNewRoster((prev) =>
                                      prev.map((x, idx) =>
                                        idx === i
                                          ? { ...x, is_present: checked, absence_reason: checked ? "" : x.absence_reason }
                                          : x
                                      )
                                    );
                                  }}
                                  className="size-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                                />
                              </td>
                              <td className="py-2.5 px-3 font-mono font-bold text-slate-800 dark:text-slate-100">#{r.tabel_number}</td>
                              <td className="py-2.5 px-3 font-semibold text-slate-900 dark:text-slate-100">{r.full_name}</td>
                              <td className="py-2.5 px-3 text-slate-600 dark:text-slate-300">
                                {r.profession} ({fmt(t("sh_rank_short"), { n: r.rank })})
                              </td>
                              <td className="py-2.5 px-3">
                                {!r.is_present ? (
                                  <Input
                                    placeholder={t("sh_absence_ph_table")}
                                    value={r.absence_reason}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setNewRoster((prev) =>
                                        prev.map((x, idx) => (idx === i ? { ...x, absence_reason: val } : x))
                                      );
                                    }}
                                    className="h-7 text-xs bg-white dark:bg-slate-900 border-rose-300 dark:border-rose-500/40"
                                    required
                                  />
                                ) : (
                                  <span className="text-emerald-600 dark:text-emerald-400 font-medium">{t("sh_ready")}</span>
                                )}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}

                <div>
                  <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">{t("sh_notes_lbl")}</Label>
                  <Textarea
                    value={newShiftNotes}
                    onChange={(e) => setNewShiftNotes(e.target.value)}
                    placeholder={t("sh_notes_ph")}
                    rows={2}
                    className="text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700"
                  />
                </div>
              </div>

              <DialogFooter className="mt-5 pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setOpenModal(false)}>{t("btn_cancel")}</Button>
                <Button
                  type="submit"
                  disabled={submitting || !newBrigadeId || isPastDate}
                  className="bg-blue-600 hover:bg-blue-700 text-white font-bold"
                >
                  {submitting && <Loader2 className="size-4 animate-spin mr-1.5" />} {t("sh_btn_open_official")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ MODAL: KELMAGANLIKNI BELGILASH ═══════════════ */}
      {absenceModalItem && (
        <Dialog open onOpenChange={(o) => !o && setAbsenceModalItem(null)}>
          <DialogContent className="max-w-md rounded-2xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-1.5 text-rose-700 dark:text-rose-300">
                <UserXIcon className="size-4" /> {t("sh_absence_modal_title")}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-xs text-slate-500 dark:text-slate-400 pt-1">
                  <strong>{absenceModalItem.worker_name}</strong> (#{absenceModalItem.tabel_number}) {t("sh_absence_modal_desc")}
                </div>
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-3 py-2">
              <div>
                <Label className="text-xs font-bold text-slate-800 dark:text-slate-100">{t("sh_absence_reason_lbl")}</Label>
                <Input
                  value={absenceReason}
                  onChange={(e) => setAbsenceReason(e.target.value)}
                  placeholder={t("sh_absence_ph_modal")}
                  className="h-9 text-xs mt-1 bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                  autoFocus
                  required
                />
              </div>
              <div>
                <Label className="text-xs text-slate-600 dark:text-slate-300">{t("sh_replacement_lbl")}</Label>
                <Select value={replacementWorkerId} onValueChange={setReplacementWorkerId}>
                  <SelectTrigger className="h-9 text-xs mt-1 bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                    <SelectValue placeholder={t("sh_replacement_ph")} />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="none">{t("sh_replacement_none")}</SelectItem>
                    {allWorkers
                      .filter((w) => w.id !== absenceModalItem.worker_id)
                      .map((w) => (
                        <SelectItem key={w.id} value={String(w.id)}>
                          {w.full_name} ({w.profession}, #{w.tabel_number})
                        </SelectItem>
                      ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <DialogFooter className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
              <Button variant="outline" size="sm" onClick={() => setAbsenceModalItem(null)}>{t("btn_cancel")}</Button>
              <Button size="sm" onClick={submitMarkAbsence} className="bg-rose-600 hover:bg-rose-700 text-white font-bold">
                {t("btn_confirm")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ MODAL: SMENANI YOPISH ═══════════════ */}
      {closeModal && activeShift && (
        <Dialog open onOpenChange={setCloseModal}>
          <DialogContent className="max-w-md rounded-2xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-1.5 text-slate-900 dark:text-slate-100">
                <LogOutIcon className="size-4 text-rose-600 dark:text-rose-400" /> {t("sh_btn_close_shift")}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-xs text-slate-500 dark:text-slate-400 pt-1 leading-relaxed">
                  {t("sh_close_desc_pre")}{" "}
                  <strong>{t("sh_close_desc_strong")}</strong>{" "}
                  {t("sh_close_desc_post")}
                </div>
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-3 py-2">
              <div className="p-3 bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl space-y-1 text-slate-700 dark:text-slate-200">
                <div>
                  {t("sh_close_shift_lbl")}{" "}
                  <strong>{activeShift.shift_date} · {shiftLabel(activeShift.shift_type)}</strong>
                </div>
                <div>
                  {t("sh_close_brigade_lbl")}{" "}
                  <strong>{activeShift.brigade_name}</strong>
                </div>
                <div>
                  {t("sh_close_worked_lbl")}{" "}
                  <strong className="text-emerald-700 dark:text-emerald-300">
                    {fmt(t("sh_people_n"), { n: activeShift.present_workers_count })}
                  </strong>
                </div>
              </div>
              <div>
                <Label className="text-xs text-slate-700 dark:text-slate-200">{t("sh_close_notes_lbl")}</Label>
                <Textarea
                  value={closeNotes}
                  onChange={(e) => setCloseNotes(e.target.value)}
                  placeholder={t("sh_close_notes_ph")}
                  rows={3}
                  className="text-xs mt-1 bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                />
              </div>
            </div>
            <DialogFooter className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
              <Button variant="outline" size="sm" onClick={() => setCloseModal(false)}>{t("btn_cancel")}</Button>
              <Button size="sm" onClick={handleCloseShiftSubmit} disabled={submitting} className="bg-rose-600 hover:bg-rose-700 text-white font-bold">
                {submitting && <Loader2 className="size-3.5 animate-spin mr-1.5" />} {t("sh_btn_close_official")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ MARKAZIY XABARLAR MODALI (ALERT O'RNIGA) ═══════════════ */}
      <Dialog open={notice.open} onOpenChange={(o) => setNotice((prev) => ({ ...prev, open: o }))}>
        <DialogContent className="max-w-sm rounded-2xl p-6 text-center bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
          <div className="flex flex-col items-center gap-3">
            <div
              className={cn(
                "size-12 rounded-2xl flex items-center justify-center shrink-0 shadow-xs",
                notice.type === "success" && "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-800",
                notice.type === "error" && "bg-rose-50 text-rose-600 dark:bg-rose-950/60 dark:text-rose-400 border border-rose-200 dark:border-rose-800",
                notice.type === "warning" && "bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400 border border-amber-200 dark:border-amber-800"
              )}
            >
              {notice.type === "success" && <CheckCircle2Icon className="size-6" />}
              {notice.type === "error" && <XCircleIcon className="size-6" />}
              {notice.type === "warning" && <AlertTriangleIcon className="size-6" />}
            </div>

            <div>
              <DialogTitle className="text-base font-bold text-slate-900 dark:text-white">
                {notice.title}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-600 dark:text-slate-400 mt-1 leading-relaxed">
                {notice.message}
              </DialogDescription>
            </div>

            <Button
              size="sm"
              onClick={() => setNotice((prev) => ({ ...prev, open: false }))}
              className={cn(
                "w-full mt-2 font-bold text-xs h-9 text-white shadow-sm",
                notice.type === "success" && "bg-emerald-600 hover:bg-emerald-700",
                notice.type === "error" && "bg-rose-600 hover:bg-rose-700",
                notice.type === "warning" && "bg-amber-600 hover:bg-amber-700"
              )}
            >
              {t("btn_understand")}
            </Button>
          </div>
        </DialogContent>
      </Dialog>

    </div>
  );
}