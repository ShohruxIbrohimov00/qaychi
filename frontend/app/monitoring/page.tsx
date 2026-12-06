"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Loader2, SearchIcon, SendIcon, TruckIcon, SunIcon, MoonIcon,
  GaugeIcon, RefreshCwIcon, ClockIcon, CheckCircle2Icon, XCircleIcon,
  AlertTriangleIcon, InfoIcon, HistoryIcon, ArrowUpRightIcon,
  SparklesIcon, ClipboardList
} from "lucide-react";

import { DatePicker } from "@/components/ui/date-picker";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import {
  Dialog, DialogContent, DialogDescription, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useSettings } from "@/lib/settings";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
export type MachineStatus = "operation" | "waiting_txk" | "in_txk" | "repair" | "inactive";

export interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  location?: string | null;
  moto_hours: number;
  moto_hours_updated_at?: string | null;
  status: MachineStatus;
  reglament_id?: number | null;

  cycle_start_hours?: number | null;
  cycle_progress_hours?: number | null;
  reglament_cycle_hours?: number | null;
  
  last_txk_hours?: number | null;
  last_txk_date?: string | null;
  last_txk_type?: string | null;
  last_txk_entry_at?: string | null;
  last_txk_exit_at?: string | null;

  next_txk_hours?: number | null;
  next_txk_type?: string | null;
  // Backend (app/services/txk_cycle.py) — hisoblagich bo'yicha yagona hisob
  cycle_max?: number;
  due_txk_hours?: number | null;      // hozir rejalashtiriladigan TXK (o'tkazib yuborilganlar ichida eng to'liqi)
  due_txk_type?: string | null;
  txk_overdue_by?: number;
  next_txk_is_forecast?: boolean;
  is_txk_overdue: boolean;
  hours_to_next_txk?: number | null;
}

export interface CarryoverWork {
  id: number;
  machine_id: number;
  origin_txk_type: string;
  work_name: string;
  status: string;
  times_carried: number;
  reason?: string | null;
}

interface RowData {
  machine: Machine;
  cycleMax: number | null;
  cycleProgress: number;
  cyclePercent: number;
  nextTxkType: string;      // haqiqiy keyingi nuqta turi (nextTxkAt bilan juft)
  nextTxkAt: number;
  planTxkType: string;      // rejaga yuboriladigan TXK (o'tkazib yuborilganlar ichida eng to'liqi)
  planTxkAt: number;
  remaining: number;
  isOverdue: boolean;
  days: number;
  shifts: number;
  estDate: Date;
  carryovers: CarryoverWork[];
}

const SHIFTS_PER_DAY = 2;
const HOURS_PER_SHIFT = 12;
const HOURS_PER_DAY = SHIFTS_PER_DAY * HOURS_PER_SHIFT;

const formatDateDMY = (d: Date) =>
  `${String(d.getDate()).padStart(2, "0")}.${String(d.getMonth() + 1).padStart(2, "0")}.${d.getFullYear()}`;

const formatDateTimeDMY = (s?: string | null) => {
  if (!s) return "—";
  try {
    const clean = s.replace("T", " ").split(".")[0];
    const [datePart, timePart] = clean.split(" ");
    if (!datePart) return "—";

    const [y, m, d] = datePart.split("-");
    const time = timePart ? timePart.slice(0, 5) : "";

    return time ? `${d}.${m}.${y} ${time}` : `${d}.${m}.${y}`;
  } catch {
    return s;
  }
};

export default function MonitoringPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const { settings } = useSettings();
  const toInterval = settings.toInterval || 250;

  const [machines, setMachines] = useState<Machine[]>([]);
  const [carryovers, setCarryovers] = useState<CarryoverWork[]>([]);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<Set<number>>(new Set());

  // ✅ 4 TA TUGMALI STATUS FILTRI
  const [statusFilter, setStatusFilter] = useState<"all" | "overdue" | "near" | "with_carryover">("all");

  const [serviceDate, setServiceDate] = useState<Date | undefined>(new Date());
  const [serviceShift, setServiceShift] = useState<"day" | "night">("day");
  const [sending, setSending] = useState(false);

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

  /* ═══════════════ MA'LUMOTLARNI YUKLASH (QARZLAR BILAN BIRGA) ═══════════════ */
  const loadData = async () => {
    setLoading(true);
    try {
      const [mList, cList] = await Promise.all([
        api.get<Machine[]>("/api/machines?active_only=true").catch(() => []),
        api.get<CarryoverWork[]>("/api/carryovers?active_only=true").catch(() => []),
      ]);

      setMachines(mList || []);
      setCarryovers(cList || []);
    } catch (e) {
      console.error("Yuklashda xato:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const carryoverMap = useMemo(() => {
    const map = new Map<number, CarryoverWork[]>();
    carryovers.forEach((co) => {
      if (!map.has(co.machine_id)) {
        map.set(co.machine_id, []);
      }
      map.get(co.machine_id)!.push(co);
    });
    return map;
  }, [carryovers]);

  /* ═══════════════ SIKL, KUN VA SMENALARNI HISOBLASH ═══════════════ */
  const rows = useMemo<RowData[]>(() => {
    const q = search.trim().toLowerCase();

    return machines
      .filter((m) => m.status === "operation")
      .filter(
        (m) =>
          !q ||
          m.garage_number.toLowerCase().includes(q) ||
          m.model.toLowerCase().includes(q) ||
          m.manufacturer.toLowerCase().includes(q)
      )
      .map((m) => {
        // Barcha TXK hisobi backendda (hisoblagich bo'yicha): bu yerda faqat ko'rsatiladi
        const cycleMax = m.reglament_id && m.cycle_max ? m.cycle_max : null;
        const cycleProgress = cycleMax ? Number(((m.cycle_progress_hours ?? 0)).toFixed(1)) : Math.round(m.moto_hours);
        const cyclePercent = cycleMax ? Math.min(100, Math.round((cycleProgress / cycleMax) * 100)) : 0;

        // Keyingi TXK: birinchi xizmat ko'rsatilmagan hisoblagich nuqtasi (tur va soat juft)
        const nextTxkAt = m.next_txk_hours ?? Math.ceil((m.moto_hours || 1) / toInterval) * toInterval;
        const nextTxkType = m.next_txk_type || `TXK-${toInterval}`;
        // Rejaga yuboriladigan: bir nechta nuqta o'tkazib yuborilgan bo'lsa — ular ichidagi eng to'liq TXK
        const planTxkType = m.due_txk_type || nextTxkType;
        const planTxkAt = m.due_txk_hours ?? nextTxkAt;

        const remaining = Number((nextTxkAt - m.moto_hours).toFixed(1));
        const isOverdue = m.is_txk_overdue || (!m.next_txk_is_forecast && remaining <= 0);

        let days = 0;
        let shifts = 0;
        if (!isOverdue && remaining > 0) {
          shifts = Math.max(1, Math.ceil(remaining / HOURS_PER_SHIFT));
          days = Math.max(1, Math.ceil(remaining / HOURS_PER_DAY));
        }

        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const estDate = new Date(today);
        estDate.setDate(estDate.getDate() + days);

        const machineCarryovers = carryoverMap.get(m.id) || [];

        return {
          machine: m,
          cycleMax,
          cycleProgress,
          cyclePercent,
          nextTxkType,
          nextTxkAt,
          planTxkType,
          planTxkAt,
          remaining,
          isOverdue,
          days,
          shifts,
          estDate,
          carryovers: machineCarryovers,
        };
      })
      .filter((r) => {
        if (statusFilter === "overdue") return r.isOverdue;
        if (statusFilter === "near") return !r.isOverdue && r.days <= 7;
        if (statusFilter === "with_carryover") return r.carryovers.length > 0;
        return true;
      })
      .sort((a, b) => a.remaining - b.remaining);
  }, [machines, search, toInterval, statusFilter, carryoverMap]);

  const stats = useMemo(() => {
    const activeMachines = machines.filter((m) => m.status === "operation");
    let overdue = 0;
    let near = 0;
    let withCarryover = 0;

    activeMachines.forEach((m) => {
      const nextAt = m.next_txk_hours ?? Math.ceil((m.moto_hours || 1) / toInterval) * toInterval;
      const rem = nextAt - m.moto_hours;
      if (m.is_txk_overdue || (!m.next_txk_is_forecast && rem <= 0)) {
        overdue++;
      } else {
        const d = Math.ceil(rem / HOURS_PER_DAY);
        if (d <= 7) near++;
      }
      if ((carryoverMap.get(m.id) || []).length > 0) {
        withCarryover++;
      }
    });

    return { total: activeMachines.length, overdue, near, withCarryover };
  }, [machines, toInterval, carryoverMap]);

  const toggleSelect = (id: number) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const selectAll = () => {
    const allSelected = rows.length > 0 && rows.every((r) => selected.has(r.machine.id));
    setSelected(allSelected ? new Set() : new Set(rows.map((r) => r.machine.id)));
  };

  const selectAllOverdue = () => {
    const overdueIds = rows.filter((r) => r.isOverdue).map((r) => r.machine.id);
    if (overdueIds.length === 0) {
      return showNotice("warning", tr("Kechikkanlar yo'q", "Нет просроченных"), tr("Hozirda muddati o'tgan samosvallar mavjud emas.", "На данный момент нет техники с просроченным ТО."));
    }
    setSelected(new Set(overdueIds));
    showNotice("success", tr("Tanlandi!", "Выбрано!"), tr(`${overdueIds.length} ta muddati o'tgan texnika belgilandi. Sanani tanlab reja tuzing.`, `Выбрано ${overdueIds.length} ед. просроченной техники.`));
  };

  const selectAllWithCarryovers = () => {
    const ids = rows.filter((r) => r.carryovers.length > 0).map((r) => r.machine.id);
    if (ids.length === 0) {
      return showNotice("warning", tr("Qarzi borlar yo'q", "Нет техники с долгами"), tr("O'tgan TXK dan qolgan qarzi bor texnikalar topilmadi.", "Техника с невыполненными работами не найдена."));
    }
    setSelected(new Set(ids));
    showNotice("success", tr("Tanlandi!", "Выбрано!"), tr(`${ids.length} ta qarzi bor texnika belgilandi.`, `Выбрано ${ids.length} ед. техники с долгами по ТО.`));
  };

  /* ═══════════════ TXK GA YUBORISH (ALERT O'RNIGA MODAL BILAN) ═══════════════ */
  const handleSend = async () => {
    if (selected.size === 0) {
      return showNotice("warning", tr("Texnika tanlanmadi", "Техника не выбрана"), tr("Reja tuzish uchun kamida bitta avtosamosvalni belgilang.", "Для формирования плана выберите хотя бы один автосамосвал."));
    }
    if (!serviceDate) {
      return showNotice("warning", tr("Sana tanlanmadi", "Дата не выбрана"), tr("Iltimos, TXK o'tkaziladigan sanani tanlang.", "Пожалуйста, выберите дату проведения ТО."));
    }

    setSending(true);
    try {
      const dateStr = `${serviceDate.getFullYear()}-${String(serviceDate.getMonth() + 1).padStart(2, "0")}-${String(serviceDate.getDate()).padStart(2, "0")}`;
      const chosen = rows.filter((r) => selected.has(r.machine.id));
      let carryoversIncludedCount = 0;

      const items = chosen.map((row) => {
        const cCount = row.carryovers.length;
        carryoversIncludedCount += cCount;
        return {
          machine_id: row.machine.id,
          txk_type: row.planTxkType,
          notes: `Monitoring: ${row.machine.moto_hours} m/ch · ${row.planTxkType} @ ${row.planTxkAt}${cCount > 0 ? ` · [Qarz ishlari: ${cCount} ta]` : ""}`,
        };
      });

      // Bitta so'rov: barcha rejalar yaratiladi VA tasdiqlanadi — yoki birortasi ham (xato bo'lsa hech narsa o'zgarmaydi)
      await api.post("/api/maintenance-plans/bulk", {
        plan_date: dateStr,
        shift_type: serviceShift,
        confirm: true,
        items,
      });

      showNotice(
        "success",
        tr("Muvaffaqiyatli rejalashtirildi!", "Успешно запланировано!"),
        tr(
          `${chosen.length} ta texnika TXK rejasiga yuborildi.` +
          (carryoversIncludedCount > 0 ? ` Ulardagi ${carryoversIncludedCount} ta qoldirilgan ish ham rejaga qo'shildi.` : ""),
          `${chosen.length} ед. техники направлены в план ТО.` +
          (carryoversIncludedCount > 0 ? ` Также в план добавлено ${carryoversIncludedCount} перенесённых работ.` : "")
        )
      );
      setSelected(new Set());
      await loadData();
    } catch (e: any) {
      showNotice(
        "error",
        tr("Rejaga yuborib bo'lmadi", "Ошибка отправки в план"),
        (e?.message || tr("Xatolik yuz berdi", "Произошла ошибка")) +
          tr(" Hech bir texnika yuborilmadi — xatoni tuzatib qayta urinib ko'ring.", " Ни одна единица не отправлена — исправьте ошибку и повторите.")
      );
    } finally {
      setSending(false);
    }
  };

  if (loading && machines.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-9 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
          {tr("Monitoring ma'lumotlari yuklanmoqda...", "Загрузка данных мониторинга...")}
        </span>
      </div>
    );
  }

  return (
    <div className="max-w-[1700px] mx-auto space-y-3.5 text-xs pb-16 p-2 sm:p-4">

      {/* 1. HEADER */}
      <div className="p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm rounded-xl flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="size-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shrink-0 shadow-sm">
            <GaugeIcon className="size-5 text-blue-400 dark:text-white" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-white">{t("mon_title")}</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {t("mon_sub")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            disabled={loading}
            className="h-9 px-3 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 font-bold"
          >
            <RefreshCwIcon className={cn("size-3.5 mr-1.5", loading && "animate-spin")} /> {t("refresh")}
          </Button>

          {/* Qarzli texnikalarni tezkor tanlash */}
          {stats.withCarryover > 0 && (
            <Button
              onClick={selectAllWithCarryovers}
              size="sm"
              className="h-9 px-3 text-xs bg-amber-600 hover:bg-amber-700 text-white font-bold shadow-sm flex items-center gap-1.5"
            >
              <HistoryIcon className="size-3.5" /> {tr(`Qarzli texnikalarni tanlash (${stats.withCarryover})`, `Выбрать с долгами (${stats.withCarryover})`)}
            </Button>
          )}

          {/* Shoshilinch kechikkanlarni tanlash */}
          {stats.overdue > 0 && (
            <Button
              onClick={selectAllOverdue}
              size="sm"
              className="h-9 px-3 text-xs bg-rose-600 hover:bg-rose-700 text-white font-bold shadow-sm flex items-center gap-1.5"
            >
              <SparklesIcon className="size-3.5" /> {tr(`Kechikkanlarni tanlash (${stats.overdue})`, `Выбрать просроченные (${stats.overdue})`)}
            </Button>
          )}
        </div>
      </div>

      {/* 2. TOOLBAR: INTERAKTIV STATUS TABS VA AMALLAR */}
      <div className="p-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm rounded-xl flex flex-col lg:flex-row items-center justify-between gap-3">
        
        {/* BOSILADIGAN TABS (Liniyada / Kechikkan / 7 kun ichida / Qarzi borlar) */}
        <div className="flex items-center gap-1.5 bg-slate-100 dark:bg-slate-800 p-1 rounded-lg text-xs font-semibold border border-slate-200 dark:border-slate-700 flex-wrap">
          <button
            type="button"
            onClick={() => setStatusFilter("all")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "all"
                ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-xs"
                : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
            )}
          >
            <span>{t("mon_stat_in_line")}:</span>
            <span className="font-mono">{stats.total}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("overdue")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "overdue"
                ? "bg-rose-600 text-white shadow-xs"
                : stats.overdue > 0 
                ? "bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300 border border-rose-200 dark:border-rose-800" 
                : "text-slate-500"
            )}
          >
            <span>{t("mon_stat_overdue")}:</span>
            <span className="font-mono">{stats.overdue}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("near")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "near"
                ? "bg-blue-600 text-white shadow-xs"
                : "text-blue-700 dark:text-blue-400 bg-blue-50/70 dark:bg-blue-950/40 border border-blue-200/60 dark:border-blue-800/60 hover:bg-blue-100"
            )}
          >
            <span>{t("mon_stat_within_7d")}:</span>
            <span className="font-mono">{stats.near}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("with_carryover")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "with_carryover"
                ? "bg-amber-600 text-white shadow-xs"
                : stats.withCarryover > 0
                ? "bg-amber-50 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-800 hover:bg-amber-100"
                : "text-slate-500"
            )}
          >
            <ClipboardList className="w-3.5 h-3.5 shrink-0" />
            <span>{tr("TXKda qolib ketgan ishi bor:", "С долгами по ТО:")}</span>
            <span className="font-mono">{stats.withCarryover}</span>
          </button>
        </div>

        {/* Qidiruv va TXK rejasiga yuborish */}
        <div className="flex items-center gap-2.5 flex-wrap w-full lg:w-auto justify-end">
          <div className="relative w-full sm:w-60">
            <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t("mon_search_ph")}
              className="pl-8 h-8.5 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="flex items-center gap-1.5 bg-slate-50 dark:bg-slate-800 p-0.5 rounded-lg border border-slate-200 dark:border-slate-700">
            <div className="w-34">
              <DatePicker
                date={serviceDate}
                setDate={setServiceDate}
                className="h-7.5 text-xs bg-transparent border-0 font-bold"
              />
            </div>
          </div>

          <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-800 p-0.5 rounded-lg border border-slate-200 dark:border-slate-700">
            <button
              type="button"
              onClick={() => setServiceShift("day")}
              className={cn(
                "px-2.5 py-1 rounded-md font-bold text-[11px] flex items-center gap-1 transition-all",
                serviceShift === "day" ? "bg-amber-500 text-white shadow-xs" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <SunIcon className="size-3" /> {t("day_shift")}
            </button>
            <button
              type="button"
              onClick={() => setServiceShift("night")}
              className={cn(
                "px-2.5 py-1 rounded-md font-bold text-[11px] flex items-center gap-1 transition-all",
                serviceShift === "night" ? "bg-indigo-600 text-white shadow-xs" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <MoonIcon className="size-3" /> {t("night_shift")}
            </button>
          </div>

          <Button
            onClick={handleSend}
            disabled={selected.size === 0 || !serviceDate || sending}
            className="bg-blue-600 hover:bg-blue-700 text-white h-8.5 px-3.5 text-xs font-bold rounded-lg shadow-sm flex items-center gap-1.5 disabled:opacity-50"
          >
            {sending ? <Loader2 className="size-3.5 animate-spin" /> : <SendIcon className="size-3.5" />}
            {selected.size > 0 ? `${t("mon_btn_send")} (${selected.size})` : t("mon_btn_select_tech")}
          </Button>
        </div>
      </div>

      {/* 3. ASOSIY JADVAL */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
            <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 font-bold uppercase tracking-wider text-[11px]">
              <tr>
                <th className="py-3 px-3 w-10 text-center">
                  <Checkbox
                    checked={rows.length > 0 && rows.every((r) => selected.has(r.machine.id))}
                    onCheckedChange={selectAll}
                    className="size-4"
                  />
                </th>
                
                <th className="py-3 px-3 w-28">{t("col_garage_num")}</th>
                <th className="py-3 px-3 min-w-[140px]">{t("col_machine_model")}</th>

                <th className="py-3 px-3 text-center min-w-[130px] border-l border-slate-100 dark:border-slate-800">
                  {t("mon_col_last_update")}
                </th>

                <th className="py-3 px-3 text-center min-w-[130px] border-l border-slate-100 dark:border-slate-800">
                  {t("mon_col_last_entry")}
                </th>

                <th className="py-3 px-3 text-center min-w-[130px] border-l border-slate-100 dark:border-slate-800">
                  {t("mon_col_last_exit")}
                </th>

                <th className="py-3 px-3 text-center min-w-[130px] border-l border-slate-100 dark:border-slate-800 bg-blue-50/20 dark:bg-blue-950/30 text-blue-900 dark:text-blue-300">
                  {t("mon_col_last_type")}
                </th>

                <th className="py-3 px-4 min-w-[200px] bg-indigo-50/50 dark:bg-indigo-950/40 text-indigo-950 dark:text-indigo-200 border-l border-indigo-100 dark:border-slate-800">
                  {t("mon_col_cycle_pos")}
                </th>

                <th className="py-3 px-3 text-center min-w-[130px] border-l border-slate-100 dark:border-slate-800">
                  {t("mon_col_next_type")}
                </th>

                <th className="py-3 px-3 text-center min-w-[150px] bg-amber-50/30 dark:bg-amber-950/30 text-amber-950 dark:text-amber-200 border-l border-amber-100 dark:border-slate-800">
                  {t("mon_col_rem_hours")}
                </th>

                <th className="py-3 px-3 text-center min-w-[140px] bg-blue-50/40 dark:bg-blue-950/30 text-blue-950 dark:text-blue-200 border-l border-blue-100 dark:border-slate-800">
                  {t("mon_col_est_date")}
                </th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {rows.length === 0 ? (
                <tr>
                  <td colSpan={11} className="py-16 text-center text-slate-400">
                    <TruckIcon className="size-10 mx-auto mb-2 opacity-30" />
                    {statusFilter === "overdue" && tr("Ayni paytda muddati o'tgan texnikalar yo'q", "Нет просроченной техники")}
                    {statusFilter === "near" && tr("Yaqin 7 kun ichida TXK ga kiradigan texnikalar topilmadi", "В течение 7 дней плановое ТО не ожидается")}
                    {statusFilter === "with_carryover" && tr("O'tgan TXK dan qarz ishi bor texnikalar topilmadi", "Техника с долгами по предыдущему ТО не найдена")}
                    {statusFilter === "all" && t("mon_no_active_tech")}
                  </td>
                </tr>
              ) : (
                rows.map((row) => {
                  const m = row.machine;
                  const isSelected = selected.has(m.id);
                  const hasCarryover = row.carryovers.length > 0;

                  return (
                    <tr
                      key={m.id}
                      onClick={() => toggleSelect(m.id)}
                      className={cn(
                        "hover:bg-blue-50/30 dark:hover:bg-slate-800/50 transition-colors cursor-pointer",
                        isSelected && "bg-blue-50/60 dark:bg-blue-950/40 font-medium",
                        row.isOverdue && !isSelected && "bg-rose-50/20 dark:bg-rose-950/20"
                      )}
                    >
                      <td className="py-3 px-3 text-center" onClick={(e) => e.stopPropagation()}>
                        <Checkbox
                          checked={isSelected}
                          onCheckedChange={() => toggleSelect(m.id)}
                          className="size-4"
                        />
                      </td>

                      {/* 1. Garaj № + QARZ ISHLAR BADGE */}
                      <td className="py-3 px-3">
                        <Badge className="font-mono bg-slate-900 text-white font-bold text-xs px-2.5 py-0.5 rounded shadow-xs">
                          #{m.garage_number}
                        </Badge>
                        
                        {/* ✅ QARZI BORLIGI HAQIDA ANIQ NISHON (IKKI TILLI) */}
                        {hasCarryover && (
                          <div className="mt-1">
                            <span 
                              className="inline-flex items-center gap-1 text-[9px] font-bold text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.2 rounded"
                              title={`${row.carryovers.length} ta ish keyingi TXK ga qarz bo'lib qolgan`}
                            >
                              <HistoryIcon className="size-2.5" />
                              <span>{row.carryovers.length} {tr("ta qarz ish", "долг. работ")}</span>
                            </span>
                          </div>
                        )}
                      </td>

                      {/* Markasi / Modeli */}
                      <td className="py-3 px-3 font-bold text-slate-800 dark:text-slate-200">
                        {m.model}
                        <span className="block text-[10.5px] font-normal text-slate-500">{m.manufacturer}</span>
                      </td>

                      {/* 2. Oxirgi yangilanish */}
                      <td className="py-3 px-3 text-center border-l border-slate-100 dark:border-slate-800 font-mono text-[11px] text-slate-600 dark:text-slate-400">
                        {formatDateTimeDMY(m.moto_hours_updated_at)}
                      </td>

                      {/* 3. Oxirgi TXK kirish */}
                      <td className="py-3 px-3 text-center border-l border-slate-100 dark:border-slate-800 font-mono text-[11px] text-slate-600 dark:text-slate-400">
                        {formatDateTimeDMY(m.last_txk_entry_at || m.last_txk_date)}
                      </td>

                      {/* 4. Oxirgi TXK chiqish */}
                      <td className="py-3 px-3 text-center border-l border-slate-100 dark:border-slate-800 font-mono text-[11px] text-slate-600 dark:text-slate-400">
                        {formatDateTimeDMY(m.last_txk_exit_at)}
                      </td>

                      {/* 5. Oxirgi TXK turi (Tarixga link) */}
                      <td className="py-3 px-3 text-center border-l border-slate-100 dark:border-slate-800 bg-blue-50/10 dark:bg-blue-950/10" onClick={(e) => e.stopPropagation()}>
                        {m.last_txk_type ? (
                          <Link
                            href={`/texnikatarixi?machine_id=${m.id}`}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-white dark:bg-slate-800 border border-blue-200 dark:border-blue-800 text-blue-700 dark:text-blue-300 hover:bg-blue-600 hover:text-white dark:hover:bg-blue-600 transition-all shadow-xs group/btn"
                          >
                            <HistoryIcon className="size-3.5 text-blue-500 group-hover/btn:text-white" />
                            <span className="font-bold font-mono text-[11px]">{m.last_txk_type}</span>
                            <ArrowUpRightIcon className="size-3 opacity-60 group-hover/btn:opacity-100" />
                          </Link>
                        ) : (
                          <span className="text-slate-400 italic text-[11px]">—</span>
                        )}
                      </td>

                      {/* 6. Sikldagi O'rni */}
                      <td className="py-3 px-4 bg-indigo-50/20 dark:bg-indigo-950/20 border-l border-indigo-100 dark:border-slate-800">
                        {row.cycleMax ? (
                          <div className="space-y-1">
                            <div className="flex items-center justify-between text-xs font-mono font-bold">
                              <span className="text-indigo-950 dark:text-indigo-200">
                                {row.cycleProgress.toLocaleString()}{" "}
                                <span className="text-slate-400 font-normal">m/ch</span>
                              </span>
                              <span className="text-slate-600 dark:text-slate-400 font-bold text-[11px]">
                                / {row.cycleMax.toLocaleString()} m/ch
                              </span>
                            </div>

                            <div className="w-full bg-slate-200/80 dark:bg-slate-700 rounded-full h-1.5 overflow-hidden">
                              <div
                                className={cn(
                                  "h-full rounded-full transition-all duration-300",
                                  row.cyclePercent >= 95
                                    ? "bg-rose-500"
                                    : row.cyclePercent >= 75
                                    ? "bg-amber-500"
                                    : "bg-indigo-600 dark:bg-indigo-500"
                                )}
                                style={{ width: `${row.cyclePercent}%` }}
                              />
                            </div>

                            <div className="flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400">
                              <span>{t("mon_cycle_lbl")}: {row.cyclePercent}%</span>
                              {row.cyclePercent >= 95 && (
                                <span className="text-rose-600 dark:text-rose-400 font-bold">{t("mon_cycle_end_warn")}</span>
                              )}
                            </div>
                          </div>
                        ) : (
                          <Badge
                            variant="outline"
                            className="text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950 border-amber-200 dark:border-amber-800 text-[10px] font-bold"
                          >
                            {t("mon_no_reglament")}
                          </Badge>
                        )}
                      </td>

                      {/* 7. Keyingi TXK turi */}
                      <td className="py-3 px-3 text-center border-l border-slate-100 dark:border-slate-800">
                        <div className="flex flex-col items-center gap-0.5">
                          <Badge className={cn(
                            "font-bold px-2 py-0.5 rounded text-xs border",
                            row.isOverdue
                              ? "bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800"
                              : "bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800"
                          )}>
                            {row.nextTxkType}
                          </Badge>
                          <span className="text-[10px] font-mono text-slate-400">
                            {row.nextTxkAt.toLocaleString()} m/ch{m.next_txk_is_forecast ? ` · ${tr("taxmin", "прогноз")}` : ""}
                          </span>
                          {(row.planTxkType !== row.nextTxkType || row.planTxkAt !== row.nextTxkAt) && (
                            <span
                              className="text-[10px] font-bold text-rose-700 dark:text-rose-300 whitespace-nowrap"
                              title={tr(
                                "Bir nechta TXK o'tkazib yuborilgan: rejaga ular ichidagi eng to'liq TXK yuboriladi",
                                "Пропущено несколько ТО: в план отправляется наиболее полное из них"
                              )}
                            >
                              {tr("Rejaga", "В план")}: {row.planTxkType} ({row.planTxkAt.toLocaleString()})
                            </span>
                          )}
                        </div>
                      </td>

                      {/* 8. Qolgan moto-soat */}
                      <td className="py-3 px-3 text-center bg-amber-50/20 dark:bg-amber-950/15 border-l border-amber-100 dark:border-slate-800">
                        {row.isOverdue ? (
                          <div className="inline-flex flex-col items-center">
                            <span className="bg-rose-600 text-white font-bold text-[10px] px-2 py-0.5 rounded animate-pulse">
                              {t("mon_overdue_badge")}
                            </span>
                            <span className="text-[11px] font-mono font-bold text-rose-700 dark:text-rose-400 mt-0.5">
                              {Math.abs(row.remaining)} {t("mon_overdue_passed")}
                            </span>
                          </div>
                        ) : (
                          <div className="flex flex-col items-center">
                            <span className="font-mono font-bold text-slate-900 dark:text-white text-xs">
                              {row.remaining}{" "}
                              <span className="text-[10px] text-slate-400 font-normal">m/ch</span>
                            </span>
                            <span
                              className={cn(
                                "text-[10px] font-bold px-1.5 py-0.2 rounded border mt-0.5",
                                row.days <= 1
                                  ? "bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800"
                                  : row.days <= 3
                                  ? "bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800"
                                  : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700"
                              )}
                            >
                              ~{row.days} {t("mon_in_days")} ({row.shifts} {t("mon_shifts_lbl")})
                            </span>
                          </div>
                        )}
                      </td>

                      {/* 9. Taxminiy sana */}
                      <td className="py-3 px-3 text-center bg-blue-50/20 dark:bg-blue-950/15 border-l border-blue-100 dark:border-slate-800">
                        <div className="flex flex-col items-center">
                          <span
                            className={cn(
                              "font-mono font-bold text-xs",
                              row.isOverdue ? "text-rose-700 dark:text-rose-400 font-black" : "text-blue-900 dark:text-blue-300"
                            )}
                          >
                            {row.isOverdue ? t("mon_today_urgent") : formatDateDMY(row.estDate)}
                          </span>
                          <span className="text-[10px] text-slate-500 dark:text-slate-400 flex items-center gap-1 mt-0.5">
                            <ClockIcon className="size-3 text-slate-400" />
                            {row.isOverdue ? t("mon_delayed") : `${row.days} ${t("mon_days_later")}`}
                          </span>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* 4. PASTKI MA'LUMOT */}
      <div className="flex items-start gap-2.5 p-3.5 bg-blue-50/60 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-900 rounded-xl text-[11px] text-blue-900 dark:text-blue-200 shadow-xs">
        <InfoIcon className="size-4 shrink-0 mt-0.5 text-blue-600 dark:text-blue-400" />
        <p className="leading-relaxed">
          <strong>{t("mon_footer_guide_title")}</strong> {t("mon_footer_guide_text")}
        </p>
      </div>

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