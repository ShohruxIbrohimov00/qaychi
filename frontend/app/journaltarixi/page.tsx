"use client";

import { useEffect, useMemo, useState } from "react";
import { format, isSameDay, isSameMonth, startOfMonth, parseISO } from "date-fns";
import { uz, ru } from "date-fns/locale";
import {
  CalendarIcon, ClockIcon, CheckCircle2Icon, XCircleIcon,
  HistoryIcon, UserIcon, ChevronDownIcon, FilterIcon,
  XIcon, SunIcon, MoonIcon, Loader2,
  AlertTriangleIcon, FileCheckIcon,
  RefreshCwIcon, LogInIcon, SearchIcon, TruckIcon,
  LayersIcon, ArrowRightIcon
} from "lucide-react";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Calendar } from "@/components/ui/calendar";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { daysAgoISO } from "@/lib/utils";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
export type WorkStatus =
  | "pending"
  | "assigned"
  | "in_progress"
  | "done_by_worker"
  | "checked_by_master"
  | "accepted"
  | "rejected"
  | "skipped";

export type ShiftType = "day" | "night";

export interface WorkOrder {
  id: number;
  order_number: string;
  work_date: string;
  shift_type: ShiftType;
  txk_type: string;
  machine_id: number;
  garage_number: string;
  machine_model?: string | null;
  worker_id: number | null;
  worker_name?: string | null;
  reglament_work_id: number | null;
  item_number?: string | null;
  work_name: string;
  work_type: string;
  status: WorkStatus;
  comment: string | null;
  rejection_reason: string | null;
  started_at: string | null;
  completed_at: string | null;
  norm_hours: number | null;
  act_id?: number | null;
  carryover_id?: number | null;
  is_carryover?: boolean;
  rejection_count?: number;
  reason_name?: string | null;
  reason_category?: ReasonCategory | null;
  reason_kind?: ReasonKind | null;
  reason_events?: ReasonEvent[];
}

type ReasonCategory = "worker" | "master" | "tn";
type ReasonKind = "not_done" | "rejected";

interface ReasonEvent {
  action: string;
  category?: ReasonCategory | null;
  kind?: ReasonKind | null;
  reason_id?: number | null;
  reason_name?: string | null;
  text?: string | null;
  user_name?: string | null;
  timestamp?: string | null;
}

/** Sabab beruvchi (sozlamalardagi sabab toifalari bilan bir xil) */
const CATEGORY_META: Record<ReasonCategory, { label: string; short: string; chip: string }> = {
  worker: {
    label: "Chilangar",
    short: "Chilangar",
    chip: "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-800",
  },
  master: {
    label: "TXKU ustasi",
    short: "Usta",
    chip: "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-800 dark:text-indigo-300 border-indigo-200 dark:border-indigo-800",
  },
  tn: {
    label: "Texnik nazorat (TN)",
    short: "TN",
    chip: "bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border-rose-200 dark:border-rose-800",
  },
};

/** Hodisa qaysi toifadan: sabab ro'yxatidan, bo'lmasa amal turidan taxmin qilinadi (eski yozuvlar uchun) */
function eventCategory(ev: ReasonEvent): ReasonCategory | null {
  if (ev.category) return ev.category;
  return null;
}

function eventKindLabel(ev: ReasonEvent): string {
  if (ev.action === "decline") return "Bajara olmadi (ustaga qaytardi)";
  const kind = ev.kind || (ev.action === "skip" ? "not_done" : ev.action === "reject" ? "rejected" : null);
  if (kind === "rejected") return "Qaytardi";
  if (kind === "not_done") return "Bajarilmadi deb belgiladi";
  return ev.action;
}

function eventReasonLabel(ev: ReasonEvent): string {
  return ev.reason_name || ev.text || "Sabab ko'rsatilmagan";
}

export interface Worker {
  id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  rank: number;
  is_active: boolean;
}

const YEARS = Array.from({ length: 2030 - 2024 + 1 }, (_, i) => 2024 + i);
const MONTHS_UZ = [
  "Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun",
  "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"
];
const MONTHS_RU = [
  "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
  "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
];

export default function JournalHistoryPage() {
  const { t, locale } = useI18nTheme();
  const dateLocale = locale === "ru" ? ru : uz;
  const monthsList = locale === "ru" ? MONTHS_RU : MONTHS_UZ;

  const [workers, setWorkers] = useState<Worker[]>([]);
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [authError, setAuthError] = useState(false);

  // Ko'rinish rejimi: Xodimlar kesimida yoki Texnikalar kesimida
  const [viewGroupBy, setViewGroupBy] = useState<"worker" | "machine">("worker");

  // Filtrlar
  const [selectedMonth, setSelectedMonth] = useState<Date>(() => startOfMonth(new Date()));
  const [selectedDay, setSelectedDay] = useState<Date | null>(null);
  const [shiftFilter, setShiftFilter] = useState<"all" | ShiftType>("all");
  const [workerFilter, setWorkerFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<"all" | "accepted" | "rejected" | "skipped" | "in_progress" | "returned_ever">("all");
  // Sabablar bo'yicha filtr: kim bergan (chilangar / usta / TN) va aniq sabab
  const [reasonCategoryFilter, setReasonCategoryFilter] = useState<"all" | "any" | ReasonCategory>("all");
  const [reasonFilter, setReasonFilter] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");

  const [expandedItems, setExpandedItems] = useState<Set<string | number>>(new Set());
  const [isMonthPickerOpen, setIsMonthPickerOpen] = useState(false);
  const [pickerYear, setPickerYear] = useState(() => new Date().getFullYear());

  /* ═══════════════ MA'LUMOTLARNI YUKLASH ═══════════════ */
  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      setAuthError(false);

      const [workersData, workOrdersData] = await Promise.all([
        api.get<Worker[]>("/api/workers?active_only=true&field_workers_only=true"),
        // Oxirgi 180 kun (to'liq tarix — Texnika tarixi / Oylik hisobot sahifalarida)
        api.get<WorkOrder[]>(`/api/work-orders?date_from=${daysAgoISO(180)}&with_reasons=true`),
      ]);

      setWorkers(workersData || []);
      setWorkOrders(workOrdersData || []);

      if (workersData && workersData.length > 0) {
        setExpandedItems(new Set(workersData.map((w) => w.id)));
      }
    } catch (e: any) {
      if (e?.status === 401 || e?.message?.includes("401")) {
        setAuthError(true);
      } else {
        setError(e.message || "Ma'lumotlarni yuklab bo'lmadi");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const toggleExpanded = (key: string | number) => {
    setExpandedItems((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  };

  /* ═══════════════ SARALANGAN TARIX RO'YXATI ═══════════════ */
  const filteredHistory = useMemo<WorkOrder[]>(() => {
    return workOrders.filter((h) => {
      const dStr = h.work_date;
      if (!dStr) return false;
      const date = parseISO(dStr);

      // 1. Oy bo'yicha
      if (!isSameMonth(date, selectedMonth)) return false;

      // 2. Aniq kun bo'yicha
      if (selectedDay && !isSameDay(date, selectedDay)) return false;

      // 3. Smena bo'yicha
      if (shiftFilter !== "all" && h.shift_type !== shiftFilter) return false;

      // 4. Xodim bo'yicha
      if (workerFilter !== "all" && h.worker_id !== Number(workerFilter)) return false;

      // 5. Status bo'yicha (Skipped to'liq qo'shildi)
      if (statusFilter === "accepted" && h.status !== "accepted") return false;
      if (statusFilter === "rejected" && h.status !== "rejected") return false;
      if (statusFilter === "skipped" && h.status !== "skipped") return false;
      if (
        statusFilter === "in_progress" &&
        !["assigned", "in_progress", "done_by_worker", "checked_by_master"].includes(h.status)
      ) {
        return false;
      }
      // Hech bo'lmasa bir marta qaytarilgan (keyin qayta bajarilgan bo'lishi ham mumkin)
      if (statusFilter === "returned_ever" && !((h.rejection_count || 0) > 0 || (h.reason_events || []).some(e => e.action === "reject"))) {
        return false;
      }

      // 6. Sabablar bo'yicha
      if (reasonCategoryFilter !== "all" || reasonFilter !== "all") {
        const events = h.reason_events || [];
        const ok = events.some((ev) => {
          if (reasonCategoryFilter !== "all" && reasonCategoryFilter !== "any" && eventCategory(ev) !== reasonCategoryFilter) return false;
          if (reasonFilter !== "all" && eventReasonLabel(ev) !== reasonFilter) return false;
          return true;
        });
        if (!ok) return false;
      }

      // 7. Matnli qidiruv
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchName = h.work_name?.toLowerCase().includes(q);
        const matchGarage = h.garage_number?.toLowerCase().includes(q);
        const matchOrder = h.order_number?.toLowerCase().includes(q);
        const matchWorker = h.worker_name?.toLowerCase().includes(q);
        if (!matchName && !matchGarage && !matchOrder && !matchWorker) return false;
      }

      return true;
    });
  }, [workOrders, selectedMonth, selectedDay, shiftFilter, workerFilter, statusFilter, reasonCategoryFilter, reasonFilter, searchQuery]);

  /* ═══════════════ SABABLAR TAHLILI (tanlangan oy, sabab filtrlarisiz) ═══════════════ */
  const reasonStats = useMemo(() => {
    const byCategory: Record<ReasonCategory, number> = { worker: 0, master: 0, tn: 0 };
    let uncategorized = 0;
    const byReason = new Map<string, { label: string; category: ReasonCategory | null; count: number }>();
    workOrders.forEach((h) => {
      if (!h.work_date || !isSameMonth(parseISO(h.work_date), selectedMonth)) return;
      (h.reason_events || []).forEach((ev) => {
        const cat = eventCategory(ev);
        if (cat) byCategory[cat] += 1; else uncategorized += 1;
        const label = eventReasonLabel(ev);
        const key = `${cat || "-"}|${label}`;
        const cur = byReason.get(key) || { label, category: cat, count: 0 };
        cur.count += 1;
        byReason.set(key, cur);
      });
    });
    const top = Array.from(byReason.values()).sort((a, b) => b.count - a.count);
    const total = byCategory.worker + byCategory.master + byCategory.tn + uncategorized;
    return { byCategory, uncategorized, top, total };
  }, [workOrders, selectedMonth]);

  /** Sabab filtri ro'yxati (tanlangan toifaga mos) */
  const reasonOptions = useMemo(() => {
    const set = new Set<string>();
    reasonStats.top.forEach((r) => {
      if (reasonCategoryFilter === "all" || reasonCategoryFilter === "any" || r.category === reasonCategoryFilter) set.add(r.label);
    });
    return Array.from(set).sort((a, b) => a.localeCompare(b));
  }, [reasonStats, reasonCategoryFilter]);

  // A. Xodimlar bo'yicha guruhlash
  const groupedByWorker = useMemo(() => {
    const workersToShow =
      workerFilter === "all" ? workers : workers.filter((w) => w.id === Number(workerFilter));

    return workersToShow.map((w) => {
      const entries = filteredHistory
        .filter((h) => h.worker_id === w.id)
        .sort((a, b) => b.work_date.localeCompare(a.work_date));

      // ✅ Me'yor-soat faqat qabul qilingan ishlardan hisoblanadi
      const totalNorm = entries
        .filter((e) => e.status === "accepted")
        .reduce((sum, e) => sum + (e.norm_hours || 0), 0);

      return {
        worker: w,
        entries,
        totalNorm: Number(totalNorm.toFixed(1)),
      };
    });
  }, [filteredHistory, workerFilter, workers]);

  // B. Texnikalar (Garaj №) bo'yicha guruhlash
  const groupedByMachine = useMemo(() => {
    const map = new Map<string, { garageNumber: string; model?: string | null; entries: WorkOrder[] }>();

    filteredHistory.forEach((h) => {
      const g = h.garage_number || "Noma'lum";
      if (!map.has(g)) {
        map.set(g, { garageNumber: g, model: h.machine_model, entries: [] });
      }
      map.get(g)!.entries.push(h);
    });

    return Array.from(map.values())
      .map((item) => {
        item.entries.sort((a, b) => b.work_date.localeCompare(a.work_date));
        const totalNorm = item.entries
          .filter((e) => e.status === "accepted")
          .reduce((sum, e) => sum + (e.norm_hours || 0), 0);
        return {
          ...item,
          totalNorm: Number(totalNorm.toFixed(1)),
        };
      })
      .sort((a, b) => a.garageNumber.localeCompare(b.garageNumber));
  }, [filteredHistory]);

  /* ═══════════════ STATISTIKA METRIKALARI ═══════════════ */
  const stats = useMemo(() => {
    const total = filteredHistory.length;
    // ✅ Faqat qabul qilinganlar (accepted)
    const accepted = filteredHistory.filter((h) => h.status === "accepted").length;
    const rejected = filteredHistory.filter((h) => h.status === "rejected").length;
    const skipped = filteredHistory.filter((h) => h.status === "skipped").length;
    const waiting = filteredHistory.filter((h) =>
      ["assigned", "in_progress", "done_by_worker", "checked_by_master"].includes(h.status)
    ).length;

    const totalApprovedHours = filteredHistory
      .filter((h) => h.status === "accepted")
      .reduce((sum, h) => sum + (h.norm_hours || 0), 0);

    return {
      total,
      accepted,
      rejected,
      skipped,
      waiting,
      totalHours: Number(totalApprovedHours.toFixed(1)),
    };
  }, [filteredHistory]);

  const resetFilters = () => {
    setSelectedDay(null);
    setShiftFilter("all");
    setWorkerFilter("all");
    setStatusFilter("all");
    setReasonCategoryFilter("all");
    setReasonFilter("all");
    setSearchQuery("");
  };

  const hasActiveFilters =
    !!selectedDay || shiftFilter !== "all" || workerFilter !== "all" || statusFilter !== "all" ||
    reasonCategoryFilter !== "all" || reasonFilter !== "all" || !!searchQuery;

  const handleMonthSelect = (monthIndex: number) => {
    setSelectedMonth(startOfMonth(new Date(pickerYear, monthIndex, 1)));
    setSelectedDay(null);
    setIsMonthPickerOpen(false);
  };

  if (authError) {
    return (
      <div className="max-w-md mx-auto my-20 p-6 bg-white dark:bg-slate-900 border border-rose-200 dark:border-rose-800 rounded-2xl shadow-lg text-center space-y-4">
        <div className="w-14 h-14 bg-rose-100 dark:bg-rose-950 text-rose-600 dark:text-rose-400 rounded-full flex items-center justify-center mx-auto">
          <LogInIcon className="size-7" />
        </div>
        <h2 className="text-lg font-bold text-slate-900 dark:text-white">
          Sessiya muddati tugagan
        </h2>
        <Button className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold" onClick={() => (window.location.href = "/login")}>
          Tizimga kirish
        </Button>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-9 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
          Topshiriqlar tarixi yuklanmoqda...
        </span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-[60vh] gap-3">
        <XCircleIcon className="size-12 text-rose-500" />
        <p className="text-xs text-rose-600 font-medium">{error}</p>
        <Button size="sm" onClick={loadData} variant="outline" className="font-bold">
          Qayta yuklash
        </Button>
      </div>
    );
  }

  return (
    <div className="max-w-[1700px] mx-auto space-y-3.5 pb-16 text-xs p-2 sm:p-4">
      
      {/* 1. YUQORI HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 sm:p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-11 h-11 rounded-xl bg-slate-900 dark:bg-blue-600 flex items-center justify-center shadow-md text-white shrink-0">
            <HistoryIcon className="size-5" />
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-tight">
              Topshiriqlar tarixi
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Barcha naryad-topshiriqlar, ko'chirilgan qarzlar va me'yor-soatlar arxivi
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          {/* Ko'rinish rejimini almashtirish: Xodimlar yoki Texnikalar */}
          <div className="flex items-center rounded-lg bg-slate-100 dark:bg-slate-800 p-0.5 border border-slate-200 dark:border-slate-700">
            <button
              onClick={() => {
                setViewGroupBy("worker");
                setExpandedItems(new Set(workers.map((w) => w.id)));
              }}
              className={cn(
                "px-3 py-1.5 rounded-md font-bold text-xs flex items-center gap-1.5 transition-all",
                viewGroupBy === "worker"
                  ? "bg-white dark:bg-slate-900 text-blue-700 dark:text-blue-400 shadow-xs"
                  : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
              )}
            >
              <UserIcon className="size-3.5" /> Chilangarlar bo'yicha
            </button>
            <button
              onClick={() => {
                setViewGroupBy("machine");
                setExpandedItems(new Set(groupedByMachine.map((m) => m.garageNumber)));
              }}
              className={cn(
                "px-3 py-1.5 rounded-md font-bold text-xs flex items-center gap-1.5 transition-all",
                viewGroupBy === "machine"
                  ? "bg-white dark:bg-slate-900 text-blue-700 dark:text-blue-400 shadow-xs"
                  : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
              )}
            >
              <TruckIcon className="size-3.5" /> Texnikalar bo'yicha
            </button>
          </div>

          {hasActiveFilters && (
            <Button
              variant="outline"
              size="sm"
              onClick={resetFilters}
              className="h-9 text-xs border-slate-200 dark:border-slate-700 font-bold"
            >
              <XIcon className="size-3.5 mr-1" /> Tozalash
            </Button>
          )}

          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            className="h-9 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 font-bold"
          >
            <RefreshCwIcon className="size-3.5 mr-1" /> Yangilash
          </Button>
        </div>
      </div>

      {/* 2. STATISTIKA KARTALARI */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
        <Card className="p-3 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <div className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-bold tracking-wider">
            Jami topshiriqlar
          </div>
          <div className="text-2xl font-black text-slate-900 dark:text-white font-mono mt-0.5">
            {stats.total}
          </div>
        </Card>

        <Card className="p-3 bg-emerald-50 dark:bg-emerald-950/50 border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300">
          <div className="text-[10px] uppercase font-bold tracking-wider opacity-80">
            Qabul qilingan
          </div>
          <div className="text-2xl font-black font-mono mt-0.5">{stats.accepted}</div>
        </Card>

        <Card className="p-3 bg-rose-50 dark:bg-rose-950/50 border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-300">
          <div className="text-[10px] uppercase font-bold tracking-wider opacity-80">
            Qaytarilgan
          </div>
          <div className="text-2xl font-black font-mono mt-0.5">{stats.rejected}</div>
        </Card>

        <Card className="p-3 bg-slate-100 dark:bg-slate-800/80 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300">
          <div className="text-[10px] uppercase font-bold tracking-wider opacity-80">
            Bajarilmagan
          </div>
          <div className="text-2xl font-black font-mono mt-0.5">{stats.skipped}</div>
        </Card>

        <Card className="p-3 bg-indigo-50 dark:bg-indigo-950/50 border-indigo-200 dark:border-indigo-800 text-indigo-800 dark:text-indigo-300 col-span-2 sm:col-span-1">
          <div className="text-[10px] uppercase font-bold tracking-wider opacity-80">
            Tasdiqlangan soat
          </div>
          <div className="text-2xl font-black font-mono mt-0.5">
            +{stats.totalHours} <span className="text-xs font-normal">h</span>
          </div>
        </Card>
      </div>

      {/* 2.1 SABABLAR TAHLILI: kim qancha sabab ko'rsatgan va eng ko'p uchraydigan sabablar */}
      {reasonStats.total > 0 && (
        <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-sm space-y-2.5">
          <div className="flex items-center justify-between gap-2 flex-wrap">
            <span className="text-xs font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
              <AlertTriangleIcon className="size-3.5 text-amber-500" />
              Sabablar tahlili — {monthsList[selectedMonth.getMonth()]} ({reasonStats.total} ta holat)
            </span>
            <div className="flex items-center gap-1.5 flex-wrap">
              {(Object.keys(CATEGORY_META) as ReasonCategory[]).map((cat) => (
                <button
                  key={cat}
                  type="button"
                  onClick={() => { setReasonCategoryFilter(reasonCategoryFilter === cat ? "all" : cat); setReasonFilter("all"); }}
                  className={cn(
                    "text-[11px] font-bold px-2 py-0.5 rounded border transition-all",
                    CATEGORY_META[cat].chip,
                    reasonCategoryFilter === cat && "ring-2 ring-blue-500 ring-offset-1 dark:ring-offset-slate-900"
                  )}
                  title={`Faqat ${CATEGORY_META[cat].label} ko'rsatgan sabablar`}
                >
                  {CATEGORY_META[cat].label}: {reasonStats.byCategory[cat]}
                </button>
              ))}
              {reasonStats.uncategorized > 0 && (
                <span className="text-[11px] font-semibold px-2 py-0.5 rounded border bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-500"
                      title="Sabablar ro'yxati joriy qilinishidan oldingi yozuvlar">
                  Eski yozuvlar: {reasonStats.uncategorized}
                </span>
              )}
            </div>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {reasonStats.top.slice(0, 8).map((r) => (
              <button
                key={`${r.category}|${r.label}`}
                type="button"
                onClick={() => {
                  const same = reasonFilter === r.label;
                  setReasonFilter(same ? "all" : r.label);
                  if (!same && r.category) setReasonCategoryFilter(r.category);
                }}
                className={cn(
                  "text-[11px] px-2 py-1 rounded-lg border bg-slate-50 dark:bg-slate-800/60 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 flex items-center gap-1.5",
                  reasonFilter === r.label && "border-blue-400 bg-blue-50 dark:bg-blue-950/40 text-blue-800 dark:text-blue-300"
                )}
              >
                {r.category && (
                  <span className={cn("text-[9.5px] font-bold px-1 rounded border", CATEGORY_META[r.category].chip)}>
                    {CATEGORY_META[r.category].short}
                  </span>
                )}
                <span className="font-semibold">{r.label}</span>
                <span className="font-mono font-bold text-slate-500">×{r.count}</span>
              </button>
            ))}
          </div>
        </Card>
      )}

      {/* 3. FILTRLAR PANELI */}
      <Card className="p-3.5 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7 gap-2.5">
          
          {/* Oy va Yil tanlash */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Hisobot oyi va yili
            </label>
            <Popover open={isMonthPickerOpen} onOpenChange={setIsMonthPickerOpen}>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className="w-full justify-start font-semibold h-9 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                  onClick={() => setPickerYear(selectedMonth.getFullYear())}
                >
                  <CalendarIcon className="mr-2 size-3.5 text-blue-600 dark:text-blue-400" />
                  {monthsList[selectedMonth.getMonth()]} {selectedMonth.getFullYear()}
                  <ChevronDownIcon className="ml-auto size-3.5 opacity-50" />
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-72 p-3 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800" align="start">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-slate-800 dark:text-slate-200">Yilni tanlang</span>
                  <Select value={String(pickerYear)} onValueChange={(v) => setPickerYear(Number(v))}>
                    <SelectTrigger className="w-28 h-8 text-xs font-bold"><SelectValue /></SelectTrigger>
                    <SelectContent>
                      {YEARS.map((year) => (
                        <SelectItem key={year} value={String(year)}>{year}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="grid grid-cols-3 gap-1.5">
                  {monthsList.map((mName, idx) => {
                    const isSelected = selectedMonth.getFullYear() === pickerYear && selectedMonth.getMonth() === idx;
                    return (
                      <Button
                        key={mName}
                        variant={isSelected ? "default" : "outline"}
                        size="sm"
                        className={cn("h-8 text-[11px] font-bold", isSelected && "bg-blue-600 hover:bg-blue-700 text-white")}
                        onClick={() => handleMonthSelect(idx)}
                      >
                        {mName}
                      </Button>
                    );
                  })}
                </div>
              </PopoverContent>
            </Popover>
          </div>

          {/* Aniq kun tanlash */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Aniq kun bo'yicha
            </label>
            <Popover>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className={cn(
                    "w-full justify-start font-normal h-9 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700",
                    selectedDay && "border-blue-400 bg-blue-50/40 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 font-semibold"
                  )}
                >
                  <CalendarIcon className="mr-2 size-3.5 text-blue-600 dark:text-blue-400" />
                  <span className="truncate">
                    {selectedDay ? format(selectedDay, "d MMMM, EEE", { locale: dateLocale }) : "Barcha kunlar"}
                  </span>
                  {selectedDay ? (
                    <span
                      role="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedDay(null);
                      }}
                      className="ml-auto p-0.5 hover:bg-slate-200 dark:hover:bg-slate-700 rounded"
                    >
                      <XIcon className="size-3" />
                    </span>
                  ) : (
                    <ChevronDownIcon className="ml-auto size-3.5 opacity-50" />
                  )}
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-auto p-0 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800" align="start">
                <Calendar
                  mode="single"
                  month={selectedMonth}
                  onMonthChange={(m) => setSelectedMonth(startOfMonth(m))}
                  selected={selectedDay ?? undefined}
                  onSelect={(d) => setSelectedDay(d ?? null)}
                  disabled={(date) => !isSameMonth(date, selectedMonth)}
                />
              </PopoverContent>
            </Popover>
          </div>

          {/* Smena filtri */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Smena
            </label>
            <Select value={shiftFilter} onValueChange={(v) => setShiftFilter(v as any)}>
              <SelectTrigger className="w-full h-9 text-xs font-semibold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <ClockIcon className="mr-1.5 size-3.5 text-blue-600 dark:text-blue-400" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Barcha smenalar</SelectItem>
                <SelectItem value="day">
                  <span className="flex items-center gap-1.5">
                    <SunIcon className="size-3.5 text-amber-500" /> Kunduzgi smena
                  </span>
                </SelectItem>
                <SelectItem value="night">
                  <span className="flex items-center gap-1.5">
                    <MoonIcon className="size-3.5 text-indigo-500" /> Tungi smena
                  </span>
                </SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Xodim filtri */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Chilangar
            </label>
            <Select value={workerFilter} onValueChange={setWorkerFilter}>
              <SelectTrigger className="w-full h-9 text-xs font-semibold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <UserIcon className="mr-1.5 size-3.5 text-blue-600 dark:text-blue-400" />
                <SelectValue placeholder="Barcha chilangarlar" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Barcha chilangarlar</SelectItem>
                {workers.map((w) => (
                  <SelectItem key={w.id} value={String(w.id)}>
                    {w.full_name} (#{w.tabel_number})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Holat filtri (Skipped qo'shildi) */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Topshiriq holati
            </label>
            <Select value={statusFilter} onValueChange={(v) => setStatusFilter(v as any)}>
              <SelectTrigger className="w-full h-9 text-xs font-semibold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <FilterIcon className="mr-1.5 size-3.5 text-blue-600 dark:text-blue-400" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Barcha holatlar</SelectItem>
                <SelectItem value="accepted">✓ Qabul qilingan</SelectItem>
                <SelectItem value="in_progress">⏳ Ko'rib chiqilmoqda</SelectItem>
                <SelectItem value="rejected">✗ Qaytarilgan (hozir qayta ishlanmoqda)</SelectItem>
                <SelectItem value="returned_ever">{"↺ Qaytarilgan bo'lgan (qayta bajarilganlar ham)"}</SelectItem>
                <SelectItem value="skipped">⊘ Bajarilmagan</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Sabab beruvchi */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              {"Sabab ko'rsatgan"}
            </label>
            <Select
              value={reasonCategoryFilter}
              onValueChange={(v) => { setReasonCategoryFilter(v as "all" | "any" | ReasonCategory); setReasonFilter("all"); }}
            >
              <SelectTrigger className="w-full h-9 text-xs font-semibold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <AlertTriangleIcon className="mr-1.5 size-3.5 text-amber-500" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Hammasi (filtrsiz)</SelectItem>
                <SelectItem value="any">Sababi bor ishlar</SelectItem>
                <SelectItem value="worker">Chilangar</SelectItem>
                <SelectItem value="master">TXKU ustasi</SelectItem>
                <SelectItem value="tn">Texnik nazorat (TN)</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Aniq sabab */}
          <div>
            <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
              Sabab
            </label>
            <Select value={reasonFilter} onValueChange={setReasonFilter} disabled={reasonOptions.length === 0}>
              <SelectTrigger className="w-full h-9 text-xs font-semibold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <SelectValue placeholder="Barcha sabablar" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Barcha sabablar</SelectItem>
                {reasonOptions.map((r) => (
                  <SelectItem key={r} value={r}>{r}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Qidiruv qatori */}
        <div className="relative">
          <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-slate-400" />
          <Input
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Ish nomi, garaj raqami, naryad № yoki xodim bo'yicha tezkor qidiruv..."
            className="pl-9 h-9 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
          />
        </div>
      </Card>

      {/* 4. RO'YXAT (XODIMLAR YOKI TEXNIKALAR BO'YICHA) */}
      <div className="space-y-3">
        {viewGroupBy === "worker" ? (
          // A. XODIMLAR BO'YICHA GURUHLANGAN
          groupedByWorker.every((g) => g.entries.length === 0) ? (
            <NoRecordsCard onReset={resetFilters} />
          ) : (
            groupedByWorker.map(({ worker, entries, totalNorm }) => {
              if (entries.length === 0 && workerFilter === "all") return null;
              const isExpanded = expandedItems.has(worker.id);
              const acceptedCount = entries.filter((e) => e.status === "accepted").length;
              const rejectedCount = entries.filter((e) => e.status === "rejected").length;
              const skippedCount = entries.filter((e) => e.status === "skipped").length;

              return (
                <Card key={worker.id} className="border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-xs">
                  <button
                    type="button"
                    onClick={() => toggleExpanded(worker.id)}
                    className="w-full flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3.5 sm:p-4 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors text-left bg-white dark:bg-slate-900"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <ChevronDownIcon className={cn("size-4 text-slate-400 shrink-0 transition-transform", !isExpanded && "-rotate-90")} />
                      <div className="w-10 h-10 rounded-xl bg-blue-50 dark:bg-blue-950 border border-blue-100 dark:border-blue-800 flex items-center justify-center shrink-0 text-blue-600 dark:text-blue-400 font-bold text-sm">
                        <UserIcon className="size-5" />
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-sm font-bold text-slate-900 dark:text-white">{worker.full_name}</span>
                          <Badge variant="outline" className="text-[10px] font-mono bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                            #{worker.tabel_number}
                          </Badge>
                          <Badge variant="outline" className="text-[10px] text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950 border-blue-200 dark:border-blue-800">
                            {worker.rank}-razryad
                          </Badge>
                        </div>
                        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{worker.profession}</p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2 self-end sm:self-center shrink-0">
                      <div className="text-right mr-2 hidden sm:block">
                        <span className="text-[10px] text-slate-400 uppercase font-bold block">Qabul qilingan</span>
                        <span className="text-xs font-black font-mono text-emerald-700 dark:text-emerald-400">+{totalNorm} h</span>
                      </div>

                      <Badge className="bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800 text-xs px-2 py-0.5">
                        ✓ {acceptedCount}
                      </Badge>
                      {rejectedCount > 0 && (
                        <Badge className="bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border-rose-200 dark:border-rose-800 text-xs px-2 py-0.5">
                          ✗ {rejectedCount}
                        </Badge>
                      )}
                      {skippedCount > 0 && (
                        <Badge className="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700 text-xs px-2 py-0.5">
                          ⊘ {skippedCount}
                        </Badge>
                      )}
                      <Badge variant="secondary" className="text-xs font-mono dark:bg-slate-800 dark:text-slate-300">
                        ∑ {entries.length}
                      </Badge>
                    </div>
                  </button>

                  {isExpanded && entries.length > 0 && (
                    <div className="border-t border-slate-100 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-950/40 divide-y divide-slate-100 dark:divide-slate-800">
                      <DayGroupedEntries entries={entries} dateLocale={dateLocale} />
                    </div>
                  )}
                </Card>
              );
            })
          )
        ) : (
          // B. TEXNIKALAR (GARAJ №) BO'YICHA GURUHLANGAN
          groupedByMachine.length === 0 ? (
            <NoRecordsCard onReset={resetFilters} />
          ) : (
            groupedByMachine.map(({ garageNumber, model, entries, totalNorm }) => {
              const isExpanded = expandedItems.has(garageNumber);
              const acceptedCount = entries.filter((e) => e.status === "accepted").length;
              const rejectedCount = entries.filter((e) => e.status === "rejected").length;

              return (
                <Card key={garageNumber} className="border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-xs">
                  <button
                    type="button"
                    onClick={() => toggleExpanded(garageNumber)}
                    className="w-full flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3.5 sm:p-4 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors text-left bg-white dark:bg-slate-900"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <ChevronDownIcon className={cn("size-4 text-slate-400 shrink-0 transition-transform", !isExpanded && "-rotate-90")} />
                      <div className="w-10 h-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shrink-0 font-bold text-sm">
                        <TruckIcon className="size-5" />
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-0.5">
                            #{garageNumber}
                          </Badge>
                          <span className="text-sm font-bold text-slate-900 dark:text-white">{model || "Avtosamosval"}</span>
                        </div>
                        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">Oy davomida bajarilgan topshiriqlar</p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2 self-end sm:self-center shrink-0">
                      <div className="text-right mr-2 hidden sm:block">
                        <span className="text-[10px] text-slate-400 uppercase font-bold block">Qabul qilingan</span>
                        <span className="text-xs font-black font-mono text-emerald-700 dark:text-emerald-400">+{totalNorm} h</span>
                      </div>

                      <Badge className="bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border-emerald-200 text-xs px-2 py-0.5">
                        ✓ {acceptedCount}
                      </Badge>
                      {rejectedCount > 0 && (
                        <Badge className="bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border-rose-200 text-xs px-2 py-0.5">
                          ✗ {rejectedCount}
                        </Badge>
                      )}
                      <Badge variant="secondary" className="text-xs font-mono dark:bg-slate-800">
                        ∑ {entries.length} ta ish
                      </Badge>
                    </div>
                  </button>

                  {isExpanded && entries.length > 0 && (
                    <div className="border-t border-slate-100 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-950/40 divide-y divide-slate-100 dark:divide-slate-800">
                      <DayGroupedEntries entries={entries} dateLocale={dateLocale} showWorker />
                    </div>
                  )}
                </Card>
              );
            })
          )
        )}
      </div>
    </div>
  );
}

/* ═══════════════ KUNLAR BO'YICHA GURUHLASH ═══════════════ */
function DayGroupedEntries({ entries, dateLocale, showWorker = false }: { entries: WorkOrder[]; dateLocale: any; showWorker?: boolean }) {
  const byDate = useMemo(() => {
    const map = new Map<string, WorkOrder[]>();
    entries.forEach((e) => {
      const list = map.get(e.work_date) || [];
      list.push(e);
      map.set(e.work_date, list);
    });
    return Array.from(map.entries()).sort((a, b) => b[0].localeCompare(a[0]));
  }, [entries]);

  return (
    <div>
      {byDate.map(([dateStr, dayEntries]) => {
        const d = parseISO(dateStr);
        // Faqat qabul qilinganlar (accepted)
        const dayNorm = dayEntries
          .filter((e) => e.status === "accepted")
          .reduce((sum, e) => sum + (e.norm_hours || 0), 0);

        return (
          <div key={dateStr} className="p-3 sm:p-4 space-y-2.5">
            <div className="flex items-center justify-between text-xs pb-1 border-b border-slate-200/60 dark:border-slate-800">
              <span className="font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5 capitalize">
                <CalendarIcon className="size-3.5 text-blue-600 dark:text-blue-400" />
                {format(d, "d MMMM yyyy, EEEE", { locale: dateLocale })}
              </span>
              <div className="flex items-center gap-3">
                <span className="text-slate-500 font-mono">{dayEntries.length} ta topshiriq</span>
                <span className="font-bold font-mono text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                  +{dayNorm.toFixed(1)} h
                </span>
              </div>
            </div>

            <div className="space-y-2">
              {dayEntries.map((item) => (
                <HistoryJobCard key={item.id} entry={item} showWorker={showWorker} />
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* ═══════════════ BIR ISHNING TO'LIQ KARTASI (QARZ VA SKIPPED BILAN) ═══════════════ */
function HistoryJobCard({ entry, showWorker }: { entry: WorkOrder; showWorker?: boolean }) {
  const isAccepted = entry.status === "accepted";
  const isRejected = entry.status === "rejected";
  const isSkipped = entry.status === "skipped";
  const isCarryover = !!(entry.carryover_id || entry.is_carryover);

  return (
    <div
      className={cn(
        "p-3 rounded-xl border transition-all bg-white dark:bg-slate-900 flex flex-col sm:flex-row sm:items-center justify-between gap-3",
        isRejected && "border-rose-200 dark:border-rose-800 bg-rose-50/20 dark:bg-rose-950/20",
        isSkipped && "border-slate-200 dark:border-slate-700 bg-slate-50/40 dark:bg-slate-800/30 opacity-80",
        isAccepted && "border-slate-200 dark:border-slate-800"
      )}
    >
      <div className="space-y-1.5 min-w-0 flex-1">
        <div className="flex items-center gap-2 flex-wrap text-xs">
          <span className="font-mono font-bold bg-slate-900 text-white px-2 py-0.5 rounded text-[11px]">
            #{entry.garage_number || entry.machine_id}
          </span>
          
          <span className="font-semibold text-slate-800 dark:text-slate-200 truncate">
            {entry.machine_model || entry.txk_type}
          </span>

          {entry.item_number && (
            <Badge variant="outline" className="text-[10px] font-mono bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800">
              [{entry.item_number}]
            </Badge>
          )}

          {/* Qarz ish belgisi */}
          {isCarryover && (
            <span className="inline-flex items-center gap-1 text-[9.5px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.2 rounded">
              Oldingi TXK qarzi ({entry.txk_type})
            </span>
          )}

          <Badge variant="outline" className="text-[10px] bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 inline-flex items-center gap-1">
            {entry.shift_type === "day" ? (
              <>
                <SunIcon className="size-3 text-amber-500" />
                <span>Kunduzgi</span>
              </>
            ) : (
              <>
                <MoonIcon className="size-3 text-indigo-500" />
                <span>Tungi</span>
              </>
            )}
          </Badge>

          {showWorker && entry.worker_name && (
            <span className="text-[11px] font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1">
              <UserIcon className="size-3 text-blue-600" /> {entry.worker_name}
            </span>
          )}

          <span className="text-slate-400 font-mono text-[11px]">№ {entry.order_number}</span>
        </div>

        {/* Ish nomi */}
        <p
          className={cn(
            "text-xs sm:text-sm font-semibold leading-snug",
            isRejected ? "text-rose-900 dark:text-rose-300" : isSkipped ? "text-slate-500 line-through" : "text-slate-900 dark:text-white"
          )}
        >
          {entry.work_name}
        </p>

        {/* Vaqt va Akt ma'lumotlari */}
        <div className="flex items-center gap-3 text-[11px] text-slate-500 dark:text-slate-400 flex-wrap pt-0.5">
          {entry.started_at && (
            <span>
              Boshlandi: {new Date(entry.started_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
          )}
          {entry.completed_at && (
            <span>
              Tugadi: {new Date(entry.completed_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
          )}

          {isAccepted ? (
            <span className="text-emerald-700 dark:text-emerald-300 font-semibold bg-emerald-50 dark:bg-emerald-950/60 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800 flex items-center gap-1">
              <CheckCircle2Icon className="size-3 text-emerald-600" /> Qabul qilindi {entry.act_id && `(Akt №${entry.act_id})`}
            </span>
          ) : isRejected ? (
            <span className="text-rose-700 dark:text-rose-300 font-semibold bg-rose-50 dark:bg-rose-950/60 px-2 py-0.5 rounded border border-rose-200 dark:border-rose-800 flex items-center gap-1">
              <XCircleIcon className="size-3 text-rose-600" /> Qaytarilgan
            </span>
          ) : isSkipped ? (
            <span className="text-slate-600 dark:text-slate-300 font-semibold bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded border border-slate-200 dark:border-slate-700 flex items-center gap-1">
              ⊘ Bajarilmagan
            </span>
          ) : (
            <span className="text-amber-700 dark:text-amber-300 font-semibold bg-amber-50 dark:bg-amber-950/60 px-2 py-0.5 rounded border border-amber-200 dark:border-amber-800 text-[10.5px]">
              Ko'rib chiqilmoqda
            </span>
          )}
        </div>

        {/* Sabablar tarixi: kim (chilangar / usta / TN), qanday sabab bilan, qachon */}
        {(entry.reason_events || []).length > 0 && (
          <div className="mt-1 space-y-1">
            {(entry.reason_events || []).map((ev, i) => {
              const cat = eventCategory(ev);
              const extra = ev.text && ev.reason_name && ev.text !== ev.reason_name
                ? ev.text.replace(ev.reason_name, "").replace(/^\s*—\s*/, "")
                : "";
              return (
                <div
                  key={i}
                  className={cn(
                    "px-2 py-1.5 rounded-lg text-[11px] border flex items-start gap-1.5 flex-wrap",
                    cat ? CATEGORY_META[cat].chip : "bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300"
                  )}
                >
                  <span className="font-bold whitespace-nowrap">
                    {cat ? CATEGORY_META[cat].label : "Sabab"} · {eventKindLabel(ev)}:
                  </span>
                  <span className="font-semibold">{eventReasonLabel(ev)}</span>
                  {extra && <span className="opacity-80">— {extra}</span>}
                  <span className="ml-auto opacity-70 font-mono whitespace-nowrap">
                    {ev.user_name}
                    {ev.timestamp && ` · ${format(parseISO(ev.timestamp), "dd.MM HH:mm")}`}
                  </span>
                </div>
              );
            })}
          </div>
        )}

        {/* Eski yozuvlar (sabab tarixi yo'q) — oxirgi sabab matni */}
        {(entry.reason_events || []).length === 0 && (entry.rejection_reason || entry.comment) && (isRejected || isSkipped) && (
          <div className={cn("p-2 rounded-lg text-[11px] mt-1 space-y-0.5 border", isRejected ? "bg-rose-50 dark:bg-rose-950/50 border-rose-200 text-rose-800 dark:text-rose-300" : "bg-slate-100 dark:bg-slate-800 border-slate-200 text-slate-700 dark:text-slate-300")}>
            <span className="font-bold flex items-center gap-1">
              <AlertTriangleIcon className="size-3" /> Sababi:
            </span>
            <p>{entry.rejection_reason || entry.comment}</p>
          </div>
        )}
      </div>

      {/* Me'yor-soat ko'rsatkichi */}
      <div className="shrink-0 self-end sm:self-center">
        <span
          className={cn(
            "text-xs sm:text-sm font-bold font-mono px-2.5 py-1 rounded-lg border block sm:inline text-right",
            isAccepted
              ? "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800"
              : isRejected || isSkipped
              ? "bg-slate-100 dark:bg-slate-800 text-slate-400 border-slate-200 dark:border-slate-700 line-through opacity-70"
              : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700"
          )}
        >
          +{entry.norm_hours || 0} h
        </span>
      </div>
    </div>
  );
}

function NoRecordsCard({ onReset }: { onReset: () => void }) {
  return (
    <Card className="p-12 text-center border-dashed bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 space-y-2">
      <HistoryIcon className="size-10 mx-auto text-slate-300 dark:text-slate-600" />
      <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">Ushbu parametrlar bo'yicha yozuvlar topilmadi</h3>
      <p className="text-xs text-slate-400 max-w-sm mx-auto">
        Filtrlarni tozalab ko'ring yoki boshqa oy/smenani tanlang
      </p>
      <Button variant="outline" size="sm" onClick={onReset} className="mt-2 font-bold text-xs">
        Filtrlarni tozalash
      </Button>
    </Card>
  );
}