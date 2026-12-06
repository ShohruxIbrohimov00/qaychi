"use client";

import { useEffect, useState, useMemo } from "react";
import { 
  PlayIcon, CheckCircle2Icon, XCircleIcon, ClockIcon, 
  WrenchIcon, AlertTriangleIcon, Loader2, RefreshCwIcon,
  CheckIcon, LogInIcon, TimerIcon, HourglassIcon, 
  CheckCheckIcon, AlertCircleIcon, LockIcon, ShieldCheckIcon, 
  FileCheckIcon, ShieldAlertIcon, BookOpenIcon, EyeIcon,
  HistoryIcon, UndoIcon
} from "lucide-react";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog, DialogContent, DialogDescription,
  DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { ReasonSelect } from "@/components/reason-select";
import { sanitizeHtml } from "@/lib/sanitize-html";
import { getSession } from "@/services/auth";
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

export interface PartItem {
  name: string;
  quantity: number;
  unit: string;
}

export interface SafetyMeasureInfo {
  id: number;
  code?: string | null;
  title: string;
  description?: string | null;
  content: string;
}

export interface WorkOrder {
  id: number;
  order_number: string;
  work_date: string;
  shift_type: "day" | "night";
  machine_id: number;
  garage_number: string;
  machine_model?: string | null;
  txk_type: string;
  item_number?: string | null;
  work_name: string;
  work_type: string;
  norm_hours: number;
  unit: string;
  status: WorkStatus;
  worker_id: number | null;
  worker_name?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
  rejection_reason?: string | null;
  tn_inspection_result?: string | null;
  act_id?: number | null;
  parts?: PartItem[];
  safety_measure?: SafetyMeasureInfo | null;
  carryover_id?: number | null;
  is_carryover?: boolean;
  reason_name?: string | null;
  reason_category?: "worker" | "master" | "tn" | null;
}

/** Chilangar "Bajara olmayman" deb ustaga qaytargan (usta hali qaror qilmagan) ish */
const isDeclinedByWorker = (t: WorkOrder) => t.status === "assigned" && t.reason_category === "worker";

function calculateDuration(startStr?: string | null, endStr?: string | null, locale: string = "uz"): string {
  if (!startStr) return "—";
  let s = startStr.trim();
  if (s.includes(" ") && !s.includes("T")) s = s.replace(" ", "T");
  const start = new Date(s).getTime();
  if (isNaN(start)) return "—";

  let end = Date.now();
  if (endStr) {
    let e = endStr.trim();
    if (e.includes(" ") && !e.includes("T")) e = e.replace(" ", "T");
    const parsedEnd = new Date(e).getTime();
    if (!isNaN(parsedEnd)) end = parsedEnd;
  }

  const diffMinutes = Math.max(0, Math.round((end - start) / 60000));
  const hours = Math.floor(diffMinutes / 60);
  const mins = diffMinutes % 60;
  
  if (locale === "ru") {
    return hours > 0 ? `${hours} ч ${mins} мин` : `${mins} мин`;
  }
  return hours > 0 ? `${hours} soat ${mins} daq.` : `${mins} daqiqa`;
}

function formatTime(dateStr?: string | null): string {
  if (!dateStr) return "—";
  try {
    let s = dateStr.trim();
    if (s.includes(" ") && !s.includes("T")) s = s.replace(" ", "T");
    const d = new Date(s);
    return isNaN(d.getTime()) ? "—" : d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  } catch {
    return "—";
  }
}

/* ═══════════════ REAL HOLAT BADGE (2 TILLI + DARK MODE) ═══════════════ */
function RealTaskStatusBadge({ task }: { task: WorkOrder }) {
  const { t } = useI18nTheme();

  if (task.status === "assigned") {
    return (
      <Badge variant="outline" className="bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800 font-bold text-[10.5px]">
        {t("st_not_started")}
      </Badge>
    );
  }
  if (task.status === "in_progress") {
    return (
      <Badge className="bg-amber-100 dark:bg-amber-950/80 text-amber-900 dark:text-amber-300 border-amber-300 dark:border-amber-800 font-bold text-[10.5px] animate-pulse">
        <HourglassIcon className="size-3 mr-1" /> {t("wo_in_progress")}
      </Badge>
    );
  }
  if (task.status === "done_by_worker") {
    return (
      <Badge variant="outline" className="bg-purple-50 dark:bg-purple-950/60 text-purple-700 dark:text-purple-300 border-purple-200 dark:border-purple-800 font-bold text-[10.5px]">
        <ClockIcon className="size-3 mr-1" /> {t("wo_done_by_worker")}
      </Badge>
    );
  }
  if (task.status === "checked_by_master") {
    return (
      <Badge variant="outline" className="bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border-indigo-300 dark:border-indigo-800 font-bold text-[10.5px] shadow-xs">
        <ShieldCheckIcon className="size-3 mr-1" /> {t("wo_checked_by_master")}
      </Badge>
    );
  }
  if (task.status === "accepted") {
    return (
      <div className="flex flex-col items-center gap-0.5">
        <Badge className="bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border-emerald-300 dark:border-emerald-800 font-bold text-[10.5px]">
          <CheckCheckIcon className="size-3 mr-1" /> {t("wo_accepted")}
        </Badge>
        {task.act_id && (
          <span className="text-[9.5px] text-emerald-700 dark:text-emerald-400 font-mono font-semibold">
            <FileCheckIcon className="inline size-3 mr-1" /> {t("st_in_act")}
          </span>
        )}
      </div>
    );
  }
  if (task.status === "rejected") {
    return (
      <Badge className="bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800 font-bold text-[10.5px]">
        <XCircleIcon className="size-3 mr-1" /> {t("wo_rejected")}
      </Badge>
    );
  }
  if (task.status === "skipped") {
    return (
      <Badge variant="outline" className="bg-slate-100 dark:bg-slate-800 text-slate-500 border-slate-200 dark:border-slate-700 text-[10.5px]">
        {t("wo_skipped")}
      </Badge>
    );
  }
  return <Badge variant="outline">{task.status}</Badge>;
}

export default function ChilangarPortalPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const [tasks, setTasks] = useState<WorkOrder[]>([]);
  const [activeTab, setActiveTab] = useState<"active" | "completed" | "rejected">("active");
  const [loading, setLoading] = useState(true);
  const [actionLoadingId, setActionLoadingId] = useState<number | null>(null);
  const [user, setUser] = useState<any>(null);
  const [authError, setAuthError] = useState(false);

  // Modallar
  const [confirmTask, setConfirmTask] = useState<WorkOrder | null>(null);
  // "Bajara olmayman" oynasi
  const [declineTask, setDeclineTask] = useState<WorkOrder | null>(null);
  const [declineReasonId, setDeclineReasonId] = useState<number | null>(null);
  const [declineComment, setDeclineComment] = useState("");
  const [declineInvalid, setDeclineInvalid] = useState(false);
  const [viewSafetyTask, setViewSafetyTask] = useState<WorkOrder | null>(null);
  const [, setTick] = useState(0);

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

  /* ═══════════════ MA'LUMOTLARNI YUKLASH ═══════════════ */
  const loadTasks = async () => {
    setLoading(true);
    setAuthError(false);
    try {
      const s = getSession();
      if (!s?.user) {
        setAuthError(true);
        return;
      }
      setUser(s.user);

      const data = await api.get<WorkOrder[]>("/api/work-orders");
      setTasks(data || []);
    } catch (err: any) {
      console.error("Topshiriqlarni yuklashda xato:", err);
      if (err?.status === 401 || err?.message?.includes("401")) {
        setAuthError(true);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTasks();
  }, []);

  const currentRunningTask = useMemo(() => {
    return tasks.find(t => t.status === "in_progress") || null;
  }, [tasks]);

  useEffect(() => {
    if (currentRunningTask) {
      const intervalId = setInterval(() => {
        setTick(prev => prev + 1);
      }, 30000);
      return () => clearInterval(intervalId);
    }
  }, [currentRunningTask]);

  /* ═══════════════ ISHNI BOSHLASH ═══════════════ */
  const handleStartTask = async (taskId: number) => {
    if (currentRunningTask) {
      return showNotice(
        "warning",
        tr("Avval joriy ishni yakunlang!", "Завершите текущую работу!"),
        tr(
          `Sizda hozir #${currentRunningTask.garage_number} mashinasida "${currentRunningTask.work_name}" ishi bajarilmoqda. Yangi ishni boshlashdan oldin ushbu ishni tugatishingiz shart.`,
          `У вас уже выполняется работа "${currentRunningTask.work_name}" на машине #${currentRunningTask.garage_number}. Сначала завершите текущую работу!`
        )
      );
    }

    setActionLoadingId(taskId);
    try {
      await api.post(`/api/work-orders/${taskId}/action`, { action: "start" });
      await loadTasks();
      showNotice("success", tr("Ish boshlandi!", "Работа начата!"), tr("Vaqt hisobi yoqildi. Xavfsizlik qoidalariga qat'iy rioya qiling.", "Таймер запущен. Соблюдайте правила техники безопасности."));
    } catch (err: any) {
      showNotice("error", tr("Boshlab bo'lmadi", "Не удалось начать"), err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка"));
    } finally {
      setActionLoadingId(null);
    }
  };

  /* ═══════════════ ISHNI YAKUNLASH ═══════════════ */
  const handleCompleteTask = async (taskId: number) => {
    setActionLoadingId(taskId);
    try {
      await api.post(`/api/work-orders/${taskId}/action`, { action: "finish" });
      setConfirmTask(null);
      await loadTasks();
      showNotice("success", tr("Ish yakunlandi!", "Работа завершена!"), tr("Topshiriq tekshiruv uchun usta va TN ko'rigiga yuborildi.", "Задание отправлено на проверку мастеру и ТН."));
    } catch (err: any) {
      showNotice("error", tr("Yakunlab bo'lmadi", "Не удалось завершить"), err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка"));
    } finally {
      setActionLoadingId(null);
    }
  };

  /* ═══════════════ BAJARA OLMAYMAN — USTAGA QAYTARISH ═══════════════ */
  const openDecline = (task: WorkOrder) => {
    setDeclineTask(task);
    setDeclineReasonId(null);
    setDeclineComment("");
    setDeclineInvalid(false);
  };

  const handleDecline = async () => {
    if (!declineTask) return;
    if (!declineReasonId) {
      setDeclineInvalid(true);
      return;
    }
    setActionLoadingId(declineTask.id);
    try {
      await api.post(`/api/work-orders/${declineTask.id}/action`, {
        action: "decline",
        reason_id: declineReasonId,
        comment: declineComment.trim() || undefined,
      });
      setDeclineTask(null);
      await loadTasks();
      showNotice(
        "success",
        tr("Ustaga qaytarildi", "Возвращено мастеру"),
        tr("Usta sababni ko'radi va ishni qayta biriktiradi yoki bajarilmadi deb belgilaydi.",
           "Мастер увидит причину и переназначит работу или отметит её как невыполненную.")
      );
    } catch (err: any) {
      showNotice("error", tr("Qaytarib bo'lmadi", "Не удалось вернуть"), err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка"));
    } finally {
      setActionLoadingId(null);
    }
  };

  /* ═══════════════ GURUHLASH ═══════════════ */
  const activeTasks = useMemo(() => {
    return tasks
      .filter(t => t.status === "assigned" || t.status === "in_progress")
      .sort((a, b) => (a.status === "in_progress" ? -1 : 1));
  }, [tasks]);

  const completedTasks = useMemo(() => {
    return tasks.filter(t => 
      t.status === "done_by_worker" || 
      t.status === "checked_by_master" || 
      t.status === "accepted"
    );
  }, [tasks]);

  const rejectedTasks = useMemo(() => {
    return tasks.filter(t => t.status === "rejected");
  }, [tasks]);

  const fullyAcceptedNormHours = useMemo(() => {
    return tasks
      .filter(o => o.status === "accepted")
      .reduce((sum, o) => sum + (o.norm_hours || 0), 0);
  }, [tasks]);

  const inReviewNormHours = useMemo(() => {
    return tasks
      .filter(o => o.status === "done_by_worker" || o.status === "checked_by_master")
      .reduce((sum, o) => sum + (o.norm_hours || 0), 0);
  }, [tasks]);

  if (authError) {
    return (
      <div className="max-w-md mx-auto my-16 p-6 bg-white dark:bg-slate-900 border border-rose-200 dark:border-rose-800 rounded-2xl shadow-lg text-center space-y-4">
        <div className="size-14 bg-rose-100 dark:bg-rose-950 text-rose-600 dark:text-rose-400 rounded-full flex items-center justify-center mx-auto">
          <LogInIcon className="size-7" />
        </div>
        <h2 className="text-base font-bold text-slate-900 dark:text-white">
          {locale === "ru" ? "Сессия истекла" : "Sessiya muddati tugadi"}
        </h2>
        <Button className="w-full bg-blue-600 text-white h-10 font-bold" onClick={() => window.location.href = "/login"}>
          {locale === "ru" ? "Войти снова" : "Qayta kirish"}
        </Button>
      </div>
    );
  }

  if (loading && tasks.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-9 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
          {locale === "ru" ? "Загрузка заданий..." : "Topshiriqlar yuklanmoqda..."}
        </span>
      </div>
    );
  }

  return (
    <div className="max-w-[1500px] mx-auto space-y-3.5 pb-20 text-xs p-2 sm:p-4">
      
      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 sm:p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="size-12 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shadow-md shrink-0">
            <WrenchIcon className="size-6" />
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-tight">
              {user?.full_name || t("col_worker")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Login: <strong className="text-slate-800 dark:text-slate-200 font-mono">@{user?.username}</strong> · {t("wc_personal_cabinet")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <div className="px-3 py-1.5 bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 rounded-xl flex items-center gap-2">
            <CheckCheckIcon className="size-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
            <div>
              <span className="text-[9.5px] text-emerald-800 dark:text-emerald-300 uppercase font-bold block">{t("wc_tn_approved_lbl")}</span>
              <strong className="text-xs sm:text-sm font-mono text-emerald-950 dark:text-emerald-400 font-bold">
                +{fullyAcceptedNormHours.toFixed(1)}h
              </strong>
            </div>
          </div>

          <div className="px-3 py-1.5 bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 rounded-xl flex items-center gap-2">
            <ClockIcon className="size-4 text-indigo-600 dark:text-indigo-400 shrink-0" />
            <div>
              <span className="text-[9.5px] text-indigo-800 dark:text-indigo-300 uppercase font-bold block">{t("wc_in_review_lbl")}</span>
              <strong className="text-xs sm:text-sm font-mono text-indigo-950 dark:text-indigo-400 font-bold">
                {inReviewNormHours.toFixed(1)}h
              </strong>
            </div>
          </div>

          <Button 
            variant="outline" 
            size="sm" 
            onClick={loadTasks} 
            className="h-9 px-3 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 font-bold"
          >
            <RefreshCwIcon className="size-3.5 mr-1 text-slate-500" /> {t("refresh")}
          </Button>
        </div>
      </div>

      {/* DIQQAT: ISH JARAYONDA BO'LSA OGOHLANTIRISH */}
      {currentRunningTask && (
        <div className="p-3 bg-amber-500 dark:bg-amber-600 text-white rounded-xl shadow-sm flex items-center justify-between gap-3 text-xs animate-pulse">
          <div className="flex items-center gap-2.5 min-w-0">
            <TimerIcon className="size-5 shrink-0" />
            <span className="font-semibold truncate">
              {t("wc_running_alert")}: <strong>#{currentRunningTask.garage_number}</strong> — {currentRunningTask.work_name}
            </span>
          </div>
          <Badge className="bg-white text-amber-900 font-bold text-[10px] shrink-0">
            <LockIcon className="inline size-3 mr-1" /> {t("wc_others_locked")}
          </Badge>
        </div>
      )}

      {/* 2. TABLAR */}
      <div className="grid grid-cols-3 gap-1.5 sm:gap-2 bg-slate-200/60 dark:bg-slate-900 p-1.5 rounded-xl border border-slate-200 dark:border-slate-800">
        <button
          onClick={() => setActiveTab("active")}
          className={cn(
            "py-2 px-1.5 sm:py-2.5 sm:px-3 rounded-lg font-bold text-[10px] sm:text-xs transition-all flex items-center justify-center gap-1 sm:gap-1.5 select-none min-w-0",
            activeTab === "active" 
              ? "bg-white dark:bg-slate-800 text-blue-700 dark:text-blue-400 shadow-xs" 
              : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
          )}
        >
          <TimerIcon className="size-4 shrink-0" />
          <span className="truncate">{t("wc_tab_active")}</span>
          <Badge className={cn("text-[10px] px-1.5 py-0 h-4 min-w-[18px]", activeTab === "active" ? "bg-blue-600 text-white" : "bg-slate-300 dark:bg-slate-700 text-slate-700 dark:text-slate-300")}>
            {activeTasks.length}
          </Badge>
        </button>

        <button
          onClick={() => setActiveTab("completed")}
          className={cn(
            "py-2 px-1.5 sm:py-2.5 sm:px-3 rounded-lg font-bold text-[10px] sm:text-xs transition-all flex items-center justify-center gap-1 sm:gap-1.5 select-none min-w-0",
            activeTab === "completed" 
              ? "bg-white dark:bg-slate-800 text-emerald-700 dark:text-emerald-400 shadow-xs" 
              : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
          )}
        >
          <CheckCircle2Icon className="size-4 shrink-0" />
          <span className="truncate">{t("wc_tab_completed")}</span>
          <Badge className={cn("text-[10px] px-1.5 py-0 h-4 min-w-[18px]", activeTab === "completed" ? "bg-emerald-600 text-white" : "bg-slate-300 dark:bg-slate-700 text-slate-700 dark:text-slate-300")}>
            {completedTasks.length}
          </Badge>
        </button>

        <button
          onClick={() => setActiveTab("rejected")}
          className={cn(
            "py-2 px-1.5 sm:py-2.5 sm:px-3 rounded-lg font-bold text-[10px] sm:text-xs transition-all flex items-center justify-center gap-1 sm:gap-1.5 select-none min-w-0",
            activeTab === "rejected" 
              ? "bg-white dark:bg-slate-800 text-rose-700 dark:text-rose-400 shadow-xs" 
              : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
          )}
        >
          <AlertTriangleIcon className="size-4 shrink-0" />
          <span className="truncate">{t("wc_tab_rejected")}</span>
          <Badge className={cn("text-[10px] px-1.5 py-0 h-4 min-w-[18px]", activeTab === "rejected" ? "bg-rose-600 text-white" : "bg-slate-300 dark:bg-slate-700 text-slate-700 dark:text-slate-300")}>
            {rejectedTasks.length}
          </Badge>
        </button>
      </div>

      {/* ═══════════════ 3. JADVAL (KOMPYUTER VA KATTA EKRANLAR) ═══════════════ */}
      <Card className="hidden md:block border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
        
        {/* FAOL ISHLAR JADVALI */}
        {activeTab === "active" && (
          <div className="overflow-x-auto">
            {activeTasks.length === 0 ? (
              <div className="p-16 text-center space-y-2">
                <CheckCircle2Icon className="size-12 text-emerald-400 mx-auto" />
                <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">{t("wc_no_active_title")}</h3>
                <p className="text-xs text-slate-400">{t("wc_no_active_sub")}</p>
              </div>
            ) : (
              <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold sticky top-0">
                  <tr>
                    <th className="py-3 px-3.5 w-24">{t("col_garage_num")}</th>
                    <th className="py-3 px-3.5 min-w-[280px]">{t("wc_col_task_safety")}</th>
                    <th className="py-3 px-3.5 w-24 text-center">{t("col_norm")}</th>
                    <th className="py-3 px-3.5 w-28 text-center">{t("wc_col_started")}</th>
                    <th className="py-3 px-3.5 w-28 text-center">{t("wc_col_elapsed")}</th>
                    <th className="py-3 px-3.5 w-40 text-center">{t("wc_col_stage")}</th>
                    <th className="py-3 px-3.5 w-40 text-right">{t("col_actions")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {activeTasks.map(task => {
                    const inProgress = task.status === "in_progress";
                    const isBlocked = Boolean(currentRunningTask && !inProgress);
                    const durationStr = calculateDuration(task.started_at, task.completed_at, locale);
                    const isCarryover = !!(task.carryover_id || task.is_carryover);

                    return (
                      <tr key={task.id} className={cn("hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors", inProgress && "bg-amber-50/40 dark:bg-amber-950/20")}>
                        <td className="py-3.5 px-3.5">
                          <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-1 rounded-md">
                            #{task.garage_number}
                          </Badge>
                        </td>

                        <td className="py-3.5 px-3.5 whitespace-normal">
                          <div className="font-bold text-slate-900 dark:text-white text-xs sm:text-[13px] leading-snug">
                            {task.item_number && <span className="text-blue-600 dark:text-blue-400 font-mono mr-1.5 font-bold">[{task.item_number}]</span>}
                            {task.work_name}
                          </div>

                          <div className="flex items-center gap-2 flex-wrap mt-1.5">
                            <span className="text-[10.5px] text-slate-400 font-mono">№: {task.order_number}</span>

                            {/* Qarz topshiriq bo'lsa nishon */}
                            {isCarryover && (
                              <span className="inline-flex items-center gap-1 text-[9.5px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.2 rounded">
                                <HistoryIcon className="size-2.5" />
                                <span>{tr("Oldingi TXK qarzi", "Долг с пред. ТО")} ({task.txk_type})</span>
                              </span>
                            )}

                            {task.safety_measure ? (
                              <button
                                type="button"
                                onClick={() => setViewSafetyTask(task)}
                                className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md text-[10.5px] font-bold bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 hover:bg-rose-100 transition-all shadow-xs"
                              >
                                <ShieldAlertIcon className="size-3 text-rose-600 dark:text-rose-400 shrink-0" />
                                <span>{task.safety_measure.code ? `${task.safety_measure.code}: ` : ""}{task.safety_measure.title}</span>
                                <EyeIcon className="size-2.5 ml-0.5 opacity-70" />
                              </button>
                            ) : (
                              <button
                                type="button"
                                onClick={() => setViewSafetyTask(task)}
                                className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-medium text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 transition-colors"
                              >
                                <BookOpenIcon className="size-3 text-slate-400" /> {t("wc_general_safety")}
                              </button>
                            )}
                          </div>
                        </td>

                        <td className="py-3.5 px-3.5 text-center">
                          <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 px-2.5 py-1 rounded border border-emerald-200 dark:border-emerald-800 text-xs">
                            +{task.norm_hours} {task.unit || "h"}
                          </span>
                        </td>

                        <td className="py-3.5 px-3.5 text-center font-mono text-slate-600 dark:text-slate-400">
                          {formatTime(task.started_at)}
                        </td>

                        <td className="py-3.5 px-3.5 text-center font-mono">
                          {inProgress ? (
                            <span className="inline-flex items-center gap-1 text-amber-700 dark:text-amber-300 font-bold animate-pulse bg-amber-100 dark:bg-amber-950/80 px-2 py-0.5 rounded">
                              <TimerIcon className="size-3" /> {durationStr}
                            </span>
                          ) : (
                            <span className="text-slate-400">—</span>
                          )}
                        </td>

                        <td className="py-3.5 px-3.5 text-center">
                          {isDeclinedByWorker(task) ? (
                            <span
                              className="inline-flex items-center gap-1 text-[10.5px] font-bold text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/60 border border-amber-300 dark:border-amber-800 px-2 py-0.5 rounded whitespace-normal"
                              title={task.reason_name || ""}
                            >
                              <UndoIcon className="size-3" /> {tr("Ustaga qaytarildi", "Возвращено мастеру")}
                            </span>
                          ) : (
                            <RealTaskStatusBadge task={task} />
                          )}
                        </td>

                        <td className="py-3.5 px-3.5 text-right">
                          <div className="inline-flex items-center gap-1.5">
                          {!isDeclinedByWorker(task) && (
                            <Button
                              variant="outline"
                              onClick={() => openDecline(task)}
                              disabled={actionLoadingId === task.id}
                              className="h-9 px-2.5 text-xs font-bold rounded-xl border-amber-300 dark:border-amber-800 text-amber-800 dark:text-amber-300 hover:bg-amber-50 dark:hover:bg-amber-950/40"
                              title={tr("Ishni bajara olmayman — sabab bilan ustaga qaytarish", "Не могу выполнить — вернуть мастеру с причиной")}
                            >
                              <UndoIcon className="size-3.5 mr-1" /> {tr("Bajara olmayman", "Не могу")}
                            </Button>
                          )}
                          {!inProgress ? (
                            <Button 
                              onClick={() => handleStartTask(task.id)} 
                              disabled={isBlocked || actionLoadingId === task.id}
                              className={cn(
                                "h-9 px-4 font-bold text-xs rounded-xl shadow-sm",
                                isBlocked 
                                  ? "bg-slate-100 dark:bg-slate-800 text-slate-400 border border-slate-200 dark:border-slate-700 cursor-not-allowed" 
                                  : "bg-blue-600 hover:bg-blue-700 text-white"
                              )}
                            >
                              {isBlocked ? (
                                <><LockIcon className="size-3.5 mr-1" /> {t("wc_btn_busy")}</>
                              ) : actionLoadingId === task.id ? (
                                <Loader2 className="size-4 animate-spin mr-1.5" />
                              ) : (
                                <><PlayIcon className="size-4 mr-1.5 fill-current" /> {t("wc_btn_start")}</>
                              )}
                            </Button>
                          ) : (
                            <Button 
                              onClick={() => setConfirmTask(task)} 
                              disabled={actionLoadingId === task.id}
                              className="h-9 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl shadow-sm"
                            >
                              <CheckCircle2Icon className="size-4 mr-1.5" />
                              {t("wc_btn_finished")}
                            </Button>
                          )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        )}

        {/* TEKSHIRUVDA VA TASDIQLANGAN ISHLAR JADVALI */}
        {activeTab === "completed" && (
          <div className="overflow-x-auto">
            {completedTasks.length === 0 ? (
              <div className="p-16 text-center text-slate-400">{t("wc_no_completed")}</div>
            ) : (
              <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold sticky top-0">
                  <tr>
                    <th className="py-3 px-3.5 w-24">{t("col_garage_num")}</th>
                    <th className="py-3 px-3.5 min-w-[250px]">{t("col_work")}</th>
                    <th className="py-3 px-3.5 w-24 text-center">{t("col_norm")}</th>
                    <th className="py-3 px-3.5 w-24 text-center">{t("wc_col_elapsed")}</th>
                    <th className="py-3 px-3.5 w-44 text-center">{t("wc_col_stage")}</th>
                    <th className="py-3 px-3.5 min-w-[180px]">{t("wc_col_inspection_res")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {completedTasks.map(task => {
                    const durationStr = calculateDuration(task.started_at, task.completed_at, locale);

                    return (
                      <tr key={task.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40">
                        <td className="py-3 px-3.5">
                          <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-0.5">
                            #{task.garage_number}
                          </Badge>
                        </td>

                        <td className="py-3 px-3.5 font-semibold text-slate-900 dark:text-white whitespace-normal">
                          <div>{task.work_name}</div>
                        </td>

                        <td className="py-3 px-3.5 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">
                          +{task.norm_hours} {task.unit || "h"}
                        </td>

                        <td className="py-3 px-3.5 text-center font-mono font-bold text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-800/50">
                          {durationStr}
                        </td>

                        <td className="py-3 px-3.5 text-center">
                          <RealTaskStatusBadge task={task} />
                        </td>

                        <td className="py-3 px-3.5">
                          {task.tn_inspection_result ? (
                            <span className="text-[11px] text-emerald-700 dark:text-emerald-400 font-medium">
                              {task.tn_inspection_result}
                            </span>
                          ) : task.status === "checked_by_master" ? (
                            <span className="text-[10.5px] text-indigo-600 dark:text-indigo-400 italic">
                              {t("wc_waiting_tn_msg")}
                            </span>
                          ) : (
                            <span className="text-[10.5px] text-slate-400 italic">
                              {t("wc_waiting_master_msg")}
                            </span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        )}

        {/* QAYTARILGAN ISHLAR JADVALI */}
        {activeTab === "rejected" && (
          <div className="overflow-x-auto">
            {rejectedTasks.length === 0 ? (
              <div className="p-16 text-center text-slate-400">{t("wc_no_rejected")}</div>
            ) : (
              <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                <thead className="bg-rose-50/50 dark:bg-rose-950/30 border-b border-rose-100 dark:border-rose-900 text-[11px] uppercase tracking-wider text-rose-800 dark:text-rose-300 font-bold">
                  <tr>
                    <th className="py-3 px-3.5 w-24">{t("col_garage_num")}</th>
                    <th className="py-3 px-3.5 min-w-[220px]">{t("col_work")}</th>
                    <th className="py-3 px-3.5 min-w-[220px]">{t("wc_col_reject_reason")}</th>
                    <th className="py-3 px-3.5 w-24 text-center">{t("col_norm")}</th>
                    <th className="py-3 px-3.5 w-36 text-right">{t("col_actions")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {rejectedTasks.map(task => (
                    <tr key={task.id} className="hover:bg-rose-50/30 dark:hover:bg-rose-950/20">
                      <td className="py-3.5 px-3.5">
                        <Badge className="font-mono bg-rose-900 text-white text-xs px-2.5 py-1">
                          #{task.garage_number}
                        </Badge>
                      </td>

                      <td className="py-3.5 px-3.5 font-bold text-slate-900 dark:text-white whitespace-normal">
                        <div>{task.work_name}</div>
                      </td>

                      <td className="py-3.5 px-3.5 text-rose-700 dark:text-rose-400 font-medium whitespace-normal">
                        {task.rejection_reason || "—"}
                      </td>

                      <td className="py-3.5 px-3.5 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">
                        +{task.norm_hours} {task.unit || "h"}
                      </td>

                      <td className="py-3.5 px-3.5 text-right">
                        <Button 
                          onClick={() => handleStartTask(task.id)} 
                          disabled={Boolean(currentRunningTask) || actionLoadingId === task.id} 
                          className="h-9 px-3 bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs rounded-xl shadow-sm"
                        >
                          {actionLoadingId === task.id ? (
                            <Loader2 className="size-3.5 animate-spin mr-1" />
                          ) : (
                            <PlayIcon className="size-3.5 mr-1 fill-current" />
                          )}
                          {t("wc_btn_restart")}
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </Card>

      {/* TELEFON VA PLANSHET UCHUN KARTALAR (block md:hidden) */}
      <div className="block md:hidden space-y-2.5 px-0.5">
        {activeTab === "active" && (
          activeTasks.length === 0 ? (
            <Card className="p-10 text-center border-dashed bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
              <CheckCircle2Icon className="size-10 text-emerald-500 mx-auto mb-2" />
              <p className="text-xs text-slate-600 dark:text-slate-300 font-semibold">{t("wc_no_active_title")}</p>
            </Card>
          ) : (
            activeTasks.map(task => {
              const inProgress = task.status === "in_progress";
              const isBlocked = Boolean(currentRunningTask && !inProgress);
              const durationStr = calculateDuration(task.started_at, task.completed_at, locale);
              const isCarryover = !!(task.carryover_id || task.is_carryover);

              return (
                <Card 
                  key={task.id} 
                  className={cn(
                    "p-3.5 sm:p-4 rounded-2xl border transition-all space-y-3 min-w-0 overflow-hidden",
                    inProgress ? "border-amber-400 bg-amber-50/20 dark:bg-amber-950/20 shadow-md ring-2 ring-amber-300 dark:ring-amber-700" : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900"
                  )}
                >
                  <div className="flex items-start justify-between gap-2 min-w-0">
                    <div className="flex items-center gap-1.5 min-w-0 flex-wrap">
                      <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-1 rounded-lg">
                        #{task.garage_number}
                      </Badge>
                      {task.item_number && (
                        <Badge variant="outline" className="text-[11px] font-mono font-bold text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950 border-blue-200 dark:border-blue-800 px-1.5">
                          [{task.item_number}]
                        </Badge>
                      )}
                      {isCarryover && (
                        <span className="inline-flex items-center gap-1 text-[9px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.2 rounded">
                          {tr("Oldingi TXK qarzi", "Долг с пред. ТО")}
                        </span>
                      )}
                    </div>

                    <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-2 py-0.5 rounded-md text-xs shrink-0 whitespace-nowrap">
                      +{task.norm_hours} {task.unit || "h"}
                    </span>
                  </div>

                  <div>
                    <h3 className="font-bold text-slate-900 dark:text-white text-sm leading-snug break-words">{task.work_name}</h3>
                    <p className="text-[11px] text-slate-400 mt-1 break-words">№: {task.order_number}</p>
                  </div>

                  <button
                    type="button"
                    onClick={() => setViewSafetyTask(task)}
                    className="w-full flex items-center justify-between p-2.5 rounded-xl bg-rose-50/80 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-900 dark:text-rose-200 hover:bg-rose-100 transition-colors text-left"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <div className="size-7 rounded-lg bg-rose-600 text-white flex items-center justify-center shrink-0 shadow-xs">
                        <ShieldAlertIcon className="size-4" />
                      </div>
                      <div className="min-w-0">
                        <span className="text-[10px] uppercase font-bold text-rose-600 dark:text-rose-400 block leading-tight">
                          {t("col_tb")}
                        </span>
                        <span className="text-xs font-bold text-slate-800 dark:text-slate-100 truncate block">
                          {task.safety_measure?.title || t("wc_general_safety")}
                        </span>
                      </div>
                    </div>
                  </button>

                  {inProgress && (
                    <div className="p-2.5 bg-amber-100/70 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800 rounded-xl flex items-center justify-between gap-2 text-xs text-amber-900 dark:text-amber-200 font-mono">
                      <span>{t("wc_col_started")}: <strong>{formatTime(task.started_at)}</strong></span>
                      <span className="font-bold flex items-center gap-1"><TimerIcon className="size-3.5" /> {durationStr}</span>
                    </div>
                  )}

                  {isDeclinedByWorker(task) && (
                    <div className="p-2.5 bg-amber-50 dark:bg-amber-950/50 border border-amber-300 dark:border-amber-800 rounded-xl text-[11px] text-amber-900 dark:text-amber-200">
                      <span className="font-bold flex items-center gap-1"><UndoIcon className="size-3.5" /> {tr("Ustaga qaytarildi", "Возвращено мастеру")}</span>
                      {task.reason_name && <span className="block mt-0.5">{task.reason_name}</span>}
                    </div>
                  )}

                  <div className="pt-1 space-y-2">
                    {!isDeclinedByWorker(task) && (
                      <Button
                        variant="outline"
                        onClick={() => openDecline(task)}
                        disabled={actionLoadingId === task.id}
                        className="w-full h-10 text-xs font-bold rounded-xl border-amber-300 dark:border-amber-800 text-amber-800 dark:text-amber-300 hover:bg-amber-50 dark:hover:bg-amber-950/40 flex items-center justify-center gap-1.5"
                      >
                        <UndoIcon className="size-4" /> {tr("Bajara olmayman (ustaga qaytarish)", "Не могу выполнить (вернуть мастеру)")}
                      </Button>
                    )}
                    {!inProgress ? (
                      <Button 
                        onClick={() => handleStartTask(task.id)}
                        disabled={isBlocked || actionLoadingId === task.id}
                        className={cn(
                          "w-full h-11 text-sm font-bold rounded-xl shadow-sm flex items-center justify-center gap-2",
                          isBlocked 
                            ? "bg-slate-100 dark:bg-slate-800 text-slate-400 border border-slate-200 dark:border-slate-700 cursor-not-allowed" 
                            : "bg-blue-600 hover:bg-blue-700 text-white"
                        )}
                      >
                        {isBlocked ? (
                          <><LockIcon className="size-4" /> {t("wc_btn_busy")}</>
                        ) : actionLoadingId === task.id ? (
                          <Loader2 className="size-5 animate-spin" />
                        ) : (
                          <><PlayIcon className="size-5 fill-current" /> {t("wc_btn_start")}</>
                        )}
                      </Button>
                    ) : (
                      <Button 
                        onClick={() => setConfirmTask(task)}
                        disabled={actionLoadingId === task.id}
                        className="w-full h-11 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold rounded-xl shadow-sm flex items-center justify-center gap-2"
                      >
                        <CheckCircle2Icon className="size-5" />
                        {t("wc_btn_finished")}
                      </Button>
                    )}
                  </div>
                </Card>
              );
            })
          ))}
        
        {activeTab === "completed" && (
          completedTasks.map(task => (
            <Card key={task.id} className="p-3.5 sm:p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 space-y-2.5 min-w-0 overflow-hidden">
              <div className="flex justify-between items-center">
                <Badge className="font-mono bg-slate-900 text-white">#{task.garage_number}</Badge>
                <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400">+{task.norm_hours} h</span>
              </div>
              <h4 className="font-bold text-slate-900 dark:text-white text-[13px] leading-snug break-words">{task.work_name}</h4>
              <div className="p-2 bg-slate-50 dark:bg-slate-800/50 rounded-lg border border-slate-100 dark:border-slate-800 flex items-center justify-between">
                <span className="text-[11px] text-slate-500">{t("wc_col_stage")}:</span>
                <RealTaskStatusBadge task={task} />
              </div>
            </Card>
          ))
        )}

        {activeTab === "rejected" && (
          rejectedTasks.map(task => (
            <Card key={task.id} className="p-3.5 sm:p-4 rounded-xl border border-rose-300 dark:border-rose-800 bg-rose-50/20 dark:bg-rose-950/20 space-y-2.5 min-w-0 overflow-hidden">
              <div className="flex justify-between items-center">
                <Badge className="bg-rose-900 text-white font-mono">#{task.garage_number}</Badge>
                <Badge className="bg-rose-100 dark:bg-rose-950 text-rose-800 dark:text-rose-300">{t("wo_rejected")}</Badge>
              </div>
              <h4 className="font-bold text-slate-900 dark:text-white text-[13px] leading-snug break-words">{task.work_name}</h4>
              <p className="text-[11px] text-rose-700 dark:text-rose-400 break-words">{task.rejection_reason}</p>
              <Button 
                onClick={() => handleStartTask(task.id)} 
                disabled={Boolean(currentRunningTask) || actionLoadingId === task.id} 
                className="w-full h-10 bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold rounded-lg"
              >
                {t("wc_btn_restart")}
              </Button>
            </Card>
          ))
        )}
      </div>

      {/* 3.5 BAJARA OLMAYMAN — SABAB TANLASH MODALI */}
      {declineTask && (
        <Dialog open onOpenChange={(o) => !o && setDeclineTask(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl">
            <DialogHeader className="space-y-2">
              <div className="size-12 rounded-2xl bg-amber-100 dark:bg-amber-950 text-amber-600 dark:text-amber-400 flex items-center justify-center mx-auto">
                <UndoIcon className="size-6" />
              </div>
              <DialogTitle className="text-center text-base font-bold">
                {tr("Ishni bajara olmayman", "Не могу выполнить работу")}
              </DialogTitle>
              <DialogDescription className="text-center text-xs text-slate-500 dark:text-slate-400">
                #{declineTask.garage_number} — {declineTask.work_name}
                <br />
                {tr("Ish sabab bilan ustaga qaytariladi. Usta uni qayta biriktiradi yoki bajarilmadi deb belgilaydi.",
                    "Работа будет возвращена мастеру с причиной. Мастер переназначит её или отметит как невыполненную.")}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3 mt-2">
              <div>
                <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
                  {tr("Sabab", "Причина")} <span className="text-rose-500">*</span>
                </label>
                <ReasonSelect
                  category="worker"
                  kind="not_done"
                  value={declineReasonId}
                  onChange={(id) => { setDeclineReasonId(id); setDeclineInvalid(false); }}
                  locale={locale}
                  invalid={declineInvalid}
                />
              </div>
              <div>
                <label className="text-[11px] font-semibold text-slate-600 dark:text-slate-400 block mb-1">
                  {tr("Izoh (ixtiyoriy)", "Комментарий (необязательно)")}
                </label>
                <textarea
                  value={declineComment}
                  onChange={(e) => setDeclineComment(e.target.value)}
                  maxLength={500}
                  rows={2}
                  className="w-full rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-amber-400"
                  placeholder={tr("Masalan: filtr omborda yo'q", "Например: фильтра нет на складе")}
                />
              </div>
            </div>

            <DialogFooter className="mt-3 flex gap-2 sm:justify-end">
              <Button variant="outline" onClick={() => setDeclineTask(null)} className="h-10 text-xs font-bold rounded-xl">
                {t("btn_cancel")}
              </Button>
              <Button
                onClick={handleDecline}
                disabled={actionLoadingId === declineTask.id}
                className="h-10 bg-amber-500 hover:bg-amber-600 text-white text-xs font-bold rounded-xl"
              >
                {actionLoadingId === declineTask.id ? <Loader2 className="size-4 animate-spin mr-1.5" /> : <UndoIcon className="size-4 mr-1.5" />}
                {tr("Ustaga qaytarish", "Вернуть мастеру")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* 4. YAKUNLASHNI TASDIQLASH MODALI */}
      {confirmTask && (
        <Dialog open onOpenChange={(o) => !o && setConfirmTask(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 [&>button]:hidden shadow-2xl">
            <DialogHeader className="space-y-3">
              <div className="size-14 rounded-2xl bg-emerald-100 dark:bg-emerald-950 text-emerald-600 dark:text-emerald-400 flex items-center justify-center mx-auto shadow-sm">
                <CheckCircle2Icon className="size-8" />
              </div>
              <DialogTitle className="text-center text-base font-bold text-slate-900 dark:text-white">
                {t("wc_confirm_finish_title")}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-center text-xs text-slate-500 dark:text-slate-400 pt-1 space-y-2">
                  <div className="p-3 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700">
                    <strong className="text-slate-900 dark:text-white block text-sm mb-1">{confirmTask.work_name}</strong>
                    <div className="flex items-center justify-center gap-3 font-mono text-xs">
                      <span>#{confirmTask.garage_number}</span>
                      <span>·</span>
                      <span className="text-emerald-700 dark:text-emerald-400 font-bold">+{confirmTask.norm_hours} h</span>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-400">
                    {t("wc_confirm_finish_sub")}
                  </p>
                </div>
              </DialogDescription>
            </DialogHeader>

            <DialogFooter className="grid grid-cols-2 gap-3 pt-4 border-t border-slate-100 dark:border-slate-800 mt-3">
              <Button variant="outline" className="h-11 text-xs rounded-xl border-slate-200 dark:border-slate-700" onClick={() => setConfirmTask(null)}>
                {t("btn_cancel")}
              </Button>
              <Button 
                className="bg-emerald-600 hover:bg-emerald-700 text-white h-11 text-xs rounded-xl font-bold"
                onClick={() => handleCompleteTask(confirmTask.id)}
                disabled={actionLoadingId === confirmTask.id}
              >
                {actionLoadingId === confirmTask.id ? <Loader2 className="size-4 animate-spin mr-1" /> : <CheckIcon className="size-4 mr-1" />}
                {t("wc_btn_yes_finished")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* 5. XAVFSIZLIK QOIDASI MODALI */}
      {viewSafetyTask && (
        <Dialog open onOpenChange={(o) => !o && setViewSafetyTask(null)}>
          <DialogContent className="max-w-2xl sm:max-w-3xl rounded-3xl p-5 sm:p-7 text-xs max-h-[90vh] overflow-y-auto bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 [&>button]:hidden shadow-2xl">
            <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-4 space-y-2">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <div className="flex items-center gap-2">
                  <div className="size-8 rounded-xl bg-rose-600 text-white flex items-center justify-center shadow-sm shrink-0">
                    <ShieldAlertIcon className="size-4" />
                  </div>
                  <span className="text-[11px] font-bold uppercase tracking-wider text-rose-700 dark:text-rose-400 bg-rose-50 dark:bg-rose-950/60 px-2 py-0.5 rounded border border-rose-200 dark:border-rose-800">
                    {t("wc_safety_req_badge")}
                  </span>
                </div>
                {viewSafetyTask.safety_measure?.code && (
                  <Badge className="font-mono bg-slate-900 text-white font-bold text-xs px-2.5 py-1">
                    {viewSafetyTask.safety_measure.code}
                  </Badge>
                )}
              </div>

              <DialogTitle className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-snug pt-1">
                {viewSafetyTask.safety_measure?.title || viewSafetyTask.work_name}
              </DialogTitle>

              <div className="flex items-center gap-3 text-slate-500 dark:text-slate-400 text-[11px] font-medium pt-0.5">
                <span><strong className="text-slate-800 dark:text-slate-200">#{viewSafetyTask.garage_number}</strong> ({viewSafetyTask.work_name})</span>
                <span>·</span>
                <span><strong className="text-emerald-700 dark:text-emerald-400 font-mono">+{viewSafetyTask.norm_hours} h</strong></span>
              </div>
            </DialogHeader>

            <div className="py-4 space-y-4">
              {viewSafetyTask.safety_measure?.description && (
                <div className="p-3 bg-blue-50/60 dark:bg-blue-950/50 border border-blue-200 dark:border-blue-800 rounded-xl text-blue-900 dark:text-blue-200 text-xs leading-relaxed font-medium">
                  {viewSafetyTask.safety_measure.description}
                </div>
              )}

              <div className="p-4 sm:p-5 bg-slate-50 dark:bg-slate-800/50 rounded-2xl border border-slate-200 dark:border-slate-700 space-y-3">
                <div className="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-xs uppercase tracking-wide">
                  <AlertCircleIcon className="size-4 text-rose-600 dark:text-rose-400" /> {t("wc_mandatory_rules")}
                </div>

                {viewSafetyTask.safety_measure?.content ? (
                  <div
                    className="text-xs sm:text-[13px] text-slate-800 dark:text-slate-200 leading-relaxed font-medium space-y-2 [&>ol]:list-decimal [&>ol]:pl-5 [&>ul]:list-disc [&>ul]:pl-5"
                    dangerouslySetInnerHTML={{ __html: sanitizeHtml(viewSafetyTask.safety_measure.content) }}
                  />
                ) : (
                  <div className="text-xs sm:text-[13px] text-slate-700 dark:text-slate-300 leading-relaxed space-y-2">
                    <p>{tr("1. Shaxsiy himoya vositalari (kaska, maxsus kiyim, qo'lqop) kiyilishi shart.", "1. Средства индивидуальной защиты (каска, спецодежда, перчатки) обязательны.")}</p>
                    <p>{tr("2. Dvigatel o'chirilgan va g'ildiraklarga tirgak (boshmak) qo'yilgan bo'lishi lozim.", "2. Двигатель заглушен, установлены противооткатные упоры.")}</p>
                  </div>
                )}
              </div>

              <div className="p-3.5 bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800 rounded-xl flex items-start gap-2.5 text-amber-900 dark:text-amber-200 text-[11px] leading-relaxed">
                <CheckCircle2Icon className="size-4 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                <span>{t("wc_safety_warning")}</span>
              </div>
            </div>

            <DialogFooter className="border-t border-slate-100 dark:border-slate-800 pt-3 flex flex-col sm:flex-row items-center justify-between gap-2">
              <span className="text-[11px] text-slate-400 text-center sm:text-left">
                {t("wc_safety_footer_hint")}
              </span>
              <Button 
                onClick={() => setViewSafetyTask(null)}
                className="w-full sm:w-auto bg-emerald-600 hover:bg-emerald-700 text-white font-bold h-10 px-6 rounded-xl shadow-sm text-xs flex items-center justify-center gap-2"
              >
                <CheckIcon className="size-4" />
                {t("wc_btn_agree_safety")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ 6. MARKAZIY CHROYLI XABARLAR MODALI (ALERT O'RNIGA) ═══════════════ */}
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