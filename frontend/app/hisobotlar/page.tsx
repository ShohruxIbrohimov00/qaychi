"use client";

import { useEffect, useMemo, useState, useCallback } from "react";
import {
  BarChart3, UsersIcon, RefreshCwIcon, Loader2, CheckCircle2Icon,
  UserIcon, TrendingUpIcon, ClockIcon, AwardIcon, CrownIcon,
  BriefcaseIcon, FileSpreadsheetIcon, CalendarDaysIcon,
  ShieldCheckIcon, ArrowUpRightIcon, CheckCheckIcon,
  XCircleIcon, AlertTriangleIcon, WrenchIcon, LayersIcon
} from "lucide-react";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { getSession } from "@/services/auth";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
interface Brigade {
  id: number;
  name: string;
  leader_id?: number | null;
  leader_name?: string | null;
  workers_count?: number;
}

interface Worker {
  id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  rank?: number;
}

interface MonthlyReportShiftRow {
  id: number;
  shift_date: string;
  shift_type: "day" | "night";
  workers_count: number;
  norm_hours: number;
  bonus_amount?: number | null;
  note?: string | null;
}

interface MonthlyWorkerSummary {
  id: number;
  worker_id: number;
  tabel_number: string;
  full_name: string;
  shifts_count: number;
  machines_count: number;
  items_count: number;
  norm_hours: number;
  bonus_amount?: number | null;
}

interface MonthlyBrigadeReportOut {
  id: number;
  year: number;
  month: number;
  brigade_id: number;
  brigade_name?: string | null;
  avg_workers_count: number;
  total_norm_hours: number;
  plan_norm_hours?: number | null;
  completion_percentage?: number | null;
  coefficient?: number | null;
  bonus_percentage?: number | null;
  total_bonus_amount?: number | null;
  status: "draft" | "calculated" | "approved";
  calculated_at?: string | null;
  approved_at?: string | null;
  shift_rows?: MonthlyReportShiftRow[];
  worker_rows?: MonthlyWorkerSummary[];
}

interface WorkerWorkLineOut {
  work_date: string;
  shift_type: "day" | "night";
  garage_number: string;
  item_number?: string | null;
  work_name: string;
  norm_hours: number;
}

interface WorkerMonthlyReportOut {
  worker_id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  year: number;
  month: number;
  shifts_count: number;
  machines: string[];
  items_count: number;
  total_norm_hours: number;
  works: WorkerWorkLineOut[];
}

const MONTHS_UZ = [
  "Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun",
  "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"
];

const MONTHS_RU = [
  "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
  "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
];

export default function HisobotlarPage() {
  const { t, locale } = useI18nTheme();
  const now = new Date();
  const monthsList = locale === "ru" ? MONTHS_RU : MONTHS_UZ;

  const [selectedYear, setSelectedYear] = useState<number>(now.getFullYear());
  const [selectedMonth, setSelectedMonth] = useState<number>(now.getMonth() + 1);
  const [selectedBrigadeId, setSelectedBrigadeId] = useState<string>("all");

  const [activeTab, setActiveTab] = useState<"workers" | "shifts" | "personal">("workers");

  const [brigades, setBrigades] = useState<Brigade[]>([]);
  const [reports, setReports] = useState<MonthlyBrigadeReportOut[]>([]);
  const [loadingReports, setLoadingReports] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [approving, setApproving] = useState(false);

  const [workers, setWorkers] = useState<Worker[]>([]);
  const [workersLoading, setWorkersLoading] = useState(false);

  const [selectedWorkerId, setSelectedWorkerId] = useState<string>("");
  const [workerSummary, setWorkerSummary] = useState<WorkerMonthlyReportOut | null>(null);
  const [loadingWorker, setLoadingWorker] = useState(false);

  const [userRole, setUserRole] = useState<string>("manager");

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

  /* ═══════════════ 1. BRIGADALARNI YUKLASH ═══════════════ */
  useEffect(() => {
    let cancelled = false;
    const fetchBrigades = async () => {
      try {
        const data = await api.get<Brigade[]>("/api/brigades?active_only=true");
        if (!cancelled) setBrigades(data || []);
      } catch (err) {
        console.error("Brigadalarni yuklash xatosi:", err);
      }
    };
    fetchBrigades();
    return () => { cancelled = true; };
  }, []);

  /* ═══════════════ 2. ISHCHILARNI YUKLASH ═══════════════ */
  useEffect(() => {
    let cancelled = false;
    const fetchWorkers = async () => {
      setWorkersLoading(true);
      setSelectedWorkerId("");
      setWorkerSummary(null);

      try {
        let url = "/api/workers?active_only=true&field_workers_only=true";
        if (selectedBrigadeId !== "all") {
          url += `&brigade_id=${encodeURIComponent(selectedBrigadeId)}`;
        }
        const data = await api.get<Worker[]>(url);
        if (!cancelled) setWorkers(Array.isArray(data) ? data : []);
      } catch (err) {
        console.error("Ishchilarni yuklash xatosi:", err);
        if (!cancelled) setWorkers([]);
      } finally {
        if (!cancelled) setWorkersLoading(false);
      }
    };
    fetchWorkers();
    return () => { cancelled = true; };
  }, [selectedBrigadeId]);

  /* ═══════════════ 3. MAVJUD HISOBOTLARNI O'QISH (GET) ═══════════════ */
  const loadExistingReports = useCallback(async () => {
    setLoadingReports(true);
    try {
      let url = `/api/reports/brigade?year=${selectedYear}&month=${selectedMonth}`;
      if (selectedBrigadeId !== "all") {
        url += `&brigade_id=${selectedBrigadeId}`;
      }
      const data = await api.get<any[]>(url);

      if (data && data.length > 0) {
        const fullReports = await Promise.all(
          data.map((r) => api.get<MonthlyBrigadeReportOut>(`/api/reports/brigade/${r.id}`))
        );
        setReports(fullReports);
      } else {
        setReports([]);
      }
    } catch (err) {
      console.warn("Mavjud hisobotlarni olishda xato:", err);
      setReports([]);
    } finally {
      setLoadingReports(false);
    }
  }, [selectedYear, selectedMonth, selectedBrigadeId]);

  useEffect(() => {
    loadExistingReports();
  }, [loadExistingReports]);

  /* ═══════════════ 4. QAYTA HISOBLASH (GENERATE) ═══════════════ */
  const handleGenerateReports = async () => {
    if (brigades.length === 0) return;
    setGenerating(true);

    try {
      if (selectedBrigadeId !== "all") {
        const res = await api.post<MonthlyBrigadeReportOut>(
          "/api/reports/brigade/generate",
          {
            year: Number(selectedYear),
            month: Number(selectedMonth),
            brigade_id: Number(selectedBrigadeId),
            keep_manual: true,
          }
        );
        setReports(res ? [res] : []);
        showNotice("success", "Muvaffaqiyatli!", "Brigada oylik hisoboti to'liq qayta hisoblab chiqildi.");
      } else {
        const results = await Promise.allSettled(
          brigades.map((b) =>
            api.post<MonthlyBrigadeReportOut>("/api/reports/brigade/generate", {
              year: Number(selectedYear),
              month: Number(selectedMonth),
              brigade_id: b.id,
              keep_manual: true,
            })
          )
        );

        const allReports = results
          .filter(
            (r): r is PromiseFulfilledResult<MonthlyBrigadeReportOut> =>
              r.status === "fulfilled" && Boolean(r.value)
          )
          .map((r) => r.value);

        setReports(allReports);
        showNotice("success", "Muvaffaqiyatli!", `Barcha ${allReports.length} ta brigada hisobotlari yangilandi.`);
      }
    } catch (err: any) {
      showNotice("error", "Xatolik", err?.response?.data?.detail || err?.message || "Hisobotni qayta hisoblashda xatolik yuz berdi.");
    } finally {
      setGenerating(false);
    }
  };

  /* ═══════════════ 5. HISOBOTNI TASDIQLASH (APPROVE) ═══════════════ */
  const handleApproveReport = async (reportId: number) => {
    setApproving(true);
    try {
      await api.post(`/api/reports/brigade/${reportId}/action`, { action: "approve" });
      showNotice("success", "Tasdiqlandi!", "Oylik hisobot rasman tasdiqlandi va qulflab qo'yildi.");
      await loadExistingReports();
    } catch (err: any) {
      showNotice("error", "Xatolik", err?.response?.data?.detail || err?.message || "Tasdiqlashda xatolik yuz berdi.");
    } finally {
      setApproving(false);
    }
  };

  /* ═══════════════ 6. TANLANGAN XODIMNING HISOBOTI ═══════════════ */
  useEffect(() => {
    let cancelled = false;
    if (!selectedWorkerId) {
      setWorkerSummary(null);
      setLoadingWorker(false);
      return;
    }

    const fetchWorkerSummary = async () => {
      setLoadingWorker(true);
      setWorkerSummary(null);
      try {
        const result = await api.get<WorkerMonthlyReportOut>(
          `/api/reports/workers/${selectedWorkerId}?year=${selectedYear}&month=${selectedMonth}`
        );
        if (!cancelled) setWorkerSummary(result);
      } catch (err) {
        console.error("Xodim hisobotini olish xatosi:", err);
        if (!cancelled) setWorkerSummary(null);
      } finally {
        if (!cancelled) setLoadingWorker(false);
      }
    };

    fetchWorkerSummary();
    return () => { cancelled = true; };
  }, [selectedWorkerId, selectedYear, selectedMonth]);

  /* ═══════════════ 7. EXCEL YUKLAB OLISH ═══════════════ */
  const handleExportExcel = async (reportId: number, bName: string) => {
    try {
      const token = api.getToken() || "";
      const res = await fetch(`/api/reports/brigade/${reportId}/export/excel`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error("Excel faylini yuklashda xatolik");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Brigada_Hisoboti_${bName}_${selectedYear}_${selectedMonth}.xlsx`;
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (e: any) {
      showNotice("error", "Eksport xatosi", e.message || "Excel faylini yuklab bo'lmadi.");
    }
  };

  /* ═══════════════ AGGREGATSIYA QILINGAN METRIKALAR ═══════════════ */
  const currentBrigade = useMemo(() => {
    return selectedBrigadeId === "all" ? null : brigades.find((b) => String(b.id) === selectedBrigadeId);
  }, [brigades, selectedBrigadeId]);

  const summaryStats = useMemo(() => {
    const totalNorm = reports.reduce((sum, r) => sum + (Number(r.total_norm_hours) || 0), 0);
    const totalPlan = reports.reduce((sum, r) => sum + (Number(r.plan_norm_hours) || 0), 0);
    const totalBonus = reports.reduce((sum, r) => sum + (Number(r.total_bonus_amount) || 0), 0);
    const avgPercent = totalPlan > 0 ? Math.round((totalNorm / totalPlan) * 100) : 0;
    
    const bonusList = reports.filter((r) => r.bonus_percentage !== null && r.bonus_percentage !== undefined);
    const avgBonusPercent = bonusList.length > 0 
      ? Math.round(bonusList.reduce((s, r) => s + (r.bonus_percentage || 0), 0) / bonusList.length) 
      : 0;

    return {
      totalNorm: Number(totalNorm.toFixed(1)),
      totalPlan: Number(totalPlan.toFixed(1)),
      totalBonus: Number(totalBonus.toFixed(1)),
      avgPercent,
      avgBonusPercent,
    };
  }, [reports]);

  // Barcha brigadalardan yig'ilgan xodimlar reytingi
  const allWorkersRanked = useMemo(() => {
    const list: (MonthlyWorkerSummary & { brigadeName: string })[] = [];
    reports.forEach((r) => {
      (r.worker_rows || []).forEach((w) => {
        list.push({ ...w, brigadeName: r.brigade_name || "Brigada" });
      });
    });
    return list.sort((a, b) => (b.norm_hours || 0) - (a.norm_hours || 0));
  }, [reports]);

  // Barcha smenalarning oylik ro'yxati
  const allShiftsList = useMemo(() => {
    const list: (MonthlyReportShiftRow & { brigadeName: string })[] = [];
    reports.forEach((r) => {
      (r.shift_rows || []).forEach((s) => {
        list.push({ ...s, brigadeName: r.brigade_name || "Brigada" });
      });
    });
    return list.sort((a, b) => new Date(b.shift_date).getTime() - new Date(a.shift_date).getTime());
  }, [reports]);

  const canApprove = userRole === "manager" || userRole === "admin" || userRole === "accountant";

  return (
    <div className="mx-auto max-w-[1700px] space-y-4 p-3 sm:p-5 text-xs pb-16">
      
      {/* 1. YUQORI HEADER */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-900 dark:bg-blue-600 text-white shadow-md shrink-0">
            <BarChart3 className="size-5" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-white leading-tight">
              Oylik hisobot va Me'yor-soat tahlili
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Tasdiqlangan dalolatnomalar asosida brigada va chilangarlar me'yor-soat hisob-kitobi
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          {reports.length > 0 && selectedBrigadeId !== "all" && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => handleExportExcel(reports[0].id, reports[0].brigade_name || "Brigada")}
              className="h-9 px-3 text-xs bg-white dark:bg-slate-900 text-emerald-700 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800 hover:bg-emerald-50 dark:hover:bg-emerald-950/50 font-bold"
            >
              <FileSpreadsheetIcon className="mr-1.5 size-4 text-emerald-600 dark:text-emerald-400" /> Excelga yuklash
            </Button>
          )}

          <Button
            onClick={handleGenerateReports}
            disabled={generating || brigades.length === 0}
            className="h-9 bg-blue-600 px-4 hover:bg-blue-700 text-white font-bold shadow-sm"
          >
            {generating ? <Loader2 className="mr-2 size-4 animate-spin" /> : <RefreshCwIcon className="mr-2 size-3.5" />}
            {generating ? "Qayta hisoblanmoqda..." : "Qayta hisoblash"}
          </Button>
        </div>
      </div>

      {/* 2. FILTRLAR VA METRIKALAR */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-3.5">
        
        {/* Filtrlar paneli */}
        <Card className="lg:col-span-4 border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3.5 shadow-sm rounded-xl flex flex-col justify-between">
          <div className="space-y-3">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block">
              Hisobot davri va brigada
            </span>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="mb-1 block text-[10.5px] font-semibold text-slate-600 dark:text-slate-400">Yil</label>
                <Select value={String(selectedYear)} onValueChange={(v) => setSelectedYear(Number(v))}>
                  <SelectTrigger className="h-8.5 text-xs font-bold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {[2024, 2025, 2026, 2027].map((y) => (
                      <SelectItem key={y} value={String(y)}>{y}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <label className="mb-1 block text-[10.5px] font-semibold text-slate-600 dark:text-slate-400">Oy</label>
                <Select value={String(selectedMonth)} onValueChange={(v) => setSelectedMonth(Number(v))}>
                  <SelectTrigger className="h-8.5 text-xs font-bold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {monthsList.map((m, i) => (
                      <SelectItem key={m} value={String(i + 1)}>{m}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div>
              <label className="mb-1 block text-[10.5px] font-semibold text-slate-600 dark:text-slate-400">Brigada</label>
              <Select value={selectedBrigadeId} onValueChange={setSelectedBrigadeId}>
                <SelectTrigger className="h-8.5 text-xs font-bold bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Barcha brigadalar jamlanmasi</SelectItem>
                  {brigades.map((b) => (
                    <SelectItem key={b.id} value={String(b.id)}>{b.name}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {currentBrigade?.leader_name && (
            <div className="flex items-center gap-2.5 rounded-lg border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/60 p-2 mt-2">
              <CrownIcon className="size-4 text-amber-700 shrink-0" />
              <div className="truncate">
                <span className="text-[10px] text-amber-800 dark:text-amber-300 font-bold block">Brigadir</span>
                <span className="text-xs font-bold text-amber-950 dark:text-white truncate block">{currentBrigade.leader_name}</span>
              </div>
            </div>
          )}
        </Card>

        {/* 4 ta Statistika kartasi */}
        <div className="lg:col-span-8 grid grid-cols-2 sm:grid-cols-4 gap-3">
          <StatCard
            icon={<UsersIcon className="size-4" />}
            label="Ishchilar soni"
            value={workersLoading ? "..." : (selectedBrigadeId === "all" ? workers.length : currentBrigade?.workers_count || workers.length)}
            suffix="kishi"
            color="slate"
          />
          <StatCard
            icon={<TrendingUpIcon className="size-4" />}
            label="Bajarilgan me'yor"
            value={summaryStats.totalNorm}
            suffix="soat"
            color="purple"
          />
          <StatCard
            icon={<ClockIcon className="size-4" />}
            label="Reja ko'rsatkichi"
            value={summaryStats.totalPlan}
            suffix="soat"
            color="blue"
          />
          <StatCard
            icon={<AwardIcon className="size-4" />}
            label="O'rtacha mukofot"
            value={summaryStats.avgBonusPercent}
            suffix="%"
            color="emerald"
          />
        </div>
      </div>

      {/* 3. TIZIM ICHKI TABLARI (REYTINQ / SMENALAR / CHILANGAR DOSYESI) */}
      <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-2">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveTab("workers")}
            className={cn(
              "px-3.5 py-1.5 rounded-lg font-bold text-xs transition-all flex items-center gap-1.5",
              activeTab === "workers" 
                ? "bg-slate-900 text-white dark:bg-blue-600 shadow-sm" 
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800"
            )}
          >
            <UsersIcon className="size-3.5" />
            <span>Chilangarlar reytingi ({allWorkersRanked.length})</span>
          </button>

          <button
            onClick={() => setActiveTab("shifts")}
            className={cn(
              "px-3.5 py-1.5 rounded-lg font-bold text-xs transition-all flex items-center gap-1.5",
              activeTab === "shifts" 
                ? "bg-slate-900 text-white dark:bg-blue-600 shadow-sm" 
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800"
            )}
          >
            <CalendarDaysIcon className="size-3.5" />
            <span>Smenalar bo'yicha dinamika ({allShiftsList.length})</span>
          </button>

          <button
            onClick={() => setActiveTab("personal")}
            className={cn(
              "px-3.5 py-1.5 rounded-lg font-bold text-xs transition-all flex items-center gap-1.5",
              activeTab === "personal" 
                ? "bg-slate-900 text-white dark:bg-blue-600 shadow-sm" 
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800"
            )}
          >
            <UserIcon className="size-3.5" />
            <span>Chilangar shaxsiy tahlili</span>
          </button>
        </div>

        {/* Hisobotni tasdiqlash holati */}
        {reports.length > 0 && selectedBrigadeId !== "all" && (
          <div className="flex items-center gap-2">
            <Badge
              variant="outline"
              className={cn("text-[10.5px] font-bold px-2 py-0.5",
                reports[0].status === "approved"
                  ? "bg-emerald-50 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 border-emerald-300"
                  : "bg-amber-50 dark:bg-amber-950 text-amber-800 dark:text-amber-300 border-amber-300"
              )}
            >
              {reports[0].status === "approved" ? "✓ Rasman tasdiqlangan" : "Hisoblangan (Tasdiqlanmagan)"}
            </Badge>

            {reports[0].status !== "approved" && canApprove && (
              <Button
                size="sm"
                onClick={() => handleApproveReport(reports[0].id)}
                disabled={approving}
                className="h-8 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm flex items-center gap-1"
              >
                {approving ? <Loader2 className="size-3 animate-spin" /> : <ShieldCheckIcon className="size-3.5" />}
                Oylik hisobotni tasdiqlash
              </Button>
            )}
          </div>
        )}
      </div>

      {/* 4. ASOSIY TAB MAZMUNI */}

      {/* TAB 1: CHILANGARLAR REYTINGI JADVALI */}
      {activeTab === "workers" && (
        <Card className="border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm rounded-xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                <tr>
                  <th className="py-2.5 px-3 w-12 text-center">O'rin</th>
                  <th className="py-2.5 px-3 w-28">Tabel №</th>
                  <th className="py-2.5 px-3 min-w-[200px]">F.I.SH (Chilangar)</th>
                  <th className="py-2.5 px-3 w-36">Brigada</th>
                  <th className="py-2.5 px-3 w-28 text-center">Ishlagan smenasi</th>
                  <th className="py-2.5 px-3 w-32 text-center">Texnikalar soni</th>
                  <th className="py-2.5 px-3 w-28 text-center">Punktlar</th>
                  <th className="py-2.5 px-3 w-36 text-center">Bajarilgan me'yor</th>
                  <th className="py-2.5 px-3 w-28 text-right">Amal</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {loadingReports ? (
                  <tr>
                    <td colSpan={9} className="py-16 text-center text-slate-400">
                      <Loader2 className="size-6 animate-spin mx-auto text-blue-600 mb-1" />
                      Hisobotlar yuklanmoqda...
                    </td>
                  </tr>
                ) : allWorkersRanked.length === 0 ? (
                  <tr>
                    <td colSpan={9} className="py-16 text-center text-slate-400 space-y-1">
                      <p>Ushbu oy uchun chilangarlar bo'yicha me'yor-soat yozuvlari mavjud emas</p>
                      <p className="text-[11px] text-blue-600 dark:text-blue-400 font-medium">"Qayta hisoblash" tugmasini bosing</p>
                    </td>
                  </tr>
                ) : (
                  allWorkersRanked.map((w, idx) => (
                    <tr key={`${w.worker_id}-${idx}`} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 text-center font-mono font-bold">
                        {idx === 0 ? (
                          <span className="inline-flex size-5 items-center justify-center rounded-full bg-amber-400 text-slate-900 font-bold text-[10px]">1</span>
                        ) : idx === 1 ? (
                          <span className="inline-flex size-5 items-center justify-center rounded-full bg-slate-300 text-slate-900 font-bold text-[10px]">2</span>
                        ) : idx === 2 ? (
                          <span className="inline-flex size-5 items-center justify-center rounded-full bg-amber-700 text-white font-bold text-[10px]">3</span>
                        ) : (
                          <span className="text-slate-400">{idx + 1}</span>
                        )}
                      </td>
                      <td className="py-3 px-3 font-mono font-bold text-slate-700 dark:text-slate-300">#{w.tabel_number}</td>
                      <td className="py-3 px-3 font-bold text-slate-900 dark:text-white">{w.full_name}</td>
                      <td className="py-3 px-3 text-slate-600 dark:text-slate-400">{w.brigadeName}</td>
                      <td className="py-3 px-3 text-center font-mono">{w.shifts_count} ta</td>
                      <td className="py-3 px-3 text-center font-mono font-semibold text-blue-600 dark:text-blue-400">{w.machines_count} ta</td>
                      <td className="py-3 px-3 text-center font-mono">{w.items_count} ta</td>
                      <td className="py-3 px-3 text-center font-mono font-black text-emerald-700 dark:text-emerald-400 text-sm">
                        +{w.norm_hours} h
                      </td>
                      <td className="py-3 px-3 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setSelectedWorkerId(String(w.worker_id));
                            setActiveTab("personal");
                          }}
                          className="h-7 px-2 text-[11px] text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-950 font-bold"
                        >
                          Tahlil <ArrowUpRightIcon className="size-3 ml-0.5" />
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* TAB 2: SMENALAR BO'YICHA KUNLIK TAQSIMOT */}
      {activeTab === "shifts" && (
        <Card className="border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm rounded-xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                <tr>
                  <th className="py-2.5 px-3 w-12 text-center">№</th>
                  <th className="py-2.5 px-3 w-32">Smena sanasi</th>
                  <th className="py-2.5 px-3 w-28">Smena turi</th>
                  <th className="py-2.5 px-3 w-36">Brigada</th>
                  <th className="py-2.5 px-3 w-32 text-center">Ishchilar soni</th>
                  <th className="py-2.5 px-3 w-36 text-center">Bajarilgan me'yor</th>
                  <th className="py-2.5 px-3 min-w-[200px]">Izoh</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {allShiftsList.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-16 text-center text-slate-400">
                      Ushbu oyda smenalar bo'yicha me'yor-soat yozuvlari topilmadi
                    </td>
                  </tr>
                ) : (
                  allShiftsList.map((s, idx) => (
                    <tr key={`${s.shift_date}-${s.shift_type}-${idx}`} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 text-center font-mono text-slate-400">{idx + 1}</td>
                      <td className="py-3 px-3 font-mono font-bold text-slate-800 dark:text-slate-200">{s.shift_date}</td>
                      <td className="py-3 px-3">
                        <Badge variant="outline" className={cn("text-[10px] font-bold", s.shift_type === "day" ? "bg-amber-50 text-amber-800 border-amber-200" : "bg-indigo-50 text-indigo-800 border-indigo-200")}>
                          {s.shift_type === "day" ? "Kunduzgi" : "Tungi"}
                        </Badge>
                      </td>
                      <td className="py-3 px-3 font-medium text-slate-700 dark:text-slate-300">{s.brigadeName}</td>
                      <td className="py-3 px-3 text-center font-mono font-semibold">{s.workers_count} kishi</td>
                      <td className="py-3 px-3 text-center font-mono font-black text-emerald-700 dark:text-emerald-400">
                        +{s.norm_hours} h
                      </td>
                      <td className="py-3 px-3 text-slate-500 italic">{s.note || "—"}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* TAB 3: CHILANGAR SHAXSIY TAHLILI */}
      {activeTab === "personal" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          <Card className="lg:col-span-4 border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm rounded-xl space-y-3.5">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block mb-1.5">
                Chilangarni tanlang
              </span>
              <Select value={selectedWorkerId} onValueChange={setSelectedWorkerId}>
                <SelectTrigger className="h-9 bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-xs font-semibold">
                  <SelectValue placeholder="Ishchini tanlang..." />
                </SelectTrigger>
                <SelectContent className="max-h-72">
                  {workers.map((w) => (
                    <SelectItem key={w.id} value={String(w.id)}>
                      <div className="flex flex-col text-left">
                        <span className="text-xs font-bold">{w.full_name}</span>
                        <span className="font-mono text-[10px] text-slate-400">#{w.tabel_number} • {w.profession}</span>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {loadingWorker ? (
              <div className="py-16 text-center text-slate-400">
                <Loader2 className="size-6 animate-spin mx-auto text-blue-600 mb-2" />
                Ma'lumotlar yuklanmoqda...
              </div>
            ) : !workerSummary ? (
              <div className="py-16 text-center text-slate-400 border border-dashed border-slate-200 dark:border-slate-800 rounded-xl p-4">
                <BriefcaseIcon className="size-8 mx-auto opacity-20 mb-2" />
                <span>Chilangarni tanlang, uning oylik me'yor ko'rsatkichlari shu yerda chiqadi</span>
              </div>
            ) : (
              <div className="space-y-3">
                <WorkerStatRow label="Tabel raqami" value={`#${workerSummary.tabel_number}`} />
                <WorkerStatRow label="Kasbi" value={workerSummary.profession} />
                <WorkerStatRow label="Qatnashgan smenalari" value={`${workerSummary.shifts_count} ta`} />
                <WorkerStatRow label="Qabul qilingan ishlari" value={`${workerSummary.items_count} ta`} />

                <div className="rounded-xl border border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/60 p-3 shadow-xs">
                  <span className="block text-[10.5px] font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-300">
                    Oylik jamlangan me'yor-soati
                  </span>
                  <span className="font-mono text-2xl font-black text-emerald-900 dark:text-emerald-400 mt-0.5 block">
                    +{workerSummary.total_norm_hours} soat
                  </span>
                </div>

                {workerSummary.machines && workerSummary.machines.length > 0 && (
                  <div className="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-1.5">
                    <span className="text-[10.5px] font-bold text-slate-500 uppercase tracking-wider block">
                      Ta'mirlangan samosvallar ({workerSummary.machines.length}):
                    </span>
                    <div className="flex flex-wrap gap-1">
                      {workerSummary.machines.map((m, idx) => (
                        <Badge key={idx} variant="outline" className="font-mono font-bold text-[11px] px-2 py-0.5 bg-slate-50 dark:bg-slate-800">
                          #{m}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </Card>

          {/* Tanlangan chilangarning barcha topshiriqlari */}
          <Card className="lg:col-span-8 border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm rounded-xl overflow-hidden p-4 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2.5">
              <h3 className="text-xs font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <WrenchIcon className="size-4 text-blue-600" />
                Bajarilgan naryad-topshiriqlar tarixi ({workerSummary?.works?.length || 0})
              </h3>
            </div>

            {!workerSummary || !workerSummary.works || workerSummary.works.length === 0 ? (
              <div className="py-20 text-center text-slate-400">
                Topshiriqlar ro'yxati mavjud emas
              </div>
            ) : (
              <div className="overflow-x-auto max-h-[500px] overflow-y-auto">
                <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                  <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 font-bold sticky top-0">
                    <tr>
                      <th className="py-2.5 px-3 w-12 text-center">№</th>
                      <th className="py-2.5 px-3 w-28">Sana</th>
                      <th className="py-2.5 px-3 w-24">Smena</th>
                      <th className="py-2.5 px-3 w-24">Garaj №</th>
                      <th className="py-2.5 px-3">Ish nomi</th>
                      <th className="py-2.5 px-3 w-28 text-center">Me'yor</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {workerSummary.works.map((w, idx) => (
                      <tr key={idx} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors">
                        <td className="py-2.5 px-3 text-center font-mono text-slate-400">{idx + 1}</td>
                        <td className="py-2.5 px-3 font-mono font-medium">{w.work_date}</td>
                        <td className="py-2.5 px-3">
                          <Badge variant="outline" className="text-[9.5px]">
                            {w.shift_type === "day" ? "Kunduzgi" : "Tungi"}
                          </Badge>
                        </td>
                        <td className="py-2.5 px-3 font-mono font-bold text-slate-900 dark:text-white">#{w.garage_number}</td>
                        <td className="py-2.5 px-3 font-medium text-slate-800 dark:text-slate-200">{w.work_name}</td>
                        <td className="py-2.5 px-3 text-center font-mono font-black text-emerald-700 dark:text-emerald-400">
                          +{w.norm_hours} h
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </div>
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
              Tushunarli
            </Button>
          </div>
        </DialogContent>
      </Dialog>

    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  suffix,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: number | string;
  suffix: string;
  color: "slate" | "blue" | "purple" | "emerald";
}) {
  const colors = {
    slate: "bg-slate-50 dark:bg-slate-800/60 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white",
    blue: "bg-blue-50 dark:bg-blue-950/50 border-blue-200 dark:border-blue-800 text-blue-900 dark:text-blue-200",
    purple: "bg-purple-50 dark:bg-purple-950/50 border-purple-200 dark:border-purple-800 text-purple-900 dark:text-purple-200",
    emerald: "bg-emerald-50 dark:bg-emerald-950/50 border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200",
  };

  const iconColors = {
    slate: "text-slate-500 dark:text-slate-400",
    blue: "text-blue-600 dark:text-blue-400",
    purple: "text-purple-600 dark:text-purple-400",
    emerald: "text-emerald-600 dark:text-emerald-400",
  };

  return (
    <Card className={cn("border p-3 shadow-xs rounded-xl", colors[color])}>
      <div className={cn("mb-1 flex items-center gap-1.5 opacity-80", iconColors[color])}>
        {icon}
        <span className="text-[10px] font-bold uppercase tracking-wider">{label}</span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="font-mono text-lg font-black">{value}</span>
        <span className="text-xs font-bold opacity-70">{suffix}</span>
      </div>
    </Card>
  );
}

function WorkerStatRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/50 p-2">
      <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">{label}</span>
      <span className="font-mono text-xs font-bold text-slate-900 dark:text-white">{value}</span>
    </div>
  );
}