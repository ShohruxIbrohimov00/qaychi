"use client";

import { useEffect, useState, useMemo, useCallback } from "react";
import {
  TrendingUp, CheckCircle2, Clock, Truck, Users, FileText,
  Calendar, Loader2, WrenchIcon, ShieldCheckIcon,
  AlertTriangleIcon, RefreshCwIcon, ActivityIcon, AwardIcon,
  GaugeIcon, LayersIcon, AlertOctagonIcon,
  ShieldAlertIcon, HistoryIcon, CheckCheckIcon, XCircleIcon,
  SearchIcon
} from "lucide-react";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { daysAgoISO } from "@/lib/utils";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
interface BrigadeResult {
  brigade_id: number;
  brigade_name: string;
  today_norm_hours: number;
  month_norm_hours: number;
  orders_total: number;
  orders_accepted: number;
}

interface ShiftResult {
  shift_id: number;
  shift_date: string;
  shift_type: "day" | "night";
  brigade_name?: string | null;
  status: "open" | "closed";
  orders_total: number;
  orders_accepted: number;
  orders_not_performed: number;
  norm_hours: number;
}

interface WorkerTaskStat {
  worker_id: number;
  worker_name: string;
  tabel_number: string;
  assigned: number;
  in_progress: number;
  in_review: number;
  accepted: number;
  rejected: number;
  skipped: number;
  norm_hours: number;
}

interface DashboardStatsOut {
  as_of: string;
  today_txk_machines_count: number;
  in_txk_machines_count: number;
  overdue_txk_machines_count: number;
  current_shift_machines_count: number;
  machines_in_repair: number;
  orders_total: number;
  orders_accepted: number;
  orders_in_progress: number;
  orders_in_review: number;
  orders_pending: number;
  orders_rejected: number;
  orders_skipped: number;
  rejections_30d?: number;
  carryovers_open?: number;
  orders_overdue: number;
  daily_norm_hours: number;
  monthly_norm_hours: number;
  brigades: BrigadeResult[];
  shifts: ShiftResult[];
  workers: WorkerTaskStat[];
}

interface WorkOrder {
  id: number;
  order_number: string;
  work_date: string;
  shift_type: "day" | "night";
  txk_type: string;
  machine_id: number;
  garage_number: string;
  machine_model?: string | null;
  worker_id?: number | null;
  worker_name?: string | null;
  work_name: string;
  status: string;
  norm_hours: number;
  rejection_reason?: string | null;
  comment?: string | null;
  is_carryover?: boolean;
}

interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  status: "operation" | "waiting_txk" | "in_txk" | "repair" | "inactive";
  moto_hours: number;
  last_txk_type?: string | null;
  next_txk_hours?: number | null;
  is_txk_overdue?: boolean;
}

interface CarryoverWork {
  id: number;
  machine_id: number;
  origin_txk_type: string;
  work_name: string;
  status: string;
  times_carried: number;
  reason?: string | null;
}

export default function DashboardPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState<DashboardStatsOut | null>(null);
  const [orders, setOrders] = useState<WorkOrder[]>([]);
  const [machines, setMachines] = useState<Machine[]>([]);
  const [carryovers, setCarryovers] = useState<CarryoverWork[]>([]);

  // Tahlil filtri
  const [defectFilter, setDefectFilter] = useState<"all" | "rejected" | "skipped" | "carryover">("all");
  const [searchDefect, setSearchDefect] = useState("");

  /* ═══════════════ MA'LUMOTLARNI YUKLASH ═══════════════ */
  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [statsRes, woRes, machRes, coRes] = await Promise.all([
        api.get<DashboardStatsOut>("/api/reports/dashboard").catch(() => null),
        // Faqat oxirgi 90 kun: vaqt o'tishi bilan ro'yxat juda kattalashib, sahifa sekinlashmasligi uchun
        api.get<WorkOrder[]>(`/api/work-orders?date_from=${daysAgoISO(90)}`).catch(() => []),
        api.get<Machine[]>("/api/machines?active_only=true").catch(() => []),
        api.get<CarryoverWork[]>("/api/carryovers?active_only=true").catch(() => []),
      ]);

      setStats(statsRes);
      setOrders(woRes || []);
      setMachines(machRes || []);
      setCarryovers(coRes || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  /* ═══════════════ PARK TAHLILI ═══════════════ */
  const fleetBreakdown = useMemo(() => {
    const total = machines.length;
    const inOp = machines.filter((m) => m.status === "operation").length;
    const inTxk = machines.filter((m) => m.status === "in_txk").length;
    const waiting = machines.filter((m) => m.status === "waiting_txk").length;
    const repair = machines.filter((m) => m.status === "repair").length;

    const overdueList = machines.filter((m) => m.is_txk_overdue || (m.next_txk_hours && m.moto_hours >= m.next_txk_hours));

    return { total, inOp, inTxk, waiting, repair, overdueList };
  }, [machines]);

  /* ═══════════════ ACHCHIQ HAQIQAT: BRAK VA KAMCHILIKLAR ═══════════════ */
  // Qoldirilgan ishlar (qarz) — jadvalda ko'rsatish uchun topshiriq ko'rinishiga keltiriladi
  const carryoverRows = useMemo<WorkOrder[]>(() => {
    const garageById = new Map(machines.map((m) => [m.id, m.garage_number]));
    return carryovers.map((co) => ({
      id: -co.id,
      order_number: `C${co.id}`,
      work_date: "",
      shift_type: "day",
      txk_type: co.origin_txk_type,
      machine_id: co.machine_id,
      garage_number: garageById.get(co.machine_id) || String(co.machine_id),
      work_name: co.work_name,
      status: "carryover",
      norm_hours: 0,
      worker_name: co.times_carried > 0
        ? tr(`${co.times_carried + 1}-marta o'tkazildi`, `перенос ${co.times_carried + 1}-й раз`)
        : null,
      rejection_reason: co.reason,
    }));
  }, [carryovers, machines, locale]);

  const rejectedList = useMemo(() => orders.filter((o) => o.status === "rejected"), [orders]);
  const skippedList = useMemo(() => orders.filter((o) => o.status === "skipped"), [orders]);

  const defectiveOrders = useMemo(() => {
    let list: WorkOrder[];
    if (defectFilter === "rejected") list = rejectedList;
    else if (defectFilter === "skipped") list = skippedList;
    else if (defectFilter === "carryover") list = carryoverRows;
    else list = [...rejectedList, ...skippedList, ...carryoverRows];

    if (searchDefect.trim()) {
      const q = searchDefect.toLowerCase();
      list = list.filter((o) =>
        o.work_name.toLowerCase().includes(q) ||
        o.garage_number.toLowerCase().includes(q) ||
        (o.worker_name && o.worker_name.toLowerCase().includes(q)) ||
        (o.rejection_reason && o.rejection_reason.toLowerCase().includes(q)) ||
        (o.comment && o.comment.toLowerCase().includes(q))
      );
    }

    return list.slice(0, 15);
  }, [rejectedList, skippedList, carryoverRows, defectFilter, searchDefect]);

  // Sifat ko'rsatkichi (Qabul qilingan ishlar / Jami topshiriqlar)
  const qualityRate = useMemo(() => {
    const total = stats?.orders_total || orders.length;
    if (total === 0) return 100;
    const accepted = stats?.orders_accepted || orders.filter((o) => o.status === "accepted").length;
    return Math.round((accepted / total) * 100);
  }, [stats, orders]);

  // Eng faol va sifatli chilangarlar
  const topWorkers = useMemo(() => {
    if (!stats?.workers) return [];
    return [...stats.workers]
      .sort((a, b) => b.norm_hours - a.norm_hours || b.accepted - a.accepted)
      .slice(0, 7);
  }, [stats]);

  if (loading && !stats && machines.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-9 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
          {tr("Uchastka operativ ma'lumotlari yuklanmoqda...", "Загрузка оперативных данных участка...")}
        </span>
      </div>
    );
  }

  return (
    <div className="max-w-[1700px] mx-auto space-y-4 text-xs pb-16 p-2 sm:p-4">
      
      {/* 1. YUQORI HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 sm:p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="size-11 rounded-xl bg-slate-900 dark:bg-blue-600 flex items-center justify-center text-white shadow-md shrink-0">
            <ActivityIcon className="size-5" />
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-black text-slate-900 dark:text-white leading-tight">
              {t("dash_welcome")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {t("dash_subtitle")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 self-end md:self-center flex-wrap">
          <Badge variant="outline" className="bg-slate-50 dark:bg-slate-800 text-slate-800 dark:text-slate-200 border-slate-300 dark:border-slate-700 px-3 py-1.5 font-mono text-xs font-bold shadow-2xs">
            <Calendar className="size-3.5 mr-1.5 text-blue-600 dark:text-blue-400 inline" />
            {new Intl.DateTimeFormat(locale === "ru" ? "ru-RU" : "uz-UZ", { day: "2-digit", month: "2-digit", year: "numeric" }).format(new Date())}
          </Badge>

          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            className="h-9 px-3 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 font-bold"
          >
            <RefreshCwIcon className={cn("size-3.5 mr-1.5", loading && "animate-spin")} /> {t("btn_refresh")}
          </Button>
        </div>
      </div>

      {/* 2. OPERATIV OGOHLANTIRISHLAR (4 TA ACHCHIQ RAQAM) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        
        {/* 1. Kechikkan texnikalar */}
        <Card className="p-4 bg-rose-50/70 dark:bg-rose-950/40 border-rose-200 dark:border-rose-900 shadow-xs rounded-2xl flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-rose-700 dark:text-rose-400 flex items-center gap-1.5">
                <AlertOctagonIcon className="size-3.5" /> {t("dash_card_overdue_title")}
              </span>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-2xl font-black font-mono text-rose-700 dark:text-rose-300">
                  {stats?.overdue_txk_machines_count ?? fleetBreakdown.overdueList.length}
                </span>
                <span className="text-xs text-rose-600 dark:text-rose-400 font-bold">
                  {tr("ta samosval", "ед. техники")}
                </span>
              </div>
            </div>
            <div className="size-10 rounded-xl bg-rose-100 dark:bg-rose-900/60 text-rose-600 dark:text-rose-400 flex items-center justify-center border border-rose-300 dark:border-rose-800">
              <Clock className="size-5" />
            </div>
          </div>
          <p className="text-[11px] text-rose-800 dark:text-rose-300 mt-2.5 pt-2 border-t border-rose-200 dark:border-rose-900/60 leading-tight">
            {t("dash_card_overdue_sub")}
          </p>
        </Card>

        {/* 2. Qarz bo'lgan ishlar (Carryovers) */}
        <Card className="p-4 bg-amber-50/70 dark:bg-amber-950/40 border-amber-200 dark:border-amber-900 shadow-xs rounded-2xl flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-amber-800 dark:text-amber-400 flex items-center gap-1.5">
                <HistoryIcon className="size-3.5" /> {t("dash_card_carryover_title")}
              </span>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-2xl font-black font-mono text-amber-900 dark:text-amber-300">
                  {stats?.carryovers_open ?? carryovers.length}
                </span>
                <span className="text-xs text-amber-700 dark:text-amber-400 font-bold">
                  {tr("ta topshiriq", "заданий")}
                </span>
              </div>
            </div>
            <div className="size-10 rounded-xl bg-amber-100 dark:bg-amber-900/60 text-amber-700 dark:text-amber-400 flex items-center justify-center border border-amber-300 dark:border-amber-800">
              <LayersIcon className="size-5" />
            </div>
          </div>
          <p className="text-[11px] text-amber-800 dark:text-amber-300 mt-2.5 pt-2 border-t border-amber-200 dark:border-amber-900/60 leading-tight">
            {t("dash_card_carryover_sub")}
          </p>
        </Card>

        {/* 3. Rad etilgan (Brak) ishlar */}
        <Card className="p-4 bg-purple-50/70 dark:bg-purple-950/40 border-purple-200 dark:border-purple-900 shadow-xs rounded-2xl flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-purple-800 dark:text-purple-400 flex items-center gap-1.5">
                <ShieldAlertIcon className="size-3.5" /> {t("dash_card_rejected_title")}
              </span>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-2xl font-black font-mono text-purple-900 dark:text-purple-300">
                  {stats?.orders_rejected ?? 0}
                </span>
                <span className="text-xs text-purple-700 dark:text-purple-400 font-bold">
                  {tr("ta qayta ishlanmoqda", "на переделке")}
                </span>
              </div>
              <div className="text-[11px] text-purple-700 dark:text-purple-400 font-semibold mt-0.5">
                {tr("30 kunda jami qaytarishlar", "Всего возвратов за 30 дней")}: <span className="font-mono font-black">{stats?.rejections_30d ?? 0}</span>
              </div>
            </div>
            <div className="size-10 rounded-xl bg-purple-100 dark:bg-purple-900/60 text-purple-700 dark:text-purple-400 flex items-center justify-center border border-purple-300 dark:border-purple-800">
              <XCircleIcon className="size-5" />
            </div>
          </div>
          <p className="text-[11px] text-purple-800 dark:text-purple-300 mt-2.5 pt-2 border-t border-purple-200 dark:border-purple-900/60 leading-tight">
            {t("dash_card_rejected_sub")}
          </p>
        </Card>

        {/* 4. Sifat va muvaffaqiyat indeksi */}
        <Card className="p-4 bg-emerald-50/70 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-900 shadow-xs rounded-2xl flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10.5px] font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-400 flex items-center gap-1.5">
                <CheckCheckIcon className="size-3.5" /> {t("dash_card_quality_title")}
              </span>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-2xl font-black font-mono text-emerald-900 dark:text-emerald-300">
                  {qualityRate}%
                </span>
                <span className="text-xs text-emerald-700 dark:text-emerald-400 font-bold">
                  {t("dash_quality_good")}
                </span>
              </div>
            </div>
            <div className="size-10 rounded-xl bg-emerald-100 dark:bg-emerald-900/60 text-emerald-700 dark:text-emerald-400 flex items-center justify-center border border-emerald-300 dark:border-emerald-800">
              <ShieldCheckIcon className="size-5" />
            </div>
          </div>
          <p className="text-[11px] text-emerald-800 dark:text-emerald-300 mt-2.5 pt-2 border-t border-emerald-200 dark:border-emerald-900/60 leading-tight">
            {t("dash_card_quality_sub")}
          </p>
        </Card>

      </div>

      {/* 3. OPERATIV ISHLAB CHIQARISH METRIKALARI */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
        <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider block">{t("kpi_in_txk")}</span>
          <div className="text-2xl font-black font-mono text-blue-600 dark:text-blue-400 mt-0.5">
            {stats?.in_txk_machines_count ?? fleetBreakdown.inTxk}
            <span className="text-xs text-slate-400 font-normal ml-1">/ {fleetBreakdown.total}</span>
          </div>
        </Card>

        <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider block">{t("kpi_accepted_orders")}</span>
          <div className="text-2xl font-black font-mono text-emerald-600 dark:text-emerald-400 mt-0.5">
            {stats?.orders_accepted ?? 0}
            <span className="text-xs text-slate-400 font-normal ml-1">/ {stats?.orders_total ?? orders.length}</span>
          </div>
        </Card>

        <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider block">{t("kpi_daily_norm")}</span>
          <div className="text-2xl font-black font-mono text-indigo-600 dark:text-indigo-400 mt-0.5">
            +{stats?.daily_norm_hours ?? 0}
            <span className="text-xs text-slate-500 font-normal ml-1">{t("unit_hours")}</span>
          </div>
        </Card>

        <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider block">{t("kpi_monthly_norm")}</span>
          <div className="text-2xl font-black font-mono text-purple-600 dark:text-purple-400 mt-0.5">
            +{stats?.monthly_norm_hours ?? 0}
            <span className="text-xs text-slate-500 font-normal ml-1">{t("unit_hours")}</span>
          </div>
        </Card>
      </div>

      {/* 4. ASOSIY TAHLIL: ACHCHIQ HAQIQAT JADVALI (MUAMMOLAR, BRAK VA QARZLAR) */}
      <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-xs rounded-2xl overflow-hidden p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-3">
          <div>
            <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
              <AlertTriangleIcon className="size-4.5 text-rose-600" />
              {t("dash_defects_title")}
            </h2>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
              {t("dash_defects_sub")}
            </p>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            <div className="flex items-center rounded-lg bg-slate-100 dark:bg-slate-800 p-0.5 border border-slate-200 dark:border-slate-700">
              <button
                onClick={() => setDefectFilter("all")}
                className={cn("px-2.5 py-1 rounded-md text-[11px] font-bold transition-all",
                  defectFilter === "all" ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-2xs" : "text-slate-500"
                )}
              >
                {t("dash_filter_all")} ({rejectedList.length + skippedList.length + carryoverRows.length})
              </button>
              <button
                onClick={() => setDefectFilter("rejected")}
                className={cn("px-2.5 py-1 rounded-md text-[11px] font-bold transition-all",
                  defectFilter === "rejected" ? "bg-rose-600 text-white shadow-2xs" : "text-rose-700 dark:text-rose-400"
                )}
              >
                {t("dash_filter_rejected")} ({rejectedList.length})
              </button>
              <button
                onClick={() => setDefectFilter("skipped")}
                className={cn("px-2.5 py-1 rounded-md text-[11px] font-bold transition-all",
                  defectFilter === "skipped" ? "bg-slate-800 text-white shadow-2xs" : "text-slate-600 dark:text-slate-300"
                )}
              >
                {t("dash_filter_skipped")} ({skippedList.length})
              </button>
              <button
                onClick={() => setDefectFilter("carryover")}
                className={cn("px-2.5 py-1 rounded-md text-[11px] font-bold transition-all",
                  defectFilter === "carryover" ? "bg-amber-600 text-white shadow-2xs" : "text-amber-700 dark:text-amber-400"
                )}
              >
                {t("dash_filter_carryover")} ({carryoverRows.length})
              </button>
            </div>

            <div className="relative w-48 sm:w-56">
              <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3 text-slate-400" />
              <Input
                value={searchDefect}
                onChange={(e) => setSearchDefect(e.target.value)}
                placeholder={t("dash_defect_search_ph")}
                className="h-8 pl-7 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
              />
            </div>
          </div>
        </div>

        {/* Kamchiliklar jadvali */}
        <div className="overflow-x-auto max-h-[360px] overflow-y-auto">
          {defectiveOrders.length === 0 ? (
            <div className="py-12 text-center text-slate-400 space-y-1">
              <CheckCircle2 className="size-8 mx-auto text-emerald-500 opacity-60 mb-2" />
              <p className="font-bold text-slate-700 dark:text-slate-200">{t("dash_no_defects")}</p>
              <p className="text-[11px] text-slate-400">{t("dash_no_defects_sub")}</p>
            </div>
          ) : (
            <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase text-slate-500 dark:text-slate-400 font-bold sticky top-0">
                <tr>
                  <th className="py-2.5 px-3 w-12 text-center">{t("col_num")}</th>
                  <th className="py-2.5 px-3 w-24">{t("col_garage_num")}</th>
                  <th className="py-2.5 px-3 min-w-[180px]">{t("col_work")}</th>
                  <th className="py-2.5 px-3 w-28 text-center">{t("col_status")}</th>
                  <th className="py-2.5 px-3 min-w-[140px]">{t("col_worker")}</th>
                  <th className="py-2.5 px-4 min-w-[260px]">{t("dash_col_defect_reason")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {defectiveOrders.map((wo, i) => (
                  <tr key={wo.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                    <td className="py-2.5 px-3 text-center font-mono text-slate-400">{i + 1}</td>
                    <td className="py-2.5 px-3 font-mono font-bold text-slate-900 dark:text-white">
                      #{wo.garage_number}
                    </td>
                    <td className="py-2.5 px-3 font-medium text-slate-900 dark:text-slate-100 max-w-[220px] truncate" title={wo.work_name}>
                      {wo.work_name}
                    </td>
                    <td className="py-2.5 px-3 text-center">
                      {wo.status === "rejected" ? (
                        <Badge variant="outline" className="bg-rose-50 text-rose-700 dark:bg-rose-950/70 dark:text-rose-300 border-rose-300 text-[9.5px] font-bold">
                          {tr("Rad etilgan (Brak)", "Брак (Возврат)")}
                        </Badge>
                      ) : wo.status === "skipped" ? (
                        <Badge variant="outline" className="bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300 border-slate-300 text-[9.5px]">
                          {tr("Bajarilmagan", "Не выполнено")}
                        </Badge>
                      ) : (
                        <Badge variant="outline" className="bg-amber-50 text-amber-800 dark:bg-amber-950/70 dark:text-amber-300 border-amber-300 text-[9.5px] font-bold">
                          {tr("Keyingi TXK ga qoldirilgan", "Перенесено на след. ТО")}
                        </Badge>
                      )}
                    </td>
                    <td className="py-2.5 px-3 text-slate-700 dark:text-slate-300 truncate max-w-[140px]">
                      {wo.worker_name || "—"}
                    </td>
                    <td className="py-2.5 px-4 text-xs font-semibold text-rose-700 dark:text-rose-300 whitespace-normal">
                      {wo.rejection_reason || wo.comment || t("dash_no_reason")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </Card>

      {/* 5. BRIGADALAR KO'RSATKICHI VA SAMOSVALLAR PARKI HOLATI */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        
        {/* CHAP: BRIGADALAR NATIJASI */}
        <Card className="lg:col-span-8 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-xs rounded-2xl overflow-hidden p-4 space-y-3">
          <div className="border-b border-slate-100 dark:border-slate-800 pb-2.5">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <AwardIcon className="size-4.5 text-blue-600 dark:text-blue-400" />
              {t("sec_brigades_title")}
            </h2>
          </div>

          <div className="overflow-x-auto">
            {!stats?.brigades || stats.brigades.length === 0 ? (
              <div className="py-10 text-center text-slate-400">{tr("Brigadalar ma'lumoti topilmadi", "Нет данных по бригадам")}</div>
            ) : (
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase text-slate-500 font-bold">
                  <tr>
                    <th className="py-2.5 px-3">{t("col_brigade")}</th>
                    <th className="py-2.5 px-3 text-center">{t("col_today_norm")}</th>
                    <th className="py-2.5 px-3 text-center">{t("col_month_norm")}</th>
                    <th className="py-2.5 px-3 text-center">{t("col_orders_done")}</th>
                    <th className="py-2.5 px-4 w-40">{t("col_efficiency")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {stats.brigades.map((b) => {
                    const pct = b.orders_total > 0 ? Math.round((b.orders_accepted / b.orders_total) * 100) : 0;

                    return (
                      <tr key={b.brigade_id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                        <td className="py-3 px-3 font-bold text-slate-900 dark:text-white">{b.brigade_name}</td>
                        <td className="py-3 px-3 text-center font-mono font-bold text-blue-600 dark:text-blue-400">+{b.today_norm_hours}h</td>
                        <td className="py-3 px-3 text-center font-mono font-bold text-emerald-600 dark:text-emerald-400">+{b.month_norm_hours}h</td>
                        <td className="py-3 px-3 text-center font-mono text-slate-700 dark:text-slate-300">
                          <strong>{b.orders_accepted}</strong> / {b.orders_total}
                        </td>
                        <td className="py-3 px-4">
                          <div className="flex items-center gap-2">
                            <div className="w-full bg-slate-200 dark:bg-slate-700 h-2 rounded-full overflow-hidden">
                              <div className="bg-blue-600 h-full rounded-full transition-all" style={{ width: `${pct}%` }} />
                            </div>
                            <span className="font-mono text-[11px] font-bold text-slate-700 dark:text-slate-300 w-9 text-right">{pct}%</span>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        </Card>

        {/* O'NG: UCHASTKA PARKI HOLATI */}
        <Card className="lg:col-span-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-xs rounded-2xl p-4 flex flex-col justify-between space-y-3">
          <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2.5">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Truck className="size-4.5 text-blue-600 dark:text-blue-400" />
              {t("dash_fleet_title")}
            </h2>
            <Badge className="bg-slate-900 text-white font-mono">{fleetBreakdown.total}</Badge>
          </div>

          <div className="space-y-3 flex-1 flex flex-col justify-center">
            <FleetStatusRow
              label={t("dash_st_operation")}
              count={fleetBreakdown.inOp}
              total={fleetBreakdown.total}
              color="bg-emerald-500"
              badgeClass="bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border-emerald-300"
            />
            <FleetStatusRow
              label={t("dash_st_in_txk")}
              count={fleetBreakdown.inTxk}
              total={fleetBreakdown.total}
              color="bg-blue-600"
              badgeClass="bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 border-blue-300"
            />
            <FleetStatusRow
              label={t("dash_st_waiting_txk")}
              count={fleetBreakdown.waiting}
              total={fleetBreakdown.total}
              color="bg-amber-500"
              badgeClass="bg-amber-50 dark:bg-amber-950 text-amber-800 dark:text-amber-300 border-amber-300"
            />
            <FleetStatusRow
              label={t("dash_st_repair")}
              count={fleetBreakdown.repair}
              total={fleetBreakdown.total}
              color="bg-rose-500"
              badgeClass="bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border-rose-300"
            />
          </div>
        </Card>

      </div>

      {/* 6. ENG YUQORI NATIJA KO'RSATGAN CHILANGARLAR (UNUMDORLIK) */}
      <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-xs rounded-2xl p-4 space-y-3">
        <div className="border-b border-slate-100 dark:border-slate-800 pb-2.5">
          <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Users className="size-4.5 text-blue-600 dark:text-blue-400" />
            {t("sec_workers_rating")}
          </h2>
        </div>

        <div className="overflow-x-auto">
          {topWorkers.length === 0 ? (
            <div className="py-8 text-center text-slate-400">{tr("Chilangarlar faolligi bo'yicha ma'lumot topilmadi", "Нет данных по активности слесарей")}</div>
          ) : (
            <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10px] uppercase text-slate-500 font-bold">
                <tr>
                  <th className="py-2.5 px-3">{t("col_worker_name")}</th>
                  <th className="py-2.5 px-3 w-28">{t("tabel_num_lbl")}</th>
                  <th className="py-2.5 px-3 text-center">{t("col_w_in_prog")}</th>
                  <th className="py-2.5 px-3 text-center">{t("col_w_review")}</th>
                  <th className="py-2.5 px-3 text-center">{t("col_w_accepted")}</th>
                  <th className="py-2.5 px-3 text-center text-rose-600">{t("col_w_rejected")}</th>
                  <th className="py-2.5 px-3 text-right">{t("col_w_norm")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {topWorkers.map((w) => (
                  <tr key={w.worker_id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                    <td className="py-2.5 px-3 font-bold text-slate-900 dark:text-white">{w.worker_name}</td>
                    <td className="py-2.5 px-3 font-mono font-bold text-slate-600 dark:text-slate-400">#{w.tabel_number}</td>
                    <td className="py-2.5 px-3 text-center font-mono text-amber-600 font-bold">{w.in_progress || "—"}</td>
                    <td className="py-2.5 px-3 text-center font-mono text-purple-600 font-bold">{w.in_review || "—"}</td>
                    <td className="py-2.5 px-3 text-center font-mono text-emerald-600 font-bold">{w.accepted}</td>
                    <td className="py-2.5 px-3 text-center font-mono text-rose-600 font-bold">{w.rejected > 0 ? `${w.rejected}` : "—"}</td>
                    <td className="py-2.5 px-3 text-right font-mono font-black text-slate-900 dark:text-white text-sm">
                      +{w.norm_hours} h
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </Card>

    </div>
  );
}

/* ═══════════════ PARK STATUS QATOR KOMPONENTI ═══════════════ */
function FleetStatusRow({
  label,
  count,
  total,
  color,
  badgeClass,
}: {
  label: string;
  count: number;
  total: number;
  color: string;
  badgeClass: string;
}) {
  const pct = total > 0 ? Math.round((count / total) * 100) : 0;

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs">
        <span className="font-semibold text-slate-700 dark:text-slate-300">{label}</span>
        <Badge variant="outline" className={cn("font-mono font-bold text-[11px]", badgeClass)}>
          {count} ({pct}%)
        </Badge>
      </div>
      <div className="w-full bg-slate-100 dark:bg-slate-800 h-2 rounded-full overflow-hidden">
        <div className={cn("h-full rounded-full transition-all", color)} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}