"use client";
import { useEffect, useMemo, useRef, useState, useCallback } from "react";
import {
  AlertTriangleIcon, ClipboardListIcon,
  SearchIcon, PackageIcon, CheckCircle2Icon, XCircleIcon, Loader2, TruckIcon,
  UserCheckIcon, SunIcon, MoonIcon, ArrowRightIcon,
  ArrowDownToDotIcon, ShieldCheckIcon, CheckCheckIcon, RefreshCwIcon,
  LayersIcon, ShieldAlertIcon, SparklesIcon, AlertCircleIcon,
  SendIcon, BanIcon, HistoryIcon, UsersIcon, CheckSquareIcon, SquareIcon, ZapIcon, UndoIcon
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { DatePicker } from "@/components/ui/date-picker";
import { ReasonSelect } from "@/components/reason-select";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription,
  DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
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

/** Ishchiga biriktirish / qayta biriktirish mumkin bo'lgan holatlar (backend bilan bir xil) */
const ASSIGNABLE_STATUSES: WorkStatus[] = ["pending", "assigned", "in_progress"];

interface PartItem {
  name: string;
  part_number?: string | null;
  quantity: number;
  unit: string;
}

interface SafetyMeasureInfo {
  id: number;
  code?: string | null;
  title: string;
  description?: string | null;
  content?: string | null;
  hazard_group?: number;
}

interface WorkOrder {
  id: number;
  order_number: string;
  work_date: string;
  shift_type: "day" | "night";
  plan_id: number;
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
  worker_tabel_number?: string | null;
  rejection_reason?: string | null;
  tn_inspection_result?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
  parts?: PartItem[];
  safety_measure?: SafetyMeasureInfo | null;
  carryover_id?: number | null;
  is_carryover?: boolean;
  reglament_work_id?: number | null;
  reason_name?: string | null;
  reason_category?: "worker" | "master" | "tn" | null;
}

/** Chilangar "Bajara olmayman" deb ustaga qaytargan — usta qaror qilishi kerak (qayta biriktirish yoki bajarilmadi) */
const isDeclinedByWorker = (o: WorkOrder) => o.status === "assigned" && o.reason_category === "worker";

interface MaintenancePlan {
  id: number;
  plan_date: string;
  shift_type: "day" | "night";
  machine_id: number;
  garage_number: string;
  machine_model?: string | null;
  txk_type: string;
  moto_hours: number;
  status: "planned" | "confirmed" | "accepted" | "in_progress" | "completed" | "cancelled";
  work_orders_count: number;
  brigade_name?: string | null;
}

interface Worker {
  id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  rank: number;
  is_field_worker: boolean;
  is_active: boolean;
}

interface ActiveShiftInfo {
  id: number;
  shift_date: string;
  shift_type: "day" | "night";
  status: "open" | "closed";
  brigade_name?: string | null;
  opened_at?: string | null;
}

interface ShiftRosterItem {
  id: number;
  worker_id: number;
  tabel_number: string;
  is_present: boolean;
  absence_reason?: string | null;
  replacement_worker_id?: number | null;
  worker_name?: string | null;
  worker_profession?: string | null;
  replacement_worker_name?: string | null;
}

interface ShiftFull {
  id: number;
  shift_date: string;
  shift_type: "day" | "night";
  status: "open" | "closed";
  brigade_name?: string | null;
  roster: ShiftRosterItem[];
}

interface AssignableWorker {
  id: number;
  full_name: string;
  profession: string;
  tabel_number: string;
  replacementFor?: string | null;
}

const calculateDuration = (start: string | null | undefined, end: string | null | undefined, notStartedTxt: string) => {
  if (!start) return { text: notStartedTxt, isLate: false };
  let s = start.trim();
  if (s.includes(" ") && !s.includes("T")) s = s.replace(" ", "T");
  const startDate = new Date(s);
  if (isNaN(startDate.getTime())) return { text: notStartedTxt, isLate: false };

  let endDate = new Date();
  if (end) {
    let e = end.trim();
    if (e.includes(" ") && !e.includes("T")) e = e.replace(" ", "T");
    const parsedEnd = new Date(e);
    if (!isNaN(parsedEnd.getTime())) endDate = parsedEnd;
  }

  const diffMs = Math.max(0, endDate.getTime() - startDate.getTime());
  const hours = Math.floor(diffMs / 3600000);
  const minutes = Math.floor((diffMs % 3600000) / 60000);
  let text = "";
  if (hours > 0) text += `${hours}h `;
  text += `${minutes}m`;
  return { text: text.trim(), isLate: false };
};

export default function JournalPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const ORDER_STATUS_META: Record<string, { label: string; color: string }> = useMemo(() => ({
    pending: { label: t("wo_pending"), color: "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700" },
    assigned: { label: t("wo_assigned"), color: "bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800" },
    in_progress: { label: t("wo_in_progress"), color: "bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800" },
    done_by_worker: { label: t("wo_done_by_worker"), color: "bg-purple-50 dark:bg-purple-950/60 text-purple-700 dark:text-purple-300 border-purple-200 dark:border-purple-800" },
    checked_by_master: { label: t("wo_checked_by_master"), color: "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border-indigo-200 dark:border-indigo-800" },
    accepted: { label: t("wo_accepted"), color: "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800" },
    rejected: { label: t("wo_rejected"), color: "bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800" },
    skipped: { label: t("wo_skipped"), color: "bg-slate-100 dark:bg-slate-800 text-slate-500 border-slate-200 dark:border-slate-700" },
  }), [t]);

  const [selectedDate, setSelectedDate] = useState<Date | undefined>(new Date());
  const [selectedShift, setSelectedShift] = useState<"day" | "night">("day");
  const [activeShift, setActiveShift] = useState<ActiveShiftInfo | null>(null);

  const isInitialSyncDone = useRef(false);
  const activeParamsRef = useRef({ dateStr: "", shift: "day" });

  const selectedDateStr = useMemo(() => {
    const d = selectedDate || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }, [selectedDate]);

  activeParamsRef.current = { dateStr: selectedDateStr, shift: selectedShift };

  const [userRole, setUserRole] = useState<string>("master");
  const [, setCurrentUser] = useState<any>(null);

  const [plans, setPlans] = useState<MaintenancePlan[]>([]);
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([]);
  const [workers, setWorkers] = useState<Worker[]>([]);
  const [shiftData, setShiftData] = useState<ShiftFull | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [autoAssigning, setAutoAssigning] = useState(false);

  const [expandedPlanId, setExpandedPlanId] = useState<number | null>(null);
  const [taskSearch, setTaskSearch] = useState("");

  // ═══════════════ MARKAZIY MODAL (ALERT VA CONFIRM O'RNIGA) ═══════════════
  const [modalDialog, setModalDialog] = useState<{
    open: boolean;
    type: "success" | "error" | "warning" | "confirm";
    title: string;
    message: string;
    onConfirm?: () => void;
  }>({
    open: false,
    type: "success",
    title: "",
    message: "",
  });

  const showNotice = (type: "success" | "error" | "warning", title: string, message: string) => {
    setModalDialog({ open: true, type, title, message });
  };

  const showConfirm = (title: string, message: string, onConfirm: () => void) => {
    setModalDialog({ open: true, type: "confirm", title, message, onConfirm });
  };
  // ✅ BIR NECHTA ISHNI TANLASH (MULTI-SELECT)
  const [selectedOrderIds, setSelectedOrderIds] = useState<number[]>([]);
  const [batchAssignModalOpen, setBatchAssignModalOpen] = useState(false);

  // Modallar holati
  const [assignModal, setAssignModal] = useState<WorkOrder | null>(null);
  const [confirmTask, setConfirmTask] = useState<WorkOrder | null>(null);
  const [actionMode, setActionMode] = useState<"tn_accept" | "master_accept" | "reject">("master_accept");
  const [actionReason, setActionReason] = useState("");
  const [tnInspectionResult, setTnInspectionResult] = useState("Soz, ekspluatatsiyaga yaroqli");
  const [submitting, setSubmitting] = useState(false);
  const [actionReasonId, setActionReasonId] = useState<number | null>(null);
  const [skipTask, setSkipTask] = useState<WorkOrder | null>(null);
  const [skipReasonId, setSkipReasonId] = useState<number | null>(null);
  const [skipComment, setSkipComment] = useState("");
  const [viewSafetyOrder, setViewSafetyOrder] = useState<WorkOrder | null>(null);

  const [releaseModalOpen, setReleaseModalOpen] = useState(false);
  const [selectedReleasePlanId, setSelectedReleasePlanId] = useState<number | null>(null);
  const [releaseNote, setReleaseNote] = useState("TXK ishlari yakunlandi, texnika ekspluatatsiyaga chiqarildi");
  const [releasing, setReleasing] = useState(false);
  // Usta keyingi TXK ga O'TKAZMASLIKNI tanlagan topshiriqlar (sukut: hammasi o'tkaziladi)
  const [noCarryIds, setNoCarryIds] = useState<Set<number>>(new Set());

  const [rejectPlanModal, setRejectPlanModal] = useState<MaintenancePlan | null>(null);
  const [rejectPlanReason, setRejectPlanReason] = useState("");
  const [rejectingPlan, setRejectingPlan] = useState(false);

  const inWorkshopPlans = useMemo(() => {
    return plans.filter(p => p.status === "accepted" || p.status === "in_progress");
  }, [plans]);

  // Smenadagi biriktirilishi mumkin bo'lgan ishchilar
  const assignableWorkers = useMemo<AssignableWorker[]>(() => {
    if (!shiftData) return [];
    const result: AssignableWorker[] = [];
    const seen = new Set<number>();

    const push = (w: AssignableWorker) => {
      if (seen.has(w.id)) return;
      seen.add(w.id);
      result.push(w);
    };

    for (const r of shiftData.roster || []) {
      if (r.is_present) {
        push({
          id: r.worker_id,
          full_name: r.worker_name || `#${r.tabel_number}`,
          profession: r.worker_profession || "",
          tabel_number: r.tabel_number,
          replacementFor: null,
        });
      } else if (r.replacement_worker_id) {
        const info = workers.find(w => w.id === r.replacement_worker_id);
        push({
          id: r.replacement_worker_id,
          full_name: r.replacement_worker_name || info?.full_name || `ID ${r.replacement_worker_id}`,
          profession: info?.profession || "",
          tabel_number: info?.tabel_number || "",
          replacementFor: r.worker_name || `#${r.tabel_number}`,
        });
      }
    }
    return result;
  }, [shiftData, workers]);

  const activeReasonCategory = useMemo(() => {
    if (confirmTask?.status === "checked_by_master" || userRole === "inspector") {
      return "tn";
    }
    return "master";
  }, [confirmTask, userRole]);

  useEffect(() => {
    setActionReasonId(null);
    setActionReason("");
  }, [confirmTask, actionMode]);

  useEffect(() => {
    const s = getSession();
    if (s?.user) {
      setCurrentUser(s.user);
      const r = (s.user.role || "").toLowerCase();
      setUserRole(r);
    }
  }, []);

  const loadData = useCallback(async (targetDate = activeParamsRef.current.dateStr, targetShift = activeParamsRef.current.shift, showLoader = false) => {
    if (!targetDate) return;
    try {
      if (showLoader) setLoading(true);

      const [plansData, ordersData, workersData, shiftsData] = await Promise.all([
        // include_active: TXK bir necha smenaga cho'zilsa ham uchastkadagi texnika (oldingi smenada qabul qilingan) ko'rinadi
        api.get<MaintenancePlan[]>(`/api/maintenance-plans?plan_date=${targetDate}&shift_type=${targetShift}&include_active=true`),
        api.get<WorkOrder[]>(`/api/work-orders?work_date=${targetDate}&shift_type=${targetShift}&include_active=true`),
        api.get<Worker[]>("/api/workers?active_only=true&field_workers_only=true").catch(() => [] as Worker[]),
        api.get<ShiftFull[]>(`/api/shifts?shift_date=${targetDate}&shift_type=${targetShift}`).catch(() => [] as ShiftFull[]),
      ]);

      const pList = plansData || [];
      setPlans(pList);
      setWorkOrders(ordersData || []);
      setWorkers(workersData || []);

      const sList = shiftsData || [];
      setShiftData(sList.find(s => s.status === "open") || sList[0] || null);

      setExpandedPlanId((prev) => {
        if (pList.length === 0) return null;
        if (prev && pList.some((p) => p.id === prev)) return prev;
        return pList[0].id;
      });
    } catch (e: any) {
      console.error("Yuklashda xato:", e);
    } finally {
      if (showLoader) setLoading(false);
    }
  }, []);

  const checkAndSyncActiveShift = useCallback(async () => {
    try {
      const active = await api.get<ActiveShiftInfo | null>("/api/shifts/current/active");
      if (active && active.status === "open") {
        setActiveShift(active);
        const [y, m, d] = active.shift_date.split("-").map(Number);
        setSelectedDate(new Date(y, m - 1, d));
        setSelectedShift(active.shift_type);
        return active;
      } else {
        setActiveShift(null);
      }
    } catch (err) {
      console.warn("Faol smena tekshirilmadi:", err);
    }
    return null;
  }, []);

  useEffect(() => {
    let isCancelled = false;
    const initializePage = async () => {
      setLoading(true);
      let targetDateStr = selectedDateStr;
      let targetShift: "day" | "night" = selectedShift;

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

    initializePage();

    const timer = setInterval(() => {
      if (isInitialSyncDone.current) {
        loadData(activeParamsRef.current.dateStr, activeParamsRef.current.shift, false);
      }
    }, 30000);

    return () => {
      isCancelled = true;
      clearInterval(timer);
    };
  }, [checkAndSyncActiveShift, loadData]);

  useEffect(() => {
    if (!isInitialSyncDone.current) return;
    loadData(selectedDateStr, selectedShift, true);
  }, [selectedDateStr, selectedShift, loadData]);

  const loadPlanOrdersDirectly = async (planId: number) => {
    try {
      const data = await api.get<WorkOrder[]>(`/api/work-orders?plan_id=${planId}`);
      if (data && data.length > 0) {
        setWorkOrders(prev => {
          const others = prev.filter(w => w.plan_id !== planId);
          return [...others, ...data];
        });
      }
    } catch {}
  };

  useEffect(() => {
    if (expandedPlanId) {
      loadPlanOrdersDirectly(expandedPlanId);
      setSelectedOrderIds([]); // texnika o'zgarsa tanlovni tozalash
    }
  }, [expandedPlanId]);

  // ✅ BIR BIRIKTIRISH (BITTA ISH UCHUN)
  const handleAssignWorker = async (workerId: number) => {
    if (!assignModal) return;

    try {
      setSubmitting(true);
      await api.post(`/api/work-orders/${assignModal.id}/assign`, {
        worker_id: workerId,
        due_at: new Date(Date.now() + 10 * 3600 * 1000).toISOString(),
      });
      await loadData();
      if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
      setAssignModal(null);
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setSubmitting(false);
    }
  };

  // ✅ GURUHLAB BIRIKTIRISH (BIR NECHTA ISH UCHUN)
  const handleBatchAssign = async (workerId: number) => {
    const assignableIds = workOrders
      .filter(w => selectedOrderIds.includes(w.id) && ASSIGNABLE_STATUSES.includes(w.status))
      .map(w => w.id);
    if (assignableIds.length === 0) return;

    try {
      setSubmitting(true);
      await api.post("/api/work-orders/bulk-assign", {
        order_ids: assignableIds,
        worker_id: workerId,
        due_at: new Date(Date.now() + 10 * 3600 * 1000).toISOString(),
      });
      await loadData();
      if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
      setBatchAssignModalOpen(false);
      setSelectedOrderIds([]);
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setSubmitting(false);
    }
  };

  // ✅ GURUHLAB USTA QABULI (BATCH MASTER ACCEPT)
  const handleBatchMasterAccept = () => {
    const doneOrders = workOrders.filter(
      w => selectedOrderIds.includes(w.id) && w.status === "done_by_worker"
    );
    if (doneOrders.length === 0) return;

    showConfirm(
      tr("Usta qabuli", "Приём мастером"),
      tr(
        `Tanlangan ${doneOrders.length} ta bajarilgan topshiriqni qabul qilishni tasdiqlaysizmi?`,
        `Подтверждаете приём ${doneOrders.length} выполненных заданий?`
      ),
      async () => {
        try {
          setSubmitting(true);
          const res = await api.post<WorkOrder[]>("/api/work-orders/batch-action", {
            order_ids: doneOrders.map(o => o.id),
            action: "master_accept",
          });
          await loadData();
          if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
          setSelectedOrderIds([]);
          const n = Array.isArray(res) ? res.length : doneOrders.length;
          showNotice(
            n === doneOrders.length ? "success" : "warning",
            tr("Qabul qilindi", "Принято"),
            n === doneOrders.length
              ? tr(`${n} ta ish usta tomonidan qabul qilindi.`, `Мастером принято заданий: ${n}.`)
              : tr(`${n} / ${doneOrders.length} ta ish qabul qilindi (qolganlarining holati o'zgargan — ma'lumot yangilandi).`,
                   `Принято ${n} из ${doneOrders.length} (статус остальных изменился — данные обновлены).`)
          );
        } catch (err: any) {
          showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
        } finally {
          setSubmitting(false);
        }
      }
    );
  };

  // ✅ GURUHLAB TEXNIK NAZORAT (TN) TASDIG'I
  const handleBatchTnAccept = () => {
    const checkedOrders = workOrders.filter(
      w => selectedOrderIds.includes(w.id) && w.status === "checked_by_master"
    );
    if (checkedOrders.length === 0) return;

    showConfirm(
      tr("Texnik nazorat qabuli", "Приём технадзором"),
      tr(
        `Usta tekshirgan ${checkedOrders.length} ta topshiriqni qabul qilishni (TN tasdig'i) tasdiqlaysizmi?`,
        `Подтверждаете приём технадзором ${checkedOrders.length} проверенных заданий?`
      ),
      async () => {
        try {
          setSubmitting(true);
          const res = await api.post<WorkOrder[]>("/api/work-orders/batch-action", {
            order_ids: checkedOrders.map(o => o.id),
            action: "tn_accept",
            tn_inspection_result: locale === "ru" ? "Исправен, пригоден к эксплуатации" : "Soz, ekspluatatsiyaga yaroqli",
          });
          await loadData();
          if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
          setSelectedOrderIds([]);
          const n = Array.isArray(res) ? res.length : checkedOrders.length;
          showNotice(
            n === checkedOrders.length ? "success" : "warning",
            tr("Qabul qilindi", "Принято"),
            n === checkedOrders.length
              ? tr(`${n} ta topshiriq texnik nazorat tomonidan tasdiqlandi.`, `Технадзором утверждено заданий: ${n}.`)
              : tr(`${n} / ${checkedOrders.length} ta topshiriq tasdiqlandi (qolganlarining holati o'zgargan — ma'lumot yangilandi).`,
                   `Утверждено ${n} из ${checkedOrders.length} (статус остальных изменился — данные обновлены).`)
          );
        } catch (err: any) {
          showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
        } finally {
          setSubmitting(false);
        }
      }
    );
  };

  // ✅ ⚡ OLDINGI TXK TAQSIMOTINI QO'LLASH (AQLIY BIRIKTIRISH)
  const handleAutoAssignFromHistory = () => {
    if (!expandedPlanId) return;

    showConfirm(
      tr("Avtomatik taqsimlash", "Авто-распределение"),
      tr(
        "Ushbu texnikaning o'tgan safargi TXK taqsimoti bugungi smena xodimlariga avtomatik qo'llansinmi?",
        "Применить распределение работ с предыдущего ТО этой техники?"
      ),
      async () => {
        setAutoAssigning(true);
        try {
          const res = await api.post<{
            assigned_count: number;
            substituted_count: number;
            unassigned_count: number;
            message: string;
          }>("/api/work-orders/auto-assign-from-history", {
            plan_id: expandedPlanId,
          });

          showNotice("success", tr("Taqsimlandi", "Распределено"), res.message);
          await loadData();
          await loadPlanOrdersDirectly(expandedPlanId);
        } catch (err: any) {
          showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
        } finally {
          setAutoAssigning(false);
        }
      }
    );
  };

  const handleAcceptPlan = (planId: number, garageNumber: string) => {
    showConfirm(
      tr("Texnikani qabul qilish", "Приём техники"),
      tr(`#${garageNumber} texnikasini TXK uchastkasiga qabul qilasizmi?`, `Принять технику #${garageNumber} в участок ТО?`),
      async () => {
        try {
          await api.post(`/api/maintenance-plans/${planId}/action`, { action: "accept" });
          await loadData();
          if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
          showNotice("success", tr("Qabul qilindi", "Принято"), tr("Texnika TXK uchastkasiga qabul qilindi.", "Техника принята в участок ТО."));
        } catch (err: any) {
          showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
        }
      }
    );
  };

  const handleRejectPlanSubmit = async () => {
    if (!rejectPlanModal) return;
    if (!rejectPlanReason.trim() || rejectPlanReason.trim().length < 3) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Укажите причину отказа!", "Rad etish sababini batafsil yozing!"));
    }

    setRejectingPlan(true);
    try {
      await api.post(`/api/maintenance-plans/${rejectPlanModal.id}/action`, {
        action: "cancel",
        reason: rejectPlanReason.trim(),
      });
      setRejectPlanModal(null);
      setRejectPlanReason("");
      await loadData();
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setRejectingPlan(false);
    }
  };

  const handleForceGenerateOrders = async (planId: number) => {
    setGenerating(true);
    try {
      await api.post<any>(`/api/maintenance-plans/${planId}/accept-and-generate`);
      await loadData();
      await loadPlanOrdersDirectly(planId);
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setGenerating(false);
    }
  };

  const openConfirmModal = (order: WorkOrder, targetMode: "master_accept" | "tn_accept") => {
    setConfirmTask(order);
    setActionMode(targetMode);
    if (targetMode === "tn_accept") {
      setTnInspectionResult(locale === "ru" ? "Исправен, пригоден к эксплуатации" : "Soz, ekspluatatsiyaga yaroqli");
    }
  };

  const handleSubmitAction = async () => {
    if (!confirmTask) return;

    if (actionMode === "reject" && !actionReasonId) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Выберите причину возврата!", "Qaytarish sababini tanlang!"));
    }

    try {
      setSubmitting(true);
      const payload: any = { action: actionMode };

      if (actionMode === "tn_accept") {
        payload.tn_inspection_result = tnInspectionResult.trim() || "Soz, ekspluatatsiyaga yaroqli";
      } else if (actionMode === "reject") {
        payload.reason_id = actionReasonId;
        if (actionReason.trim()) payload.comment = actionReason.trim();
      }

      await api.post(`/api/work-orders/${confirmTask.id}/action`, payload);

      await loadData();
      if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
      setConfirmTask(null);
      setActionReason("");
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleSkipSubmit = async () => {
    if (!skipTask) return;
    if (!skipReasonId) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Qaytarish sababini tanlang!", "Выберите причину возврата!"));
    }
    try {
      setSubmitting(true);
      await api.post(`/api/work-orders/${skipTask.id}/action`, {
        action: "skip",
        reason_id: skipReasonId,
        comment: skipComment.trim() || undefined,
      });
      await loadData();
      if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
      setSkipTask(null);
      setSkipReasonId(null);
      setSkipComment("");
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setSubmitting(false);
    }
  };

  const openReleaseModal = () => {
    const defaultId = (expandedPlanId && inWorkshopPlans.some(p => p.id === expandedPlanId))
      ? expandedPlanId
      : (inWorkshopPlans[0]?.id ?? null);
    setSelectedReleasePlanId(defaultId);
    setNoCarryIds(new Set());
    setReleaseNote(locale === "ru" ? "Работы ТО завершены, техника выпущена на линию" : "TXK ishlari yakunlandi, texnika ekspluatatsiyaga chiqarildi");
    setReleaseModalOpen(true);
  };

  const handleReleaseMachine = async () => {
    if (!selectedReleasePlanId) return;

    setReleasing(true);
    try {
      await api.post(`/api/maintenance-plans/${selectedReleasePlanId}/action`, {
        action: "complete",
        reason: releaseNote.trim() || undefined,
        no_carry_ids: releaseCarryCandidates
          .filter((w) => noCarryIds.has(w.id))
          .map((w) => w.id),
      });

      setReleaseModalOpen(false);
      await loadData();
      if (expandedPlanId) await loadPlanOrdersDirectly(expandedPlanId);
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setReleasing(false);
    }
  };

  const selectedPlan = useMemo(() => {
    return plans.find(p => p.id === expandedPlanId) || null;
  }, [plans, expandedPlanId]);

  const selectedPlanOrders = useMemo(() => {
    if (!selectedPlan) return [];
    return workOrders.filter(w => w.plan_id === selectedPlan.id);
  }, [workOrders, selectedPlan]);

  const filteredOrders = useMemo(() => {
    if (!taskSearch.trim()) return selectedPlanOrders;
    const q = taskSearch.toLowerCase();
    return selectedPlanOrders.filter(o => 
      o.work_name.toLowerCase().includes(q) || 
      (o.item_number && o.item_number.toLowerCase().includes(q))
    );
  }, [selectedPlanOrders, taskSearch]);

  const totalNormHoursForPlan = useMemo(() => {
    return selectedPlanOrders.reduce((sum, o) => sum + (o.norm_hours || 0), 0);
  }, [selectedPlanOrders]);

  const releaseTargetPlan = useMemo(() => {
    return plans.find(p => p.id === selectedReleasePlanId) || null;
  }, [plans, selectedReleasePlanId]);

  const releaseTargetOrders = useMemo(() => {
    if (!releaseTargetPlan) return [];
    return workOrders.filter(w => w.plan_id === releaseTargetPlan.id);
  }, [workOrders, releaseTargetPlan]);

  const releaseUnfinishedCount = useMemo(() => {
    return releaseTargetOrders.filter(w =>
      w.status === "pending" || w.status === "assigned" || w.status === "in_progress" || w.status === "rejected"
    ).length;
  }, [releaseTargetOrders]);

  // Chiqarilganda bajarilmagan bo'lib qoladigan, reglamentdagi ishlar — keyingi TXK ga qoldirish nomzodlari
  const releaseCarryCandidates = useMemo(() => {
    return releaseTargetOrders.filter(w =>
      w.reglament_work_id != null &&
      ["pending", "assigned", "in_progress", "rejected", "skipped"].includes(w.status)
    );
  }, [releaseTargetOrders]);

  const releaseCarryCount = releaseCarryCandidates.filter(w => !noCarryIds.has(w.id)).length;

  const toggleNoCarry = (id: number) => {
    setNoCarryIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  };

  const groupedOrders = useMemo(() => {
    const groups: { sectionKey: string; hour: number; label: string; orders: WorkOrder[] }[] = [];
    const map = new Map<string, WorkOrder[]>();

    filteredOrders.forEach(o => {
      let key = o.txk_type || selectedPlan?.txk_type || "TXK-Asosiy";
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(o);
    });

    map.forEach((list, key) => {
      list.sort((a, b) => (a.item_number || "").localeCompare(b.item_number || "", undefined, { numeric: true }));
      const match = key.match(/\d+/);
      const hour = match ? parseInt(match[0], 10) : 0;

      groups.push({
        sectionKey: key,
        hour,
        label: hour > 0 ? (locale === "ru" ? `Работы периодичности ${hour} ч` : `${hour} soatlik davriylik ishlari`) : key,
        orders: list,
      });
    });

    return groups.sort((a, b) => a.hour - b.hour);
  }, [filteredOrders, selectedPlan, locale]);

  // ✅ CHECKBOX LOGIC (rolga qarab: usta — biriktirish va usta qabuli, TN — TN tasdig'i, admin — hammasi)
  const isMasterRole = userRole === "master" || userRole === "admin";
  const isTnRole = userRole === "inspector" || userRole === "admin";
  const canSelectRows = isMasterRole || isTnRole;
  const planIsOpen = !!selectedPlan && selectedPlan.status !== "cancelled";

  const isOrderSelectable = (o: WorkOrder): boolean => {
    if (!planIsOpen) return false;
    // TXK dan chiqarilgan rejada qayta biriktirib bo'lmaydi (backend ham rad etadi)
    if (isMasterRole && selectedPlan?.status !== "completed" && ASSIGNABLE_STATUSES.includes(o.status)) return true;
    if (isMasterRole && o.status === "done_by_worker") return true;
    if (isTnRole && o.status === "checked_by_master") return true;
    return false;
  };

  /** Asosiy galichka: shu rol TASDIQLASHI kerak bo'lgan barcha ishlar (qidiruv filtri hisobga olinadi). */
  const approvableIds = useMemo(() => {
    if (!planIsOpen) return [] as number[];
    return filteredOrders
      .filter(o => (isMasterRole && o.status === "done_by_worker") || (isTnRole && o.status === "checked_by_master"))
      .map(o => o.id);
  }, [filteredOrders, planIsOpen, isMasterRole, isTnRole]);

  const allApprovableSelected = approvableIds.length > 0 && approvableIds.every(id => selectedOrderIds.includes(id));
  const someApprovableSelected = approvableIds.some(id => selectedOrderIds.includes(id));

  const toggleSelectAllApprovable = () => {
    if (allApprovableSelected) {
      setSelectedOrderIds(prev => prev.filter(id => !approvableIds.includes(id)));
    } else {
      setSelectedOrderIds(prev => Array.from(new Set([...prev, ...approvableIds])));
    }
  };

  const toggleSelectOrder = (id: number) => {
    setSelectedOrderIds(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
    );
  };

  const toggleSelectSection = (orders: WorkOrder[]) => {
    const actionableIds = orders.filter(isOrderSelectable).map(o => o.id);
    const allSelected = actionableIds.length > 0 && actionableIds.every(id => selectedOrderIds.includes(id));

    if (allSelected) {
      setSelectedOrderIds(prev => prev.filter(id => !actionableIds.includes(id)));
    } else {
      setSelectedOrderIds(prev => Array.from(new Set([...prev, ...actionableIds])));
    }
  };

  if (loading && plans.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-screen gap-3">
        <Loader2 className="size-8 animate-spin text-blue-600" />
        <span className="text-xs text-slate-500 dark:text-slate-400">
          {locale === "ru" ? "Загрузка журнала..." : "Jurnal ma'lumotlari yuklanmoqda..."}
        </span>
      </div>
    );
  }

  // Ekranga to'liq moslashadi: 100dvh - header(68) - layout chekinishi(48/64) - footer(40) — reglament sahifasi bilan bir xil
  return (
    <div className="w-full flex flex-col text-xs gap-2.5 relative min-h-[calc(100dvh-140px)] lg:min-h-[420px] lg:h-[calc(100dvh-158px)] xl:h-[calc(100dvh-174px)] lg:overflow-hidden">
      
      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3 shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-slate-900 dark:bg-blue-600 flex items-center justify-center text-white shrink-0 shadow-sm">
            <ClipboardListIcon className="size-4" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white leading-tight">
                {t("jrn_title")}
              </h1>
              {activeShift ? (
                <Badge className="bg-emerald-600 text-white font-mono text-[10px] flex items-center gap-1">
                  {t("active_shift_badge")} ({activeShift.shift_type === "day" ? t("day_shift") : t("night_shift")})
                </Badge>
              ) : (
                <Badge variant="outline" className="bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800 text-[10px]">
                  {t("no_active_shift")}
                </Badge>
              )}
            </div>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 font-medium mt-0.5">
              {activeShift && activeShift.brigade_name ? (
                <span>{t("current_brigade")}: <strong className="text-blue-700 dark:text-blue-400">{activeShift.brigade_name}</strong></span>
              ) : (
                t("jrn_sub")
              )}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <Button
            onClick={openReleaseModal}
            disabled={inWorkshopPlans.length === 0}
            className="h-8 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm flex items-center gap-1.5 disabled:opacity-50"
          >
            <SendIcon className="size-3.5" /> {t("jrn_btn_release")} ({inWorkshopPlans.length})
          </Button>

          <div className="w-36">
            <DatePicker date={selectedDate} setDate={setSelectedDate} className="h-8 text-xs font-bold" />
          </div>

          <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-800 p-0.5 rounded-lg border border-slate-200 dark:border-slate-700">
            <button
              onClick={() => setSelectedShift("day")}
              className={cn(
                "px-2.5 py-1 rounded-md text-[11px] font-bold flex items-center gap-1 transition-all",
                selectedShift === "day" ? "bg-amber-500 text-white shadow-sm" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <SunIcon className="size-3" /> {t("day_shift")}
            </button>
            <button
              onClick={() => setSelectedShift("night")}
              className={cn(
                "px-2.5 py-1 rounded-md text-[11px] font-bold flex items-center gap-1 transition-all",
                selectedShift === "night" ? "bg-indigo-600 text-white shadow-sm" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <MoonIcon className="size-3" /> {t("night_shift")}
            </button>
          </div>

          <Button 
            variant="outline" 
            size="sm" 
            onClick={async () => {
              await checkAndSyncActiveShift();
              await loadData();
            }} 
            className="h-8 px-2.5 text-xs font-bold bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200"
          >
            <RefreshCwIcon className="size-3 mr-1 text-slate-500" /> {t("refresh")}
          </Button>
        </div>
      </div>

      {/* 2. ASOSIY MAYDON */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-2.5 min-h-0">
        
        {/* CHAP PANEL: TEXNIKALAR */}
        <div className="lg:col-span-3 xl:col-span-2 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 min-h-0 max-h-[45dvh] lg:max-h-none">
          <div className="px-3 py-2.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-800/50 flex items-center justify-between shrink-0 m-0">
            <span className="font-bold text-slate-900 dark:text-white text-[11px]">
              {t("workshop_techs")} ({plans.length})
            </span>
          </div>

          <div className="flex-1 overflow-y-auto p-1.5 space-y-1.5">
            {plans.length === 0 ? (
              <div className="text-center py-16 text-slate-400 text-xs">
                {t("jrn_no_machines")}
              </div>
            ) : (
              plans.map((p) => {
                const isSelected = expandedPlanId === p.id;
                const isWaitingAccept = p.status === "confirmed";
                const isDone = p.status === "completed";
                const isCancelled = p.status === "cancelled";
                const pOrders = workOrders.filter(w => w.plan_id === p.id);
                const sumHours = pOrders.reduce((sum, o) => sum + (o.norm_hours || 0), 0);

                return (
                  <div
                    key={p.id}
                    onClick={() => setExpandedPlanId(p.id)}
                    className={cn(
                      "p-2 rounded-lg border transition-all cursor-pointer flex flex-col gap-1",
                      isSelected 
                        ? "bg-blue-50/70 dark:bg-blue-950/40 border-blue-500 shadow-sm" 
                        : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700",
                      isCancelled && "opacity-60 bg-slate-50 dark:bg-slate-950"
                    )}
                  >
                    <div className="flex items-center justify-between">
                      <Badge className="font-mono bg-slate-900 text-white text-[11px] px-1.5 py-0.2">
                        #{p.garage_number}
                      </Badge>
                      <div className="flex items-center gap-1">
                        {(() => {
                          const n = workOrders.filter(w => w.plan_id === p.id && isDeclinedByWorker(w)).length;
                          return n > 0 ? (
                            <span
                              className="inline-flex items-center gap-0.5 text-[9px] font-bold text-amber-800 dark:text-amber-300 bg-amber-100 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1 rounded"
                              title={tr(`${n} ta ishni chilangar ustaga qaytargan`, `Слесарь вернул мастеру заданий: ${n}`)}
                            >
                              <UndoIcon className="size-2.5" /> {n}
                            </span>
                          ) : null;
                        })()}
                        <Badge variant="outline" className="text-[9px] font-mono text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950 border-blue-200 dark:border-blue-800 font-bold px-1">
                          {p.txk_type}
                        </Badge>
                      </div>
                    </div>

                    <div className="font-bold text-slate-900 dark:text-white text-[11px] truncate">
                      {p.machine_model}
                    </div>

                    {(p.plan_date !== selectedDateStr || p.shift_type !== selectedShift) && (
                      <div
                        className="text-[9.5px] font-semibold text-amber-700 dark:text-amber-300 truncate"
                        title={tr("TXK oldingi smenada boshlangan va davom etmoqda", "ТО начато в предыдущую смену и продолжается")}
                      >
                        {tr("Davom etmoqda", "Продолжается")} · {p.plan_date.split("-").reverse().join(".")} {p.shift_type === "day" ? tr("kun", "день") : tr("tun", "ночь")}
                      </div>
                    )}

                    <div className="flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400 pt-1 border-t border-slate-100 dark:border-slate-800">
                      <span>{t("jrn_works_lbl")}: <strong className={cn(pOrders.length > 0 ? "text-blue-700 dark:text-blue-400 font-bold" : "text-slate-400")}>{pOrders.length}</strong></span>
                      <span className="font-mono text-emerald-700 dark:text-emerald-400 font-bold">{sumHours.toFixed(1)}h</span>
                    </div>

                    {isWaitingAccept ? (
                      <div className="grid grid-cols-2 gap-1 mt-1">
                        <Button
                          size="sm"
                          disabled={userRole !== "master" && userRole !== "admin"}
                          onClick={(e) => { e.stopPropagation(); handleAcceptPlan(p.id, p.garage_number); }}
                          className="h-6.5 bg-amber-500 hover:bg-amber-600 text-white font-bold text-[9.5px] shadow-xs flex items-center justify-center gap-1"
                        >
                          <ArrowDownToDotIcon className="size-3" /> {t("jrn_btn_accept")}
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          disabled={userRole !== "master" && userRole !== "admin"}
                          onClick={(e) => { 
                            e.stopPropagation(); 
                            setRejectPlanModal(p);
                            setRejectPlanReason(locale === "ru" ? "участок занят, перенести на след. смену" : "Uchastka band, keyingi smenaga qoldirilsin");
                          }}
                          className="h-6.5 text-rose-600 border-rose-200 dark:border-rose-800 hover:bg-rose-50 dark:hover:bg-rose-950 font-bold text-[9.5px] shadow-xs flex items-center justify-center gap-1"
                        >
                          <BanIcon className="size-3" /> {t("jrn_btn_reject")}
                        </Button>
                      </div>
                    ) : isCancelled ? (
                      <div className="text-[9.5px] bg-rose-50 dark:bg-rose-950/60 py-0.5 px-1.5 rounded text-rose-700 dark:text-rose-300 font-semibold border border-rose-200 dark:border-rose-800 flex items-center justify-between">
                        <span>{t("jrn_st_rejected")}</span>
                        <span className="font-bold">{t("jrn_st_in_line")}</span>
                      </div>
                    ) : isDone ? (
                      <div className="text-[9.5px] bg-slate-100 dark:bg-slate-800 py-0.5 px-1.5 rounded text-slate-600 dark:text-slate-300 font-semibold border border-slate-200 dark:border-slate-700 flex items-center justify-between">
                        <span>{t("jrn_st_released")}</span>
                        <span className="text-emerald-700 dark:text-emerald-400 font-bold">{t("jrn_st_in_line")}</span>
                      </div>
                    ) : (
                      <div className="text-[9.5px] bg-emerald-50 dark:bg-emerald-950/60 py-0.5 px-1.5 rounded text-emerald-700 dark:text-emerald-300 font-semibold border border-emerald-100 dark:border-emerald-800 flex items-center justify-between">
                        <span>{t("jrn_st_in_workshop")}</span>
                        <span className="text-blue-600 dark:text-blue-400 font-bold">{t("jrn_st_in_process")}</span>
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* O'NG PANEL: TOPSHIRIQLAR */}
        <div className="lg:col-span-9 xl:col-span-10 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 relative min-h-[420px] lg:min-h-0">
          {!selectedPlan ? (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-400">
              <TruckIcon className="size-12 mb-2 opacity-30" />
              <p className="text-xs">{t("jrn_select_left")}</p>
            </div>
          ) : (
            <>
              {/* TEXNIKA PASPORTI VA TOOLBAR */}
              <div className="px-4 py-2.5 border-b border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col sm:flex-row sm:items-center justify-between gap-2 shrink-0 m-0">
                <div className="flex items-center gap-2.5 min-w-0">
                  <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-1">
                    #{selectedPlan.garage_number}
                  </Badge>
                  <div className="min-w-0">
                    <h2 className="font-bold text-slate-900 dark:text-white text-xs sm:text-sm truncate">
                      {selectedPlan.machine_model} — <strong className="text-blue-700 dark:text-blue-400">{selectedPlan.txk_type}</strong> {t("jrn_tasks_suffix")}
                    </h2>
                    <p className="text-[10.5px] text-slate-500 dark:text-slate-400 font-mono">
                      {t("jrn_total_norm")}: <strong className="text-emerald-700 dark:text-emerald-400">{totalNormHoursForPlan.toFixed(1)} h</strong> · {selectedPlanOrders.length} {t("jrn_tasks_collected")}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2 flex-wrap">
                  {/* ⚡ AQLIY OLDINGI TAQSIMOTNI QO'LLASH TUGMASI */}
                  {(userRole === "master" || userRole === "admin") && selectedPlanOrders.length > 0 && selectedPlan.status !== "cancelled" && (
                    <Button
                      size="sm"
                      onClick={handleAutoAssignFromHistory}
                      disabled={autoAssigning}
                      className="h-8 bg-amber-500 hover:bg-amber-600 text-white text-[11px] font-bold px-2.5 shadow-sm flex items-center gap-1.5"
                    >
                      {autoAssigning ? <Loader2 className="size-3.5 animate-spin" /> : <ZapIcon className="size-3.5 fill-current" />}
                      <span>{tr("Oldingi taqsimotni qo'llash", "Применить пред. распределение")}</span>
                    </Button>
                  )}

                  {/* ☑️ ASOSIY GALICHKA: tasdiqlashga tayyor barcha ishlarni bittada tanlash */}
                  {canSelectRows && approvableIds.length > 0 && (
                    <label
                      className={cn(
                        "h-8 px-2.5 inline-flex items-center gap-2 rounded-md border text-[11px] font-bold cursor-pointer select-none transition-colors",
                        allApprovableSelected
                          ? "bg-blue-50 dark:bg-blue-950/40 border-blue-300 dark:border-blue-800 text-blue-800 dark:text-blue-300"
                          : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
                      )}
                      title={tr("Tasdiqlashni kutayotgan barcha ishlarni tanlash / bekor qilish", "Выбрать / снять все задания, ожидающие подтверждения")}
                    >
                      <input
                        type="checkbox"
                        checked={allApprovableSelected}
                        ref={(el) => { if (el) el.indeterminate = someApprovableSelected && !allApprovableSelected; }}
                        onChange={toggleSelectAllApprovable}
                        className="size-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                      />
                      <span>
                        {userRole === "inspector"
                          ? tr("TN tasdig'iga hammasi", "Все на утверждение ТН")
                          : userRole === "master"
                            ? tr("Usta qabuliga hammasi", "Все на приём мастером")
                            : tr("Tasdiqlashga hammasi", "Все на подтверждение")}
                        {" "}({approvableIds.length})
                      </span>
                    </label>
                  )}

                  <div className="relative w-full sm:w-48">
                    <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3 text-slate-400" />
                    <Input 
                      value={taskSearch} 
                      onChange={e => setTaskSearch(e.target.value)} 
                      placeholder={t("jrn_search_ph")} 
                      className="pl-7 h-8 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100" 
                    />
                  </div>

                  {selectedPlanOrders.length === 0 && selectedPlan.status !== "cancelled" && (
                    <Button
                      size="sm"
                      onClick={() => handleForceGenerateOrders(selectedPlan.id)}
                      disabled={generating}
                      className="h-8 bg-blue-600 hover:bg-blue-700 text-white text-[11px] font-bold px-3 shadow-sm flex items-center gap-1.5"
                    >
                      {generating ? <Loader2 className="size-3.5 animate-spin" /> : <SparklesIcon className="size-3.5" />}
                      {t("jrn_btn_load_reglament")}
                    </Button>
                  )}
                </div>
              </div>

              {/* BO'LIMLARGA AJRATILGAN JADVAL */}
              <div className="flex-1 overflow-y-auto p-3 space-y-3.5 pb-16">
                {selectedPlan.status === "cancelled" ? (
                  <div className="p-16 text-center space-y-2 bg-rose-50/40 dark:bg-rose-950/20 rounded-xl border border-dashed border-rose-200 dark:border-rose-800">
                    <BanIcon className="size-10 text-rose-400 mx-auto" />
                    <h4 className="font-bold text-rose-900 dark:text-rose-300 text-sm">{t("jrn_rejected_title")}</h4>
                    <p className="text-xs text-rose-700 dark:text-rose-400 max-w-md mx-auto">
                      {t("jrn_rejected_sub")}
                    </p>
                  </div>
                ) : selectedPlanOrders.length === 0 ? (
                  <div className="p-16 text-center space-y-3 bg-slate-50/50 dark:bg-slate-800/30 rounded-xl border border-dashed border-slate-200 dark:border-slate-700">
                    <LayersIcon className="size-10 text-slate-300 dark:text-slate-600 mx-auto" />
                    <div>
                      <h4 className="font-bold text-slate-800 dark:text-slate-200 text-sm">{t("jrn_not_generated_title")}</h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 max-w-sm mx-auto">
                        {t("jrn_not_generated_sub")}
                      </p>
                    </div>
                    <Button
                      onClick={() => handleForceGenerateOrders(selectedPlan.id)}
                      disabled={generating}
                      className="bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs h-9 px-4 shadow-sm"
                    >
                      {generating ? <Loader2 className="size-4 animate-spin mr-1.5" /> : <SparklesIcon className="size-4 mr-1.5" />}
                      {t("jrn_btn_load_reglament")}
                    </Button>
                  </div>
                ) : (
                  groupedOrders.map((group) => {
                    const groupHours = group.orders.reduce((sum, o) => sum + (o.norm_hours || 0), 0);
                    const selectableInGroup = group.orders.filter(isOrderSelectable);
                    const isAllGroupSelected = selectableInGroup.length > 0 && selectableInGroup.every(o => selectedOrderIds.includes(o.id));

                    return (
                      <div key={group.sectionKey} className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden bg-white dark:bg-slate-900 shadow-xs">
                        
                        {/* DAVRIYLIK SARLAVHASI */}
                        <div className="px-3.5 py-2 bg-slate-100/90 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            {canSelectRows && selectableInGroup.length > 0 && (
                              <button
                                type="button"
                                onClick={() => toggleSelectSection(group.orders)}
                                className="text-slate-500 hover:text-slate-900 dark:hover:text-white"
                                title={tr("Bo'limdagi barcha ishlarni tanlash", "Выбрать все работы секции")}
                              >
                                {isAllGroupSelected ? (
                                  <CheckSquareIcon className="size-4 text-blue-600" />
                                ) : (
                                  <SquareIcon className="size-4 text-slate-400" />
                                )}
                              </button>
                            )}
                            <Badge className="bg-slate-900 text-white font-mono font-bold text-xs px-2 py-0.5">
                              {group.sectionKey}
                            </Badge>
                            <span className="font-bold text-slate-900 dark:text-white text-xs">
                              {group.label}
                            </span>
                            <span className="text-slate-400 text-[11px] font-medium">
                              • {group.orders.length}
                            </span>
                          </div>

                          <span className="font-mono text-emerald-800 dark:text-emerald-300 font-bold bg-emerald-50 dark:bg-emerald-950/60 px-2.5 py-0.5 rounded border border-emerald-200 dark:border-emerald-800 text-[11px]">
                            {t("jrn_section_norm")}: {groupHours.toFixed(1)} h
                          </span>
                        </div>

                        {/* ISHLAR JADVALI */}
                        <div className="overflow-x-auto">
                          <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
                            <thead className="bg-slate-50/60 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                              <tr>
                                {canSelectRows && (
                                  <th className="py-2.5 px-2 w-8 text-center"></th>
                                )}
                                <th className="py-2.5 px-3 w-16 text-center">{t("col_num")}</th>
                                <th className="py-2.5 px-3 min-w-[200px]">{t("col_work")}</th>
                                <th className="py-2.5 px-2 w-28 text-center">{t("col_tb")}</th>
                                <th className="py-2.5 px-2.5 w-28 text-center">{t("jrn_col_norm_fact")}</th>
                                <th className="py-2.5 px-2.5 min-w-[120px]">{t("jrn_col_materials")}</th>
                                <th className="py-2.5 px-2.5 w-40">{t("col_worker")}</th>
                                <th className="py-2.5 px-2.5 w-28 text-center">{t("col_status")}</th>
                                <th className="py-2.5 px-3 w-44 text-right">{t("col_actions")}</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                              {group.orders.map((order) => {
                                const meta = ORDER_STATUS_META[order.status] || ORDER_STATUS_META.pending;
                                const isAccepted = order.status === "accepted";
                                const isCarryover = !!(order.carryover_id || order.is_carryover);
                                const isSelected = selectedOrderIds.includes(order.id);
                                const isWorkerDone = order.status === "done_by_worker";
                                const isMasterChecked = order.status === "checked_by_master";
                                const canMasterCheck = isWorkerDone && (userRole === "master" || userRole === "admin");
                                const canTnApprove = isMasterChecked && (userRole === "inspector" || userRole === "admin");
                                const canSelect = isOrderSelectable(order);
                                const canSkip = ["pending", "assigned", "in_progress"].includes(order.status) && (userRole === "master" || userRole === "admin");
                                const duration = calculateDuration(order.started_at, order.completed_at, t("st_not_started"));

                                // Xavf guruhi badge ma'lumotlari
                                const hGroup = order.safety_measure?.hazard_group || 2;
                                const hGroupConfig = {
                                  1: { label: "1-guruh", badge: "bg-emerald-50 text-emerald-700 border-emerald-300 dark:bg-emerald-950/70 dark:text-emerald-300 dark:border-emerald-800" },
                                  2: { label: "2-guruh", badge: "bg-amber-50 text-amber-700 border-amber-300 dark:bg-amber-950/70 dark:text-amber-300 dark:border-amber-800" },
                                  3: { label: "3-guruh", badge: "bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950/70 dark:text-rose-300 dark:border-rose-800" },
                                }[hGroup] || { label: "2-guruh", badge: "bg-amber-50 text-amber-700 border-amber-300" };

                                return (
                                  <tr key={order.id} className={cn("hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition-colors", isSelected && "bg-blue-50/40 dark:bg-blue-950/20", isMasterChecked && "bg-indigo-50/20 dark:bg-indigo-950/20")}>
                                    
                                    {/* CHECKBOX */}
                                    {canSelectRows && (
                                      <td className="py-2.5 px-2 text-center">
                                        {canSelect ? (
                                          <input
                                            type="checkbox"
                                            checked={isSelected}
                                            onChange={() => toggleSelectOrder(order.id)}
                                            className="size-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                                          />
                                        ) : (
                                          <span className="text-slate-300 dark:text-slate-700">—</span>
                                        )}
                                      </td>
                                    )}

                                    <td className="py-2.5 px-3 text-center">
                                      <Badge variant="outline" className="font-mono text-slate-900 dark:text-slate-100 bg-white dark:bg-slate-900 font-bold text-[11px] px-2 py-0.5 border-slate-300 dark:border-slate-700 shadow-xs">
                                        {order.item_number || "—"}
                                      </Badge>
                                    </td>

                                    <td className="py-2.5 px-3 whitespace-normal">
                                      <div className="font-bold text-slate-900 dark:text-slate-100 leading-snug">
                                        {order.work_name}
                                      </div>
                                      {isDeclinedByWorker(order) && (
                                        <div className="mt-1">
                                          <span className="inline-flex items-center gap-1 text-[10px] font-bold text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.5 rounded whitespace-normal">
                                            <UndoIcon className="size-3 shrink-0" />
                                            <span>{tr("Chilangar bajara olmadi", "Слесарь не смог выполнить")}: {order.reason_name}</span>
                                          </span>
                                          <span className="block text-[9.5px] text-slate-500 dark:text-slate-400 mt-0.5">
                                            {tr("Qayta biriktiring yoki “Bajarilmadi” qiling", "Переназначьте или отметьте «Не выполнено»")}
                                          </span>
                                        </div>
                                      )}
                                      {isCarryover && (
                                        <div className="mt-1">
                                          <span className="inline-flex items-center gap-1 text-[9.5px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 py-0.2 rounded">
                                            <HistoryIcon className="size-2.5" />
                                            <span>{tr("Oldingi TXK qarzi", "Долг с пред. ТО")} ({order.txk_type})</span>
                                          </span>
                                        </div>
                                      )}
                                    </td>

                                    {/* ✅ TB USTUNI: KOD + XAVF GURUHI BADGE */}
                                    <td className="py-2.5 px-2 text-center">
                                      {order.safety_measure ? (
                                        <div className="flex flex-col items-center gap-1">
                                          <button
                                            type="button"
                                            onClick={() => setViewSafetyOrder(order)}
                                            className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 hover:bg-rose-100 transition-all font-bold text-[9.5px]"
                                          >
                                            <ShieldAlertIcon className="size-3 text-rose-600 dark:text-rose-400 shrink-0" />
                                            <span>{order.safety_measure.code || "TB"}</span>
                                          </button>
                                          <span className={cn("text-[9px] font-bold px-1.5 py-0.2 rounded border font-mono", hGroupConfig.badge)}>
                                            {hGroupConfig.label}
                                          </span>
                                        </div>
                                      ) : (
                                        <span className="text-slate-300 dark:text-slate-700 font-mono">—</span>
                                      )}
                                    </td>

                                    <td className="py-2.5 px-2.5 text-center">
                                      <div className="flex flex-col items-center gap-0.5">
                                        <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400 text-xs">
                                          {order.norm_hours} {order.unit}
                                        </span>
                                        <span className={cn(
                                          "text-[9.5px] font-mono px-1 py-0.2 rounded border",
                                          duration.text === t("st_not_started")
                                            ? "bg-slate-100 dark:bg-slate-800 text-slate-500 border-slate-200 dark:border-slate-700"
                                            : "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-800 font-bold"
                                        )}>
                                          {duration.text}
                                        </span>
                                      </div>
                                    </td>

                                    <td className="py-2.5 px-2.5">
                                      {order.parts && order.parts.length > 0 ? (
                                        <div className="flex flex-wrap gap-1">
                                          {order.parts.slice(0, 2).map((p, idx) => (
                                            <span key={idx} className="bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700 px-1.5 py-0.5 rounded text-[10px] font-mono inline-flex items-center gap-1">
                                              <PackageIcon className="size-2.5 text-slate-400" />
                                              {p.quantity} {p.unit}
                                            </span>
                                          ))}
                                          {order.parts.length > 2 && (
                                            <span className="text-[10px] text-slate-500 font-bold">+{order.parts.length - 2}</span>
                                          )}
                                        </div>
                                      ) : (
                                        <span className="text-slate-300 dark:text-slate-700 italic text-[11px]">—</span>
                                      )}
                                    </td>

                                    <td className="py-2.5 px-2.5">
                                      {order.worker_name ? (
                                        <div className="flex items-center justify-between gap-1">
                                          <div className="flex items-center gap-1 font-bold text-slate-800 dark:text-slate-200 truncate">
                                            <UserCheckIcon className="size-3.5 text-blue-600 dark:text-blue-400 shrink-0" />
                                            <span className="truncate">{order.worker_name}</span>
                                          </div>
                                          {(userRole === "master" || userRole === "admin") && !isAccepted && (
                                            <button
                                              onClick={() => setAssignModal(order)}
                                              className="text-[9.5px] text-amber-600 dark:text-amber-400 hover:underline font-bold shrink-0 ml-1"
                                            >
                                              {t("jrn_btn_change")}
                                            </button>
                                          )}
                                        </div>
                                      ) : (
                                        (userRole === "master" || userRole === "admin") ? (
                                          <Button
                                            variant="outline"
                                            size="sm"
                                            onClick={() => setAssignModal(order)}
                                            className="h-6 px-2 text-[10px] text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-800 hover:bg-blue-50 dark:hover:bg-blue-950 font-bold rounded"
                                          >
                                            {t("jrn_btn_assign")}
                                          </Button>
                                        ) : (
                                          <span className="text-slate-400 italic text-[11px]">{t("not_assigned")}</span>
                                        )
                                      )}
                                    </td>

                                    <td className="py-2.5 px-2.5 text-center">
                                      <Badge variant="outline" className={cn("text-[9.5px] font-bold border px-1.5 py-0.5", meta.color)}>
                                        {meta.label}
                                      </Badge>
                                    </td>

                                    <td className="py-2.5 px-3 text-right">
                                      <div className="flex items-center justify-end gap-1.5">
                                        {canMasterCheck && (
                                          <Button
                                            size="sm"
                                            onClick={() => openConfirmModal(order, "master_accept")}
                                            className="h-6.5 px-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-[10.5px] shadow-sm flex items-center gap-1"
                                          >
                                            <CheckCircle2Icon className="size-3" />
                                            <span>{t("jrn_btn_master_check")}</span>
                                          </Button>
                                        )}

                                        {isWorkerDone && userRole === "inspector" && (
                                          <Badge variant="outline" className="text-[9.5px] bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 border-indigo-200">
                                            Usta tekshiruvi kutilmoqda
                                          </Badge>
                                        )}

                                        {canTnApprove && (
                                          <Button
                                            size="sm"
                                            onClick={() => openConfirmModal(order, "tn_accept")}
                                            className="h-6.5 px-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-[10.5px] rounded shadow-sm flex items-center gap-1"
                                          >
                                            <ShieldCheckIcon className="size-3" />
                                            <span>{t("jrn_btn_tn_approve")}</span>
                                          </Button>
                                        )}

                                        {isMasterChecked && userRole === "master" && (
                                          <Badge variant="outline" className="text-[9.5px] bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-400 border-amber-200">
                                            TN tasdig'i kutilmoqda
                                          </Badge>
                                        )}

                                        {isAccepted && (
                                          <span className="text-emerald-700 dark:text-emerald-400 font-bold text-[10.5px] inline-flex items-center gap-1">
                                            <CheckCheckIcon className="size-3" /> {t("jrn_accepted_lbl")}
                                          </span>
                                        )}

                                        {canSkip && (
                                          <Button
                                            size="sm"
                                            variant="outline"
                                            onClick={() => { setSkipTask(order); setSkipReasonId(null); setSkipComment(""); }}
                                            className="h-6.5 px-2 text-amber-700 border-amber-300 hover:bg-amber-50 font-bold text-[10px] flex items-center gap-1"
                                          >
                                            <AlertTriangleIcon className="size-3" />
                                            <span>{locale === "ru" ? "Пропустить" : "Bajarilmadi"}</span>
                                          </Button>
                                        )}
                                      </div>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>

              {/* ═══════════ 🎯 SUZIB CHIQUVCHI ACTION BAR ═══════════ */}
              {selectedOrderIds.length > 0 && (() => {
                const selectedObjs = workOrders.filter(w => selectedOrderIds.includes(w.id));
                const doneCount = selectedObjs.filter(w => w.status === "done_by_worker").length;
                const tnCount = selectedObjs.filter(w => w.status === "checked_by_master").length;
                const assignableCount = selectedObjs.filter(w => ["pending", "assigned", "in_progress"].includes(w.status)).length;

                return (
                  <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50 flex items-center gap-3 px-4 py-2.5 rounded-2xl bg-white/95 dark:bg-slate-900/95 backdrop-blur-md border border-slate-200 dark:border-slate-800 shadow-2xl shadow-slate-900/20 dark:shadow-black/70 animate-in fade-in slide-in-from-bottom-5 duration-200 max-w-[95vw]">
                    <div className="flex items-center gap-2 shrink-0">
                      <span className="flex items-center justify-center min-w-5 h-5 px-1.5 bg-blue-600 text-white text-[11px] font-mono font-bold rounded-full shadow-xs">
                        {selectedOrderIds.length}
                      </span>
                      <span className="text-xs font-bold text-slate-800 dark:text-slate-200">
                        {tr("ta ish tanlandi", "заданий выбрано")}
                      </span>
                    </div>

                    <div className="h-4 w-[1px] bg-slate-200 dark:bg-slate-800 shrink-0" />

                    <div className="flex items-center gap-1.5 shrink-0">
                      {/* 1. Usta qabuli tugmasi */}
                      {doneCount > 0 && (userRole === "master" || userRole === "admin") && (
                        <Button
                          size="sm"
                          onClick={handleBatchMasterAccept}
                          disabled={submitting}
                          className="h-8 px-3.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-sm flex items-center gap-1.5 transition-all"
                        >
                          <CheckCircle2Icon className="size-3.5" />
                          <span>{tr(`Usta qabuli (${doneCount})`, `Принять мастером (${doneCount})`)}</span>
                        </Button>
                      )}

                      {/* 2. ✅ Texnik nazorat (TN) tasdig'i tugmasi */}
                      {tnCount > 0 && (userRole === "inspector" || userRole === "admin") && (
                        <Button
                          size="sm"
                          onClick={handleBatchTnAccept}
                          disabled={submitting}
                          className="h-8 px-3.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl shadow-sm flex items-center gap-1.5 transition-all"
                        >
                          <ShieldCheckIcon className="size-3.5" />
                          <span>{tr(`TN tasdig'i (${tnCount})`, `Утвердить ТН (${tnCount})`)}</span>
                        </Button>
                      )}

                      {/* 3. Ishchiga biriktirish tugmasi */}
                      {assignableCount > 0 && (userRole === "master" || userRole === "admin") && (
                        <Button
                          size="sm"
                          onClick={() => setBatchAssignModalOpen(true)}
                          className="h-8 px-3.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow-sm flex items-center gap-1.5 transition-all"
                        >
                          <UserCheckIcon className="size-3.5" />
                          <span>{tr(`Ishchiga biriktirish (${assignableCount})`, `Назначить (${assignableCount})`)}</span>
                        </Button>
                      )}

                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => setSelectedOrderIds([])}
                        className="h-8 px-2.5 text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold rounded-xl"
                      >
                        {tr("Bekor qilish", "Отменить")}
                      </Button>
                    </div>
                  </div>
                );
              })()}
            </>
          )}
        </div>
      </div>

      {/* ═══════════ MODAL: GURUHLAB BIRIKTIRISH (BULK ASSIGN) ═══════════ */}
      {batchAssignModalOpen && (
        <Dialog open onOpenChange={(o) => !o && setBatchAssignModalOpen(false)}>
          <DialogContent className="max-w-md rounded-xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-2 text-blue-600">
                <UserCheckIcon className="size-4" /> 
                {tr(`${selectedOrderIds.length} ta topshiriqni ishchiga biriktirish`, `Назначить ${selectedOrderIds.length} заданий рабочему`)}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-500 pt-1">
                {tr("Tanlangan barcha topshiriqlar quyidagi ro'yxatdan tanlangan bitta xodimga biriktiriladi:", "Все выбранные задания будут назначены одному выбранному рабочему:")}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-1.5 max-h-60 overflow-y-auto py-2">
              <span className="text-[11px] font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                <UsersIcon className="size-3.5" />
                {t("jrn_shift_workers_lbl")}
                {shiftData?.brigade_name ? ` — ${shiftData.brigade_name}` : ""}
                {` (${assignableWorkers.length})`}
              </span>

              {assignableWorkers.length === 0 ? (
                <div className="p-4 text-center text-slate-500 bg-slate-50 dark:bg-slate-800/50 rounded-lg">
                  {tr("Smenada ishga chiqqan ishchi yo'q.", "В смене нет рабочих.")}
                </div>
              ) : (
                assignableWorkers.map(w => (
                  <button
                    key={w.id}
                    onClick={() => handleBatchAssign(w.id)}
                    disabled={submitting}
                    className="w-full flex items-center justify-between p-2 rounded-lg border border-slate-200 dark:border-slate-800 hover:border-blue-400 hover:bg-blue-50 dark:hover:bg-blue-950/40 text-left transition-all"
                  >
                    <div className="min-w-0">
                      <div className="font-bold text-slate-900 dark:text-white truncate">{w.full_name}</div>
                      <div className="text-[10.5px] text-slate-500 dark:text-slate-400">
                        {w.profession}{w.tabel_number ? ` (#${w.tabel_number})` : ""}
                      </div>
                      {w.replacementFor && (
                        <div className="text-[10px] text-blue-600 dark:text-blue-300 font-mono mt-0.5">
                          {tr("o'rniga", "вместо")}: {w.replacementFor}
                        </div>
                      )}
                    </div>
                    <ArrowRightIcon className="size-3.5 text-slate-400 shrink-0" />
                  </button>
                ))
              )}
            </div>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MODAL: YAKKA ISHGA BIRIKTIRISH ═══════════ */}
      {assignModal && (
        <Dialog open onOpenChange={(o) => !o && setAssignModal(null)}>
          <DialogContent className="max-w-md rounded-xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-2">
                <UserCheckIcon className="size-4 text-blue-600" /> 
                {assignModal.worker_name ? t("jrn_reassign_modal_title") : t("jrn_assign_modal_title")}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-xs text-slate-500 dark:text-slate-400 pt-1 space-y-1">
                  <div><strong className="text-slate-900 dark:text-white">#{assignModal.garage_number}</strong> · {assignModal.work_name}</div>
                  <div className="font-mono text-emerald-700 dark:text-emerald-400 font-bold">⏱ {assignModal.norm_hours} h</div>
                </div>
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-1.5 max-h-60 overflow-y-auto py-2">
              <span className="text-[11px] font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                <UsersIcon className="size-3.5" />
                {t("jrn_shift_workers_lbl")}
                {shiftData?.brigade_name ? ` — ${shiftData.brigade_name}` : ""}
                {` (${assignableWorkers.length})`}
              </span>

              {!shiftData ? (
                <div className="p-4 text-center text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 rounded-lg">
                  {tr(
                    "Bu sana va smena uchun smena ochilmagan. Avval \"Smena\" sahifasida smenani oching.",
                    "Для этой даты и смены смена не открыта. Сначала откройте смену на странице «Смена»."
                  )}
                </div>
              ) : assignableWorkers.length === 0 ? (
                <div className="p-4 text-center text-slate-500 dark:text-slate-400 bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-lg">
                  {tr("Smenada ishga chiqqan ishchi yo'q.", "В смене нет вышедших рабочих.")}
                </div>
              ) : (
                assignableWorkers.map(w => (
                  <button
                    key={w.id}
                    onClick={() => handleAssignWorker(w.id)}
                    disabled={submitting || assignModal.worker_id === w.id}
                    className={cn(
                      "w-full flex items-center justify-between p-2 rounded-lg border text-left transition-all",
                      assignModal.worker_id === w.id 
                        ? "bg-slate-100 dark:bg-slate-800 border-slate-300 dark:border-slate-700 opacity-60 cursor-not-allowed" 
                        : "border-slate-200 dark:border-slate-800 hover:border-blue-400 hover:bg-blue-50 dark:hover:bg-blue-950/40"
                    )}
                  >
                    <div className="min-w-0">
                      <div className="font-bold text-slate-900 dark:text-white truncate">{w.full_name}</div>
                      <div className="text-[10.5px] text-slate-500 dark:text-slate-400">
                        {w.profession}{w.tabel_number ? ` (#${w.tabel_number})` : ""}
                      </div>
                      {w.replacementFor && (
                        <div className="text-[10px] text-blue-600 dark:text-blue-300 font-mono mt-0.5">
                          {tr("o'rniga", "вместо")}: {w.replacementFor}
                        </div>
                      )}
                    </div>
                    <ArrowRightIcon className="size-3.5 text-slate-400 shrink-0" />
                  </button>
                ))
              )}
            </div>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MODAL: REJANI RAD ETISH ═══════════ */}
      {rejectPlanModal && (
        <Dialog open onOpenChange={() => setRejectPlanModal(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-2 text-rose-700 dark:text-rose-400">
                <BanIcon className="size-4.5" /> {t("jrn_reject_modal_title")}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-500 dark:text-slate-400 pt-1 leading-relaxed">
                {t("jrn_reject_modal_sub")}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3 py-3">
              <div className="p-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl space-y-1">
                <div>{t("tech_label")}: <strong className="font-mono">#{rejectPlanModal.garage_number}</strong> ({rejectPlanModal.machine_model})</div>
                <div>{t("col_txk_type")}: <strong className="text-blue-700 dark:text-blue-400">{rejectPlanModal.txk_type}</strong></div>
              </div>

              <div>
                <Label className="text-xs font-bold mb-1.5 block">
                  {t("jrn_reject_reason_lbl")}
                </Label>
                <Textarea
                  value={rejectPlanReason}
                  onChange={(e) => setRejectPlanReason(e.target.value)}
                  rows={3}
                  className="text-xs bg-white dark:bg-slate-800 border-rose-200 dark:border-rose-800"
                  autoFocus
                  required
                />
              </div>
            </div>

            <DialogFooter className="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setRejectPlanModal(null)}>
                {t("btn_cancel")}
              </Button>
              <Button
                size="sm"
                onClick={handleRejectPlanSubmit}
                disabled={rejectingPlan}
                className="bg-rose-600 hover:bg-rose-700 text-white font-bold min-w-[120px]"
              >
                {rejectingPlan ? <Loader2 className="size-3.5 animate-spin mr-1.5" /> : <BanIcon className="size-3.5 mr-1.5" />}
                {t("jrn_btn_reject")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MODAL: TXK DAN CHIQARISH ═══════════ */}
      {releaseModalOpen && (
        <Dialog open onOpenChange={setReleaseModalOpen}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader>
              <DialogTitle className="text-sm font-bold flex items-center gap-2 text-emerald-700 dark:text-emerald-400">
                <SendIcon className="size-4.5" /> {t("jrn_release_modal_title")}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-500 dark:text-slate-400 pt-1 leading-relaxed">
                {t("jrn_release_modal_sub")}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3.5 py-3">
              <div>
                <Label className="text-xs font-bold mb-1.5 block">
                  {t("jrn_release_select_lbl")}
                </Label>
                <Select
                  value={selectedReleasePlanId ? String(selectedReleasePlanId) : ""}
                  onValueChange={(v) => setSelectedReleasePlanId(Number(v))}
                >
                  <SelectTrigger className="h-9.5 text-xs font-bold bg-slate-50 dark:bg-slate-800 border-slate-300 dark:border-slate-700">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {inWorkshopPlans.map((p) => (
                      <SelectItem key={p.id} value={String(p.id)} className="font-semibold text-xs">
                        #{p.garage_number} — {p.machine_model} ({p.txk_type})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {releaseTargetPlan && (
                <div className="p-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl space-y-2">
                  <div className="flex justify-between">
                    <span className="text-slate-500 dark:text-slate-400">{t("tech_label")}:</span>
                    <strong className="font-mono">#{releaseTargetPlan.garage_number} ({releaseTargetPlan.machine_model})</strong>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500 dark:text-slate-400">{t("total_tasks")}:</span>
                    <strong>{releaseTargetOrders.length}</strong>
                  </div>
                  <div className="flex justify-between border-t border-slate-200 dark:border-slate-700 pt-1.5">
                    <span className="text-slate-500 dark:text-slate-400">{t("jrn_unfinished_works")}</span>
                    <strong className={cn(releaseUnfinishedCount > 0 ? "text-amber-600 dark:text-amber-400 font-bold" : "text-emerald-600 dark:text-emerald-400")}>
                      {releaseUnfinishedCount}
                    </strong>
                  </div>

                  {releaseCarryCandidates.length > 0 && (
                    <div className="p-2.5 bg-amber-50 dark:bg-amber-950/60 border border-amber-300 dark:border-amber-800 rounded-lg text-amber-900 dark:text-amber-200 text-[11px] leading-snug mt-2 space-y-2">
                      <div className="flex items-start gap-2">
                        <HistoryIcon className="size-4 shrink-0 text-amber-600 mt-0.5" />
                        <div>
                          <strong>{tr("Keyingi TXK ga qoldirish", "Перенос на следующее ТО")}: </strong>
                          {tr(
                            `${releaseCarryCount} / ${releaseCarryCandidates.length} ta bajarilmagan ish keyingi TXK ga qoldiriladi. Keragi yo'qlarining belgisini olib tashlang.`,
                            `${releaseCarryCount} / ${releaseCarryCandidates.length} невыполненных работ будут перенесены на следующее ТО. Снимите отметку с ненужных.`
                          )}
                        </div>
                      </div>
                      <div className="max-h-44 overflow-y-auto space-y-1 pr-1">
                        {releaseCarryCandidates.map((w) => (
                          <label
                            key={w.id}
                            className="flex items-start gap-2 p-1.5 rounded-md bg-white/70 dark:bg-slate-900/50 border border-amber-200 dark:border-amber-900 cursor-pointer"
                          >
                            <input
                              type="checkbox"
                              className="mt-0.5 size-3.5 accent-amber-600 shrink-0"
                              checked={!noCarryIds.has(w.id)}
                              onChange={() => toggleNoCarry(w.id)}
                            />
                            <span className="min-w-0">
                              <span className="font-mono font-bold">{w.item_number || "—"}</span>{" "}
                              <span className="break-words">{w.work_name}</span>
                              {w.status === "rejected" && (
                                <span className="ml-1 text-rose-600 dark:text-rose-400 font-bold">
                                  ({tr("qaytarilgan", "возврат")})
                                </span>
                              )}
                            </span>
                          </label>
                        ))}
                      </div>
                    </div>
                  )}

                  {releaseUnfinishedCount > 0 && (
                    <div className="p-2 bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-800 rounded-lg text-rose-900 dark:text-rose-200 text-[11px] leading-snug flex items-start gap-1.5 mt-2">
                      <AlertTriangleIcon className="size-3.5 shrink-0 text-rose-600 mt-0.5" />
                      <span>{t("jrn_unfinished_warn")}</span>
                    </div>
                  )}
                </div>
              )}

              <div>
                <Label className="text-xs font-bold mb-1 block">
                  {t("jrn_release_note_lbl")}
                </Label>
                <Textarea
                  value={releaseNote}
                  onChange={(e) => setReleaseNote(e.target.value)}
                  rows={2}
                  className="text-xs bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                  required
                />
              </div>
            </div>

            <DialogFooter className="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setReleaseModalOpen(false)}>
                {t("btn_cancel")}
              </Button>
              <Button
                size="sm"
                onClick={handleReleaseMachine}
                disabled={releasing || !selectedReleasePlanId}
                className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold min-w-[140px]"
              >
                {releasing ? <Loader2 className="size-3.5 animate-spin mr-1.5" /> : <SendIcon className="size-3.5 mr-1.5" />}
                {t("jrn_btn_release")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MODAL: TN VA USTA UCHUN TASDIQLASH ═══════════ */}
      {confirmTask && (
        <Dialog open onOpenChange={(o) => !o && setConfirmTask(null)}>
          <DialogContent className="max-w-md rounded-xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="space-y-1">
              <DialogTitle className="text-sm font-bold flex items-center gap-2">
                <ShieldCheckIcon className="size-4.5 text-emerald-600" />
                {actionMode === "tn_accept" ? "Texnik nazorat (TN) qabuli" : "Ustaning ishni qabul qilishi"}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-xs text-slate-500 dark:text-slate-400 pt-0.5">
                  <strong className="text-slate-800 dark:text-slate-200">#{confirmTask.garage_number}</strong> · {confirmTask.work_name} ({confirmTask.norm_hours} h)
                </div>
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-3.5 py-3">
              <div className="grid grid-cols-2 gap-1 bg-slate-100 dark:bg-slate-800 p-1 rounded-lg">
                <button
                  type="button"
                  onClick={() => setActionMode(confirmTask.status === "checked_by_master" ? "tn_accept" : "master_accept")}
                  className={cn(
                    "py-1.5 rounded-md font-bold text-xs flex items-center justify-center gap-1.5 transition-all",
                    actionMode !== "reject" ? "bg-white dark:bg-slate-900 text-emerald-700 dark:text-emerald-400 shadow-sm" : "text-slate-600 dark:text-slate-400"
                  )}
                >
                  <CheckCircle2Icon className="size-3.5 text-emerald-600" /> {t("jrn_btn_accept")}
                </button>

                <button
                  type="button"
                  onClick={() => setActionMode("reject")}
                  className={cn(
                    "py-1.5 rounded-md font-bold text-xs flex items-center justify-center gap-1.5 transition-all",
                    actionMode === "reject" ? "bg-white dark:bg-slate-900 text-rose-700 dark:text-rose-400 shadow-sm" : "text-slate-600 dark:text-slate-400"
                  )}
                >
                  <XCircleIcon className="size-3.5 text-rose-600" /> {t("jrn_has_defect")}
                </button>
              </div>

              {actionMode !== "reject" ? (
                actionMode === "tn_accept" ? (
                  <div className="space-y-1.5 bg-slate-50 dark:bg-slate-800 p-3 rounded-lg border border-slate-200 dark:border-slate-700">
                    <Label className="text-xs font-bold block">
                      {t("jrn_vehicle_conclusion_lbl")}
                    </Label>
                    <Input 
                      value={tnInspectionResult} 
                      onChange={e => setTnInspectionResult(e.target.value)} 
                      className="h-8.5 text-xs bg-white dark:bg-slate-900" 
                      autoFocus 
                    />
                  </div>
                ) : (
                  <div className="p-3 bg-indigo-50/50 dark:bg-indigo-950/30 rounded-lg border border-indigo-200 dark:border-indigo-800 text-indigo-900 dark:text-indigo-200 text-xs font-medium">
                    Ish usta tomonidan tekshirildi va qabul qilindi. Tasdiqlangandan so'ng topshiriq Texnik nazorat (TN) ko'rigiga o'tadi.
                  </div>
                )
              ) : (
                <div className="space-y-2 bg-rose-50/50 dark:bg-rose-950/30 p-3 rounded-lg border border-rose-200 dark:border-rose-800">
                  <Label className="text-xs font-bold text-rose-800 dark:text-rose-300 block">
                    {locale === "ru" ? "Причина возврата *" : "Qaytarish sababi *"}
                  </Label>
                  <ReasonSelect
                    category={activeReasonCategory}
                    kind="rejected"
                    value={actionReasonId}
                    onChange={setActionReasonId}
                    locale={locale}
                  />
                  <Textarea
                    value={actionReason}
                    onChange={e => setActionReason(e.target.value)}
                    rows={2}
                    placeholder={locale === "ru" ? "Комментарий (необязательно)" : "Izoh (ixtiyoriy)"}
                    className="text-xs bg-white dark:bg-slate-900 border-rose-200 dark:border-rose-800"
                  />
                </div>
              )}
            </div>

            <DialogFooter className="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setConfirmTask(null)}>
                {t("btn_cancel")}
              </Button>
              <Button 
                size="sm"
                onClick={handleSubmitAction} 
                disabled={submitting || (actionMode === "reject" && !actionReasonId)}
                className={cn(
                  "font-bold text-white min-w-[120px]",
                  actionMode === "reject" ? "bg-rose-600 hover:bg-rose-700" : "bg-emerald-600 hover:bg-emerald-700"
                )}
              >
                {submitting ? <Loader2 className="size-3.5 animate-spin mr-1" /> : null}
                {t("btn_confirm")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ MODAL: ISH BAJARILMADI ═══════════ */}
      {skipTask && (
        <Dialog open onOpenChange={(o) => !o && setSkipTask(null)}>
          <DialogContent className="max-w-md rounded-xl p-5 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="space-y-1">
              <DialogTitle className="text-sm font-bold flex items-center gap-2 text-amber-700 dark:text-amber-400">
                <AlertTriangleIcon className="size-4.5" />
                {locale === "ru" ? "Работа не выполнена" : "Ish bajarilmadi"}
              </DialogTitle>
              <DialogDescription asChild>
                <div className="text-xs text-slate-500 dark:text-slate-400">
                  <strong className="text-slate-800 dark:text-slate-200">#{skipTask.garage_number}</strong> · {skipTask.work_name}
                </div>
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-2 py-3">
              <Label className="text-xs font-bold block">
                {locale === "ru" ? "Причина *" : "Sabab *"}
              </Label>
              <ReasonSelect
                category="master"
                kind="not_done"
                value={skipReasonId}
                onChange={setSkipReasonId}
                locale={locale}
              />
              <Textarea
                value={skipComment}
                onChange={(e) => setSkipComment(e.target.value)}
                rows={2}
                placeholder={locale === "ru" ? "Комментарий (необязательно)" : "Izoh (ixtiyoriy)"}
                className="text-xs bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700"
              />
            </div>

            <DialogFooter className="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setSkipTask(null)}>
                {t("btn_cancel")}
              </Button>
              <Button
                size="sm"
                onClick={handleSkipSubmit}
                disabled={submitting || !skipReasonId}
                className="bg-amber-600 hover:bg-amber-700 text-white font-bold min-w-[120px]"
              >
                {submitting ? <Loader2 className="size-3.5 animate-spin mr-1" /> : null}
                {t("btn_confirm")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════ XAVFSIZLIK QOIDASINI KO'RISH MODALI ═══════════ */}
      {viewSafetyOrder && (
        <Dialog open onOpenChange={(o) => !o && setViewSafetyOrder(null)}>
          <DialogContent className="max-w-2xl rounded-2xl p-6 text-xs max-h-[85vh] overflow-y-auto bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-3 space-y-1.5">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-lg bg-rose-600 text-white flex items-center justify-center shadow-xs">
                  <ShieldAlertIcon className="size-4" />
                </div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-rose-700 dark:text-rose-400 bg-rose-50 dark:bg-rose-950/60 px-2 py-0.5 rounded border border-rose-200 dark:border-rose-800">
                  {t("safety_rule_title")}
                </span>
                {viewSafetyOrder.safety_measure?.hazard_group && (
                  <Badge variant="outline" className={cn("text-[10px] font-bold", {
                    1: "bg-emerald-50 text-emerald-700 border-emerald-300 dark:bg-emerald-950 dark:text-emerald-300",
                    2: "bg-amber-50 text-amber-700 border-amber-300 dark:bg-amber-950 dark:text-amber-300",
                    3: "bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950 dark:text-rose-300",
                  }[viewSafetyOrder.safety_measure.hazard_group])}>
                    {{ 1: "1-guruh (Oddiy)", 2: "2-guruh (O'rtacha)", 3: "3-guruh (Xavfli)" }[viewSafetyOrder.safety_measure.hazard_group]}
                  </Badge>
                )}
              </div>

              <DialogTitle className="text-base font-bold text-slate-900 dark:text-white leading-snug pt-1">
                {viewSafetyOrder.safety_measure?.title || t("safety_rule_title")}
              </DialogTitle>

              <div className="text-[11px] text-slate-500 dark:text-slate-400 font-medium pt-0.5">
                <strong className="text-slate-800 dark:text-slate-200">#{viewSafetyOrder.garage_number}</strong> — {viewSafetyOrder.work_name} ({viewSafetyOrder.norm_hours} h)
              </div>
            </DialogHeader>

            <div className="py-3.5 space-y-3">
              {viewSafetyOrder.safety_measure?.description && (
                <div className="p-3 bg-blue-50/70 dark:bg-blue-950/50 border border-blue-200 dark:border-blue-800 rounded-xl text-blue-900 dark:text-blue-200 text-xs font-medium">
                  {viewSafetyOrder.safety_measure.description}
                </div>
              )}

              <div className="p-4 bg-slate-50 dark:bg-slate-800/50 rounded-xl border border-slate-200 dark:border-slate-700 space-y-2.5">
                <div className="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-xs uppercase tracking-wide">
                  <AlertCircleIcon className="size-4 text-rose-600 dark:text-rose-400" /> {t("wc_mandatory_rules")}
                </div>

                {viewSafetyOrder.safety_measure?.content ? (
                  <div
                    className="text-xs text-slate-800 dark:text-slate-200 leading-relaxed font-medium space-y-2 [&>ol]:list-decimal [&>ol]:pl-5 [&>ul]:list-disc [&>ul]:pl-5"
                    dangerouslySetInnerHTML={{ __html: sanitizeHtml(viewSafetyOrder.safety_measure.content) }}
                  />
                ) : (
                  <div className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed space-y-1.5">
                    <p>1. Shaxsiy himoya vositalari (kaska, kombinezon, qo'lqop).</p>
                    <p>2. Dvigatel o'chirilgan va boshmaklar qo'yilgan bo'lishi shart.</p>
                  </div>
                )}
              </div>
            </div>

            <DialogFooter className="border-t border-slate-100 dark:border-slate-800 pt-3">
              <Button 
                onClick={() => setViewSafetyOrder(null)}
                className="bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white font-bold h-9 px-5 rounded-lg text-xs ml-auto"
              >
                {t("btn_close")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    {/* ═══════════ MARKAZIY XABARNOMA VA TASDIQLASH MODALI (ALERT/CONFIRM O'RNIGA) ═══════════ */}
    <Dialog open={modalDialog.open} onOpenChange={(o) => setModalDialog(prev => ({ ...prev, open: o }))}>
        <DialogContent className="max-w-sm rounded-2xl p-6 text-center bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
          <div className="flex flex-col items-center gap-3">
            <div
              className={cn(
                "size-12 rounded-2xl flex items-center justify-center shrink-0 shadow-xs",
                modalDialog.type === "success" && "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-800",
                modalDialog.type === "error" && "bg-rose-50 text-rose-600 dark:bg-rose-950/60 dark:text-rose-400 border border-rose-200 dark:border-rose-800",
                modalDialog.type === "warning" && "bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400 border border-amber-200 dark:border-amber-800",
                modalDialog.type === "confirm" && "bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400 border border-blue-200 dark:border-blue-800"
              )}
            >
              {modalDialog.type === "success" && <CheckCircle2Icon className="size-6" />}
              {modalDialog.type === "error" && <XCircleIcon className="size-6" />}
              {(modalDialog.type === "warning" || modalDialog.type === "confirm") && <AlertTriangleIcon className="size-6" />}
            </div>

            <div>
              <DialogTitle className="text-base font-bold text-slate-900 dark:text-white">
                {modalDialog.title}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-600 dark:text-slate-400 mt-1.5 leading-relaxed">
                {modalDialog.message}
              </DialogDescription>
            </div>

            {modalDialog.type === "confirm" ? (
              <div className="grid grid-cols-2 gap-2 w-full mt-3">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => setModalDialog(prev => ({ ...prev, open: false }))}
                  className="font-bold text-xs h-9 border-slate-200 dark:border-slate-700"
                >
                  {t("btn_cancel")}
                </Button>
                <Button
                  size="sm"
                  onClick={() => {
                    const action = modalDialog.onConfirm;
                    setModalDialog(prev => ({ ...prev, open: false }));
                    if (action) action();
                  }}
                  className="bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs h-9 shadow-sm"
                >
                  {t("btn_confirm")}
                </Button>
              </div>
            ) : (
              <Button
                size="sm"
                onClick={() => setModalDialog(prev => ({ ...prev, open: false }))}
                className={cn(
                  "w-full mt-3 font-bold text-xs h-9 text-white shadow-sm",
                  modalDialog.type === "success" && "bg-emerald-600 hover:bg-emerald-700",
                  modalDialog.type === "error" && "bg-rose-600 hover:bg-rose-700",
                  modalDialog.type === "warning" && "bg-amber-600 hover:bg-amber-700"
                )}
              >
                {t("btn_understand")}
              </Button>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}