"use client";

import { Suspense, useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  HistoryIcon, Loader2, GaugeIcon, ArrowRightIcon,
  SearchIcon, XIcon, TruckIcon, FileCheckIcon,
  AlertTriangleIcon, FilterIcon, ChevronLeftIcon, EyeIcon,
  RefreshCwIcon, CheckCircle2Icon, XCircleIcon, LayersIcon
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription,
  DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useI18nTheme, DICTIONARY } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
type TKey = keyof (typeof DICTIONARY)["uz"];

interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  location?: string | null;
  moto_hours: number;
  moto_hours_updated_at?: string | null;
  status: "operation" | "waiting_txk" | "in_txk" | "repair" | "inactive";
  last_txk_hours?: number | null;
  last_txk_date?: string | null;
  last_txk_type?: string | null;
  next_txk_hours?: number | null;
  next_txk_type?: string | null;
  display_name?: string | null;
}

interface Approver {
  step: string;
  user_id: number;
  user_name?: string | null;
  at?: string | null;
}

interface TxkHistoryItem {
  act_id: number;
  act_number: string;
  act_date: string;
  shift_type: "day" | "night";
  txk_type: string;
  moto_hours: number;
  status: "draft" | "pending_master" | "pending_chief" | "pending_tn" | "pending_manager" | "approved" | "rejected";
  is_final: boolean;
  items_performed: number;
  unperformed_summary?: string | null;
  workers: string[];
  total_norm_hours: number;
  approvers: Approver[];
}

interface MachineTxkHistoryOut {
  machine_id: number;
  garage_number: string;
  display_name: string;
  history: TxkHistoryItem[];
}

interface ActItemDetail {
  id: number;
  item_number: string;
  work_name: string;
  unit: string;
  norm_hours: number;
  result: string;
  worker_name?: string | null;
  is_carryover?: boolean;
  txk_type?: string;
}

interface ActDetailFull {
  id: number;
  act_number: string;
  act_date: string;
  shift_type: string;
  txk_type: string;
  garage_number: string;
  total_norm_hours: number;
  unperformed_summary?: string | null;
  items: ActItemDetail[];
}

const fmt = (s: string, vars: Record<string, string | number>) =>
  s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? ""));

// ✅ Yangi 4 bosqichli zanjirga mos holatlar
const STATUS_CONFIG: Record<string, { labelKey: TKey; badge: string }> = {
  approved: {
    labelKey: "th_st_approved",
    badge: "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border-emerald-300 dark:border-emerald-800",
  },
  rejected: {
    labelKey: "th_st_rejected",
    badge: "bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border-rose-300 dark:border-rose-800",
  },
  draft: {
    labelKey: "th_st_draft",
    badge: "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-300 dark:border-slate-700",
  },
  pending_master: {
    labelKey: "th_st_pending_master",
    badge: "bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800",
  },
  pending_chief: {
    labelKey: "th_st_pending_chief",
    badge: "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-300 dark:border-amber-800",
  },
  pending_tn: {
    labelKey: "th_st_pending_tn",
    badge: "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-300 dark:border-amber-800",
  },
  pending_manager: {
    labelKey: "th_st_pending_manager",
    badge: "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border-indigo-300 dark:border-indigo-800",
  },
};

export default function TechHistoryPage() {
  return (
    <Suspense fallback={<HistoryFallback />}>
      <HistoryContent />
    </Suspense>
  );
}

function HistoryFallback() {
  const { t } = useI18nTheme();
  return (
    <div className="flex flex-col items-center justify-center h-screen gap-3 bg-slate-50 dark:bg-slate-950">
      <Loader2 className="size-9 animate-spin text-blue-600" />
      <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">{t("th_loading")}</span>
    </div>
  );
}

function HistoryContent() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const router = useRouter();
  const searchParams = useSearchParams();

  const shiftLabel = (type: string) =>
    type === "day" ? t("sh_day_cap") : t("sh_night_cap");

  const rawId = searchParams.get("machine_id") || searchParams.get("machine");
  const currentMachineId = rawId ? Number(rawId) : null;

  const [machines, setMachines] = useState<Machine[]>([]);
  const [historyData, setHistoryData] = useState<MachineTxkHistoryOut | null>(null);
  const [loadingMachines, setLoadingMachines] = useState(true);
  const [loadingHistory, setLoadingHistory] = useState(false);

  const [machineSearch, setMachineSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [yearFilter, setYearFilter] = useState<string>("all");
  const [txkTypeFilter, setTxkTypeFilter] = useState<string>("all");

  const [viewActModal, setViewActModal] = useState<ActDetailFull | null>(null);
  const [loadingActDetail, setLoadingActDetail] = useState(false);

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

  /* ═══════════════ 1. BARCHA TEXNIKALAR ═══════════════ */
  const loadMachines = async () => {
    try {
      setLoadingMachines(true);
      const data = await api.get<Machine[]>("/api/machines?active_only=true");
      const list = data || [];
      setMachines(list);

      if (!currentMachineId && list.length > 0) {
        router.replace(`/texnikatarixi?machine_id=${list[0].id}`);
      }
    } catch (err) {
      console.error("Mashinalarni yuklashda xato:", err);
    } finally {
      setLoadingMachines(false);
    }
  };

  useEffect(() => {
    loadMachines();
  }, []);

  /* ═══════════════ 2. TANLANGAN TEXNIKA TARIXI ═══════════════ */
  const loadMachineHistory = async (id: number) => {
    setLoadingHistory(true);
    try {
      const res = await api.get<MachineTxkHistoryOut>(`/api/machines/${id}/history`);
      setHistoryData(res);
    } catch (err) {
      console.error("Tarixni yuklashda xato:", err);
      setHistoryData(null);
    } finally {
      setLoadingHistory(false);
    }
  };

  useEffect(() => {
    if (currentMachineId) {
      loadMachineHistory(currentMachineId);
    }
  }, [currentMachineId]);

  const selectedMachine = useMemo(() => {
    return machines.find((m) => m.id === currentMachineId) || null;
  }, [machines, currentMachineId]);

  const availableYears = useMemo(() => {
    if (!historyData?.history) return [];
    const years = new Set(historyData.history.map((h) => new Date(h.act_date).getFullYear()).filter(Boolean));
    return Array.from(years).sort((a, b) => b - a);
  }, [historyData]);

  const availableTxkTypes = useMemo(() => {
    if (!historyData?.history) return [];
    return Array.from(new Set(historyData.history.map((h) => h.txk_type).filter(Boolean)));
  }, [historyData]);

  const filteredHistory = useMemo(() => {
    if (!historyData?.history) return [];
    return historyData.history.filter((item) => {
      if (statusFilter !== "all" && item.status !== statusFilter) return false;
      if (yearFilter !== "all" && new Date(item.act_date).getFullYear() !== Number(yearFilter)) return false;
      if (txkTypeFilter !== "all" && item.txk_type !== txkTypeFilter) return false;
      return true;
    });
  }, [historyData, statusFilter, yearFilter, txkTypeFilter]);

  const stats = useMemo(() => {
    const list = historyData?.history || [];
    const approved = list.filter((h) => h.status === "approved").length;
    const totalNorm = list
      .filter((h) => h.status === "approved")
      .reduce((sum, h) => sum + (h.total_norm_hours || 0), 0);

    return {
      totalActs: list.length,
      approved,
      totalNorm: Number(totalNorm.toFixed(1)),
    };
  }, [historyData]);

  const filteredMachines = useMemo(() => {
    const q = machineSearch.trim().toLowerCase();
    if (!q) return machines;
    return machines.filter(
      (m) =>
        m.garage_number.toLowerCase().includes(q) ||
        m.model.toLowerCase().includes(q) ||
        m.manufacturer.toLowerCase().includes(q)
    );
  }, [machines, machineSearch]);

  /* ═══════════════ AKT ICHKI ISHLARI (ALERT O'RNIGA MODAL BILAN) ═══════════════ */
  const openActDetailModal = async (actId: number) => {
    setLoadingActDetail(true);
    setViewActModal(null);
    try {
      const res = await api.get<ActDetailFull>(`/api/acts/${actId}`);
      setViewActModal(res);
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), t("th_err_act_detail"));
    } finally {
      setLoadingActDetail(false);
    }
  };

  if (loadingMachines && machines.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-9 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">{t("th_loading_machines")}</span>
      </div>
    );
  }

  // Ekranga to'liq moslashadi: 100dvh - header(68) - layout chekinishi(48/64) - footer(40) — jurnal/reglament bilan bir xil
  return (
    <div className="w-full flex flex-col text-xs gap-2.5 relative min-h-[calc(100dvh-140px)] lg:min-h-[420px] lg:h-[calc(100dvh-158px)] xl:h-[calc(100dvh-174px)] lg:overflow-hidden">
      
      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3 shrink-0">
        <div className="flex items-center gap-3">
          <div className="size-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shrink-0 shadow-md">
            <HistoryIcon className="size-5 text-blue-400 dark:text-white" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-slate-100 leading-tight">
              {t("th_title")}
            </h1>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 font-medium">
              {t("th_sub")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => router.push("/monitoring")}
            className="h-8.5 px-3 text-xs font-bold border-slate-200 dark:border-slate-700"
          >
            <ChevronLeftIcon className="size-3.5 mr-1" /> {t("th_btn_to_monitoring")}
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              if (currentMachineId) loadMachineHistory(currentMachineId);
            }}
            className="h-8.5 px-3 text-xs font-bold border-slate-200 dark:border-slate-700"
          >
            <RefreshCwIcon className={cn("size-3.5 mr-1 text-slate-600 dark:text-slate-300", loadingHistory && "animate-spin")} /> {t("btn_refresh")}
          </Button>
        </div>
      </div>

      {/* 2. ASOSIY MAYDON */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-2.5 min-h-0">
        
        {/* CHAP PANEL: TEXNIKALAR RO'YXATI */}
        <div className="lg:col-span-3 xl:col-span-3 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 min-h-0 max-h-[45dvh] lg:max-h-none">
          <div className="p-2.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/40 space-y-2 shrink-0">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 dark:text-slate-100 text-xs flex items-center gap-1.5">
                <TruckIcon className="size-3.5 text-blue-600 dark:text-blue-400" />
                {fmt(t("th_machines_title"), { n: machines.length })}
              </span>
            </div>
            <div className="relative">
              <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3 text-slate-400" />
              <Input
                value={machineSearch}
                onChange={(e) => setMachineSearch(e.target.value)}
                placeholder={t("th_search_garage_ph")}
                className="pl-7.5 h-8 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700"
              />
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-1.5 space-y-1">
            {filteredMachines.map((m) => {
              const isSelected = m.id === currentMachineId;

              return (
                <div
                  key={m.id}
                  onClick={() => router.push(`/texnikatarixi?machine_id=${m.id}`)}
                  className={cn(
                    "p-2.5 rounded-lg border transition-all cursor-pointer flex items-center justify-between gap-2",
                    isSelected
                      ? "bg-blue-50/80 dark:bg-blue-950/50 border-blue-500 shadow-xs"
                      : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700"
                  )}
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <Badge className="font-mono bg-slate-900 text-white text-xs px-2 py-0.5 shrink-0">
                      #{m.garage_number}
                    </Badge>
                    <div className="min-w-0">
                      <div className="font-bold text-slate-900 dark:text-slate-100 truncate text-[11.5px]">{m.model}</div>
                      <div className="text-[10px] text-slate-400 font-mono flex items-center gap-1">
                        <GaugeIcon className="size-2.5 text-blue-600 dark:text-blue-400" />
                        {m.moto_hours?.toLocaleString()} {t("th_mch")}
                      </div>
                    </div>
                  </div>

                  <ArrowRightIcon className={cn("size-3.5 shrink-0", isSelected ? "text-blue-600 dark:text-blue-400" : "text-slate-300 dark:text-slate-600")} />
                </div>
              );
            })}
          </div>
        </div>

        {/* O'NG PANEL: DALOLATNOMALAR TARIXI */}
        <div className="lg:col-span-9 xl:col-span-9 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 min-h-[420px] lg:min-h-0">
          {!selectedMachine ? (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-400 dark:text-slate-500">
              <TruckIcon className="size-16 mb-2 opacity-20" />
              <p className="text-xs">{t("th_pick_machine")}</p>
            </div>
          ) : (
            <>
              {/* PASPORT VA STATISTIKA */}
              <div className="px-4 py-3 border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/40 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shrink-0">
                <div className="flex items-center gap-3">
                  <Badge className="font-mono bg-slate-900 text-white text-sm px-3 py-1 font-bold">
                    #{selectedMachine.garage_number}
                  </Badge>
                  <div>
                    <h2 className="font-bold text-slate-900 dark:text-slate-100 text-sm">
                      {selectedMachine.manufacturer} {selectedMachine.model}
                    </h2>
                    <div className="flex items-center gap-3 text-[11px] text-slate-500 dark:text-slate-400 font-mono mt-0.5">
                      <span>
                        {t("th_current_reading")}{" "}
                        <strong className="text-blue-700 dark:text-blue-300">
                          {selectedMachine.moto_hours?.toLocaleString()} {t("th_mch")}
                        </strong>
                      </span>
                      <span>•</span>
                      <span>
                        {t("th_location")}{" "}
                        <strong className="text-slate-700 dark:text-slate-200">
                          {selectedMachine.location || t("th_default_location")}
                        </strong>
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 px-3 py-1 rounded-lg text-center shadow-xs">
                    <span className="text-[9.5px] uppercase font-bold text-slate-400 block leading-tight">{t("th_stat_total")}</span>
                    <span className="text-xs font-black font-mono text-slate-900 dark:text-slate-100">
                      {fmt(t("th_n_pcs"), { n: stats.totalActs })}
                    </span>
                  </div>
                  <div className="bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-3 py-1 rounded-lg text-center shadow-xs">
                    <span className="text-[9.5px] uppercase font-bold text-emerald-700 dark:text-emerald-300 block leading-tight">{t("th_stat_approved")}</span>
                    <span className="text-xs font-black font-mono text-emerald-800 dark:text-emerald-200">
                      {fmt(t("th_n_pcs"), { n: stats.approved })}
                    </span>
                  </div>
                  <div className="bg-blue-50 dark:bg-blue-950/60 border border-blue-200 dark:border-blue-800 px-3 py-1 rounded-lg text-center shadow-xs">
                    <span className="text-[9.5px] uppercase font-bold text-blue-700 dark:text-blue-300 block leading-tight">{t("th_stat_norm")}</span>
                    <span className="text-xs font-black font-mono text-blue-800 dark:text-blue-200">
                      +{stats.totalNorm}{t("th_h_suffix")}
                    </span>
                  </div>
                </div>
              </div>

              {/* FILTRLAR */}
              <div className="p-2.5 border-b border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-900 flex items-center justify-between gap-2 flex-wrap shrink-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-[11px] font-bold text-slate-500 dark:text-slate-400 flex items-center gap-1">
                    <FilterIcon className="size-3 text-blue-600 dark:text-blue-400" /> {t("th_filter_lbl")}
                  </span>

                  <Select value={yearFilter} onValueChange={setYearFilter}>
                    <SelectTrigger className="w-28 h-8 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                      <SelectValue placeholder={t("th_year_ph")} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">{t("th_all_years")}</SelectItem>
                      {availableYears.map((y) => (
                        <SelectItem key={y} value={String(y)}>{fmt(t("th_year_suffix"), { y })}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>

                  <Select value={txkTypeFilter} onValueChange={setTxkTypeFilter}>
                    <SelectTrigger className="w-32 h-8 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                      <SelectValue placeholder={t("th_txk_type_ph")} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">{t("th_all_txk")}</SelectItem>
                      {availableTxkTypes.map((tp) => (
                        <SelectItem key={tp} value={tp}>{tp}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>

                  <Select value={statusFilter} onValueChange={setStatusFilter}>
                    <SelectTrigger className="w-36 h-8 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                      <SelectValue placeholder={t("th_status_ph")} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">{t("jh_all_statuses")}</SelectItem>
                      <SelectItem value="approved">{t("th_f_approved")}</SelectItem>
                      <SelectItem value="rejected">{t("th_f_rejected")}</SelectItem>
                      <SelectItem value="draft">{t("th_st_draft")}</SelectItem>
                    </SelectContent>
                  </Select>

                  {(yearFilter !== "all" || txkTypeFilter !== "all" || statusFilter !== "all") && (
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => { setYearFilter("all"); setTxkTypeFilter("all"); setStatusFilter("all"); }}
                      className="h-8 text-[11px] text-slate-600 dark:text-slate-300 px-2 border-slate-200 dark:border-slate-700"
                    >
                      <XIcon className="size-3 mr-1" /> {t("btn_clear")}
                    </Button>
                  )}
                </div>

                <Badge variant="outline" className="font-mono text-[10.5px] bg-slate-50 dark:bg-slate-800 dark:text-slate-200 dark:border-slate-700">
                  {fmt(t("th_acts_count"), { n: filteredHistory.length })}
                </Badge>
              </div>

              {/* JADVAL */}
              <div className="flex-1 overflow-y-auto p-3">
                {loadingHistory ? (
                  <div className="py-20 text-center text-slate-400 dark:text-slate-500">
                    <Loader2 className="size-8 animate-spin mx-auto text-blue-600 mb-2" />
                    {t("th_loading_history")}
                  </div>
                ) : filteredHistory.length === 0 ? (
                  <div className="p-16 text-center text-slate-400 dark:text-slate-500 border border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-800/30 space-y-2">
                    <FileCheckIcon className="size-10 mx-auto opacity-30" />
                    <p className="font-bold text-slate-700 dark:text-slate-200 text-xs">{t("th_empty_title")}</p>
                    <p className="text-[11px] text-slate-400 dark:text-slate-500">{t("th_empty_sub")}</p>
                  </div>
                ) : (
                  <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden bg-white dark:bg-slate-900 shadow-2xs">
                    <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                      <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                        <tr>
                          <th className="py-2.5 px-3 w-12 text-center">{t("col_num")}</th>
                          <th className="py-2.5 px-3 min-w-[140px]">{t("th_col_act_no")}</th>
                          <th className="py-2.5 px-3 w-28">{t("th_col_date_shift")}</th>
                          <th className="py-2.5 px-3 w-24 text-center">{t("th_col_txk_type")}</th>
                          <th className="py-2.5 px-3 w-24 text-right">{t("th_col_moto")}</th>
                          <th className="py-2.5 px-3 w-24 text-center">{t("th_col_items")}</th>
                          <th className="py-2.5 px-3 w-24 text-center">{t("th_col_norm")}</th>
                          <th className="py-2.5 px-3 w-36 text-center">{t("th_col_status")}</th>
                          <th className="py-2.5 px-3 w-20 text-right">{t("col_actions")}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                        {filteredHistory.map((act, index) => {
                          const statusMeta = STATUS_CONFIG[act.status] || STATUS_CONFIG.draft;

                          return (
                            <tr key={act.act_id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors">
                              <td className="py-2.5 px-3 text-center text-slate-400 dark:text-slate-500 font-mono text-[11px]">{index + 1}</td>
                              <td className="py-2.5 px-3 font-mono font-bold text-slate-900 dark:text-slate-100">{act.act_number}</td>
                              <td className="py-2.5 px-3 text-slate-700 dark:text-slate-200">
                                <div>{act.act_date}</div>
                                <div className="text-[10px] text-slate-400">{shiftLabel(act.shift_type)}</div>
                              </td>
                              <td className="py-2.5 px-3 text-center">
                                <Badge variant="outline" className="font-mono font-bold text-[10px] bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800 px-2">
                                  {act.txk_type}
                                </Badge>
                              </td>
                              <td className="py-2.5 px-3 text-right font-mono font-bold text-slate-800 dark:text-slate-100">
                                {act.moto_hours?.toLocaleString()} m/ch
                              </td>
                              <td className="py-2.5 px-3 text-center font-bold text-slate-700 dark:text-slate-200">
                                {fmt(t("th_n_pcs"), { n: act.items_performed })}
                              </td>
                              <td className="py-2.5 px-3 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">
                                +{act.total_norm_hours}{t("th_h_suffix")}
                              </td>
                              <td className="py-2.5 px-3 text-center">
                                <Badge variant="outline" className={cn("text-[10px] font-bold border px-1.5 py-0.5", statusMeta.badge)}>
                                  {t(statusMeta.labelKey)}
                                </Badge>
                              </td>
                              <td className="py-2.5 px-3 text-right">
                                <Button
                                  size="sm"
                                  onClick={() => openActDetailModal(act.act_id)}
                                  disabled={loadingActDetail}
                                  className="h-6.5 px-2 bg-slate-900 hover:bg-slate-800 dark:bg-slate-700 dark:hover:bg-slate-600 text-white font-bold text-[10px]"
                                  title={t("th_tip_view_act")}
                                >
                                  <EyeIcon className="size-3 mr-1" /> {t("th_btn_view")}
                                </Button>
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>

      {/* ═══════════ AKT TAFSILOTLARI MODALI (QARZ BELGISI BILAN) ═══════════ */}
      {viewActModal && (
        <Dialog open onOpenChange={() => setViewActModal(null)}>
          {/* ⚠️ [&>button]:hidden qo'yildi: noqulay suzuvchi X tugmasi yo'qotildi! */}
          <DialogContent className="max-w-3xl max-h-[85vh] overflow-y-auto p-6 rounded-2xl text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 [&>button]:hidden shadow-2xl">
            <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-3">
              <div className="flex items-center justify-between">
                <Badge className="bg-slate-900 text-white font-mono text-xs px-2.5 py-0.5">
                  #{viewActModal.garage_number} — {viewActModal.txk_type}
                </Badge>
                <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400 text-xs">
                  {fmt(t("th_modal_total"), { n: viewActModal.total_norm_hours })}
                </span>
              </div>
              <DialogTitle className="text-sm font-bold text-slate-900 dark:text-slate-100 pt-1.5">
                {t("th_modal_act_title")} {viewActModal.act_number}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-500 dark:text-slate-400">
                {fmt(t("th_modal_date"), {
                  date: viewActModal.act_date,
                  shift: shiftLabel(viewActModal.shift_type),
                })}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3 py-2">
              <span className="font-bold text-slate-800 dark:text-slate-100 text-xs block">
                {fmt(t("th_modal_works_title"), { n: viewActModal.items?.length || 0 })}
              </span>

              <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden max-h-64 overflow-y-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 font-bold text-slate-600 dark:text-slate-300 sticky top-0">
                    <tr>
                      <th className="py-2 px-3 w-10 text-center">{t("col_num")}</th>
                      <th className="py-2 px-3">{t("col_work")}</th>
                      <th className="py-2 px-3 w-32">{t("col_worker")}</th>
                      <th className="py-2 px-3 w-20 text-center">{t("col_norm")}</th>
                      <th className="py-2 px-3 w-24 text-center">{t("th_col_status")}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {(viewActModal.items || []).map((it, i) => (
                      <tr key={it.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/50">
                        <td className="py-2 px-3 text-center font-mono text-slate-400">{i + 1}</td>
                        <td className="py-2 px-3 font-medium text-slate-900 dark:text-slate-100">
                          <span className="font-bold text-blue-700 dark:text-blue-400 font-mono mr-1">[{it.item_number}]</span>
                          {it.work_name}
                          {it.is_carryover && (
                            <span className="inline-block ml-1.5 text-[9px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1 py-0.2 rounded">
                              Oldingi TXK qarzi ({it.txk_type || viewActModal.txk_type})
                            </span>
                          )}
                        </td>
                        <td className="py-2 px-3 text-slate-600 dark:text-slate-300">{it.worker_name || "—"}</td>
                        <td className="py-2 px-3 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">+{it.norm_hours}{t("th_h_suffix")}</td>
                        <td className="py-2 px-3 text-center">
                          {it.result === "performed" ? (
                            <span className="text-emerald-700 dark:text-emerald-400 font-bold text-[10px]">{t("th_performed")}</span>
                          ) : (
                            <span className="text-rose-700 dark:text-rose-400 font-bold text-[10px]">{t("th_skipped")}</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {viewActModal.unperformed_summary && (
                <div className="p-2.5 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-900 rounded-xl text-xs text-rose-800 dark:text-rose-300 flex items-start gap-1.5">
                  <AlertTriangleIcon className="size-3.5 text-rose-600 dark:text-rose-400 mt-0.5 shrink-0" />
                  <span>
                    <strong>{t("th_unperformed_lbl")}</strong> {viewActModal.unperformed_summary}
                  </span>
                </div>
              )}
            </div>

            <DialogFooter className="border-t border-slate-100 dark:border-slate-800 pt-3">
              <Button onClick={() => setViewActModal(null)} className="bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white font-bold h-8 px-5">
                {t("btn_close")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MARKAZIY XABARLAR MODALI (ALERT O'RNIGA) ═══════════ */}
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