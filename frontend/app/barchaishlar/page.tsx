"use client";

import { useEffect, useMemo, useRef, useState, useCallback } from "react";
import {
  WrenchIcon, ClockIcon, SearchIcon, PlayIcon, CheckCircle2Icon,
  Loader2, TruckIcon, RefreshCwIcon,
  ShieldAlertIcon, SunIcon, MoonIcon,
  LayersIcon, CheckCheckIcon, PanelLeftCloseIcon, PanelLeftOpenIcon, IdCardIcon,
  ShieldCheckIcon, TimerIcon, X,
  XCircleIcon, AlertTriangleIcon, CheckSquareIcon, SquareIcon, ArrowRightIcon, UndoIcon,
  WifiOffIcon
} from "lucide-react";
import { RfidScanDialog, SUCCESS_CLOSE_MS, ERROR_RESET_MS } from "@/components/rfid-scan-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { DatePicker } from "@/components/ui/date-picker";
import {
  Dialog, DialogContent, DialogDescription, DialogTitle, DialogHeader, DialogFooter
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { sanitizeHtml } from "@/lib/sanitize-html";
import { useI18nTheme } from "@/lib/i18n-theme";
import { useRFID } from "@/lib/use-rfid";
import { useRfidBridgeStatus, rfidBridgeWarning } from "@/lib/use-rfid-bridge-status";
import { ReasonSelect } from "@/components/reason-select";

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
  worker_rfid?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
  safety_measure?: SafetyMeasureInfo | null;
  carryover_id?: number | null;
  is_carryover?: boolean;
  reason_name?: string | null;
  reason_category?: "worker" | "master" | "tn" | null;
}

/** Chilangar "Bajara olmayman" deb ustaga qaytargan (usta hali qaror qilmagan) ish */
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
  status: string;
  brigade_name?: string | null;
}

interface ActiveShiftInfo {
  id: number;
  shift_date: string;
  shift_type: "day" | "night";
  status: "open" | "closed";
  brigade_name?: string | null;
}

interface BriefingItem {
  hazard_group: number;
  measure_id: number;
  measure_code?: string | null;
  measure_title: string;
  measure_description?: string | null;
  measure_content?: string | null;
  work_ids: number[];
  work_names: string[];
}

interface BriefingResolveResponse {
  items: BriefingItem[];
  already_briefed_count: number;
}

const STATUS_LABELS: Record<WorkStatus, { uz: string; ru: string }> = {
  pending: { uz: "Kutilmoqda", ru: "Ожидает" },
  assigned: { uz: "Tayinlangan", ru: "Назначено" },
  in_progress: { uz: "Jarayonda", ru: "В работе" },
  done_by_worker: { uz: "Bajarildi", ru: "Выполнено" },
  checked_by_master: { uz: "Usta tekshirdi", ru: "Проверено мастером" },
  accepted: { uz: "Qabul qilindi", ru: "Принято" },
  rejected: { uz: "Rad etildi", ru: "Отклонено" },
  skipped: { uz: "O'tkazib yuborildi", ru: "Пропущено" },
};

function statusLabel(status: string, locale: string): string {
  const item = STATUS_LABELS[status as WorkStatus];
  if (!item) return status;
  return locale === "ru" ? item.ru : item.uz;
}

/** Karta bo'yicha "faqat mening ishlarim" rejimi shuncha vaqt harakatsiz tursa, umumiy ro'yxatga qaytadi */
const CARD_VIEW_IDLE_MS = 90_000;
const LIST_HIDDEN_KEY = "barchaishlar.listHidden";

interface CardWorker {
  worker_id: number;
  full_name: string;
  tabel_number?: string | null;
}

const isStartable = (o: WorkOrder) => o.status === "assigned" || o.status === "rejected";
const isDone = (o: WorkOrder) => ["done_by_worker", "checked_by_master", "accepted"].includes(o.status);
/** Karta rejimida saralash: avval jarayondagi, keyin boshlanadigan, qolganlari oxirida */
const statusRank = (o: WorkOrder) => (o.status === "in_progress" ? 0 : isStartable(o) ? 1 : 2);
const shortDate = (iso: string) => iso.split("-").reverse().slice(0, 2).join(".");

/* ═══════════════ VAQT HISOBI ═══════════════ */
function safeParseDateToMs(dateStr: string | null | undefined): number | null {
  if (!dateStr) return null;
  try {
    let s = dateStr.trim();
    if (s.includes(" ") && !s.includes("T")) s = s.replace(" ", "T");
    const parsed = new Date(s).getTime();
    return isNaN(parsed) ? null : parsed;
  } catch {
    return null;
  }
}

function useServerClock() {
  const [now, setNow] = useState<number>(Date.now());
  useEffect(() => {
    const updateTime = () => setNow(Date.now());
    const interval = setInterval(updateTime, 10000);
    return () => clearInterval(interval);
  }, []);
  return now;
}

function LiveTimeBadge({ order, now, overdueText }: { order: WorkOrder; now: number; overdueText: string }) {
  const { locale } = useI18nTheme();

  if (order.status === "assigned" || order.status === "pending" || !order.started_at) {
    return <span className="text-slate-400 font-mono text-[11px]">—</span>;
  }

  const startMs = safeParseDateToMs(order.started_at);
  if (!startMs) return <span className="text-slate-400 font-mono text-[11px]">—</span>;

  const endMs = safeParseDateToMs(order.completed_at) || now;
  const diffMs = Math.max(0, endMs - startMs);

  const totalMinutes = Math.floor(diffMs / 60000);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;

  const normMinutes = Math.round((order.norm_hours || 0) * 60);
  const isOverdue = order.status === "in_progress" && normMinutes > 0 && totalMinutes > normMinutes;

  const hUnit = locale === "ru" ? "ч" : "soat";
  const mUnit = locale === "ru" ? "мин" : "daq";
  const timeText = hours > 0 ? `${hours} ${hUnit} ${minutes} ${mUnit}` : `${minutes} ${mUnit}`;

  return (
    <div className="flex flex-col items-center">
      <span
        className={cn(
          "font-mono font-bold text-[11px] px-2 py-0.5 rounded border inline-flex items-center gap-1 tabular-nums",
          order.status === "in_progress"
            ? isOverdue
              ? "bg-rose-100 text-rose-800 border-rose-300 dark:bg-rose-950 dark:text-rose-300 font-black animate-pulse"
              : "bg-amber-100 text-amber-900 border-amber-300 dark:bg-amber-950 dark:text-amber-300"
            : "bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300"
        )}
      >
        <ClockIcon className="size-3 opacity-70" />
        {timeText}
      </span>
      {isOverdue && (
        <span className="text-[9px] text-rose-600 dark:text-rose-400 font-bold mt-0.5">{overdueText}</span>
      )}
    </div>
  );
}

/* ═══════════════ ASOSIY SAHIFA ═══════════════ */
export default function ChilangarIshlarPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  const [selectedDate, setSelectedDate] = useState<Date | undefined>(new Date());
  const [selectedShift, setSelectedShift] = useState<"day" | "night">("day");
  const [activeShift, setActiveShift] = useState<ActiveShiftInfo | null>(null);

  const isInitialSyncDone = useRef(false);
  const activeParamsRef = useRef({ dateStr: "", shift: "day" });
  const currentNow = useServerClock();
  const scanBusyRef = useRef(false);

  const selectedDateStr = useMemo(() => {
    const d = selectedDate || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }, [selectedDate]);

  activeParamsRef.current = { dateStr: selectedDateStr, shift: selectedShift };

  const [plans, setPlans] = useState<MaintenancePlan[]>([]);
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([]);
  const [expandedPlanId, setExpandedPlanId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [taskSearch, setTaskSearch] = useState("");

  // ✅ BIR NECHTA ISHNI TANLASH (MULTI-SELECT)
  const [selectedOrderIds, setSelectedOrderIds] = useState<number[]>([]);

  /* ═══════════════ MEHNAT MUHOFAZASI: 1, 2, 3-GURUH NAVBATI VA TAYMER ═══════════════ */
  const [briefingQueue, setBriefingQueue] = useState<BriefingItem[]>([]);
  const [currentBriefingIndex, setCurrentBriefingIndex] = useState<number>(0);
  const [briefingTargetOrderIds, setBriefingTargetOrderIds] = useState<number[]>([]);
  const [safetyCountdown, setSafetyCountdown] = useState<number>(0);

  /* ═══════════════ RFID MODAL STATE (GURUHLI YOKI YAKKA) ═══════════════ */
  const [rfidModal, setRfidModal] = useState<{
    orderIds: number[];
    action: "start" | "finish" | "decline";
    sampleOrder: WorkOrder;
    reasonId?: number;
    comment?: string;
  } | null>(null);

  // "Bajara olmayman" — avval sabab tanlanadi, keyin karta bilan tasdiqlanadi
  const [declineOrderIds, setDeclineOrderIds] = useState<number[] | null>(null);
  const [declineReasonId, setDeclineReasonId] = useState<number | null>(null);
  const [declineComment, setDeclineComment] = useState("");
  const [declineInvalid, setDeclineInvalid] = useState(false);

  const [scanState, setScanState] = useState<"waiting" | "processing" | "success" | "error">("waiting");
  const [scannedCardInfo, setScannedCardInfo] = useState<{ name?: string; uid?: string } | null>(null);
  const [rfidErrorMsg, setRfidErrorMsg] = useState<string | null>(null);

  // ═══════════════ MARKAZIY XABARNOMA ═══════════════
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

  /* ═══════════════ KARTA BO'YICHA "FAQAT MENING ISHLARIM" ═══════════════ */
  const [cardWorker, setCardWorker] = useState<CardWorker | null>(null);
  const [cardSecondsLeft, setCardSecondsLeft] = useState(0);
  const lastActivityRef = useRef(Date.now());
  const identifyBusyRef = useRef(false);
  const activeShiftIdRef = useRef<number | null>(null);
  activeShiftIdRef.current = activeShift?.id ?? null;

  const touchActivity = useCallback(() => {
    lastActivityRef.current = Date.now();
  }, []);

  /* ═══════════════ CHAP PANELNI YASHIRISH (tanlov eslab qolinadi) ═══════════════ */
  const [listHidden, setListHidden] = useState(false);
  useEffect(() => {
    try { setListHidden(localStorage.getItem(LIST_HIDDEN_KEY) === "1"); } catch {}
  }, []);
  const toggleList = () => {
    const next = !listHidden;
    setListHidden(next);
    try { localStorage.setItem(LIST_HIDDEN_KEY, next ? "1" : "0"); } catch {}
  };

  /* ═══════════════ AKTIV SMENANI TEKSHIRISH ═══════════════ */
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
      console.warn("Aktiv smenani olishda xato:", err);
    }
    return null;
  }, []);

  /* ═══════════════ MA'LUMOTLARNI YUKLASH ═══════════════ */
  const loadData = useCallback(async (
    targetDate = activeParamsRef.current.dateStr, 
    targetShift = activeParamsRef.current.shift, 
    showLoader = false
  ) => {
    if (!targetDate) return;
    try {
      if (showLoader) setLoading(true);

      const [plansData, ordersData] = await Promise.all([
        // include_active: TXK dan chiqarilmagan texnika oldingi kun/smenadan qolgan bo'lsa ham ko'rinadi (jurnal bilan bir xil)
        api.get<MaintenancePlan[]>(`/api/maintenance-plans?plan_date=${targetDate}&shift_type=${targetShift}&include_active=true`),
        api.get<WorkOrder[]>(`/api/work-orders?work_date=${targetDate}&shift_type=${targetShift}&include_active=true`),
      ]);

      const pList = (plansData || []).filter((p) => p.status !== "cancelled");
      setPlans(pList);
      setWorkOrders(ordersData || []);

      setExpandedPlanId((prev) => {
        if (pList.length === 0) return null;
        if (prev && pList.some((p) => p.id === prev)) return prev;
        return pList[0].id;
      });
    } catch (e) {
      console.error("Yuklashda xato:", e);
    } finally {
      if (showLoader) setLoading(false);
    }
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

    const timer = setInterval(async () => {
      if (!isInitialSyncDone.current) return;
      // Kiosk kun bo'yi ochiq turadi: yangi smena ochilsa, o'zi shunga o'tadi.
      // Smena o'zgarmagan bo'lsa, qo'lda tanlangan sanaga tegilmaydi.
      try {
        const active = await api.get<ActiveShiftInfo | null>("/api/shifts/current/active");
        const openId = active && active.status === "open" ? active.id : null;
        if (openId !== activeShiftIdRef.current) await checkAndSyncActiveShift();
      } catch {}
      loadData(activeParamsRef.current.dateStr, activeParamsRef.current.shift, false);
    }, 25000);

    return () => {
      isCancelled = true;
      clearInterval(timer);
    };
  }, [checkAndSyncActiveShift, loadData]);

  useEffect(() => {
    if (!isInitialSyncDone.current) return;
    loadData(selectedDateStr, selectedShift, true);
  }, [selectedDateStr, selectedShift, loadData]);

  // Texnika yoki karta egasi o'zgarsa tanlovni tozalaymiz
  useEffect(() => {
    setSelectedOrderIds([]);
  }, [expandedPlanId, cardWorker?.worker_id]);

  /* ═══════════════ 10 SEKUNDLIK TAYMER MANTIQI ═══════════════ */
  useEffect(() => {
    if (briefingQueue.length === 0) {
      setSafetyCountdown(0);
      return;
    }

    setSafetyCountdown(10);
    const interval = setInterval(() => {
      setSafetyCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(interval);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [briefingQueue, currentBriefingIndex]);

  /* ═══════════════ RFID SCAN BO'LGANDA ISHLAYDIGAN MANTIQ ═══════════════ */
  const handleAutoCardScan = useCallback(async (uid: string) => {
    touchActivity();

    // Tasdiqlash oynasi yopiq: karta — "faqat mening ishlarim" filtri
    if (!rfidModal) {
      // Yo'riqnoma yoki sabab oynasi ochiq paytda ro'yxatni almashtirmaymiz
      if (briefingQueue.length > 0 || declineOrderIds || identifyBusyRef.current) return;
      identifyBusyRef.current = true;
      try {
        const who = await api.post<CardWorker>("/api/work-orders/identify-card", { rfid_card: uid });
        setCardWorker(who);
        setTaskSearch("");
        setNotice((prev) => ({ ...prev, open: false }));
        touchActivity();
      } catch (err: any) {
        showNotice(
          "error",
          locale === "ru" ? "Карта не принята" : "Karta qabul qilinmadi",
          err?.response?.data?.detail || err?.message || ""
        );
      } finally {
        identifyBusyRef.current = false;
      }
      return;
    }

    if (scanBusyRef.current) return;

    scanBusyRef.current = true;
    setScanState("processing");
    setRfidErrorMsg(null);
    setScannedCardInfo({ uid });

    try {
      // ✅ YANGI GURUHLI AMAL (BATCH ACTION) ENDPOINTI
      const res = await api.post<WorkOrder[]>("/api/work-orders/batch-action", {
        order_ids: rfidModal.orderIds,
        action: rfidModal.action,
        rfid_card: uid,
        ...(rfidModal.action === "decline"
          ? { reason_id: rfidModal.reasonId, comment: rfidModal.comment || undefined }
          : {}),
      });

      const sample = res[0] || rfidModal.sampleOrder;
      setScanState("success");
      setScannedCardInfo({
        name: sample?.worker_name || "",
        uid,
      });

      setTimeout(async () => {
        setRfidModal(null);
        setSelectedOrderIds([]);
        scanBusyRef.current = false;
        await loadData();
      }, SUCCESS_CLOSE_MS);
    } catch (err: any) {
      setScanState("error");
      setRfidErrorMsg(
        err?.response?.data?.detail || err?.message ||
          (locale === "ru" ? "Ошибка сканирования карты!" : "Karta xato yoki ushbu ishchiga tegishli emas!")
      );

      setTimeout(() => {
        setScanState("waiting");
        scanBusyRef.current = false;
      }, ERROR_RESET_MS);
    }
  }, [rfidModal, briefingQueue, declineOrderIds, touchActivity, loadData, locale]);

  // Karta C3-400 ko'prigidan klaviatura orqali keladi (backend/tools/c3_rfid_bridge.py)
  useRFID({
    onScan: handleAutoCardScan,
    captureInInputs: true,
  });
  const rfidWarning = rfidBridgeWarning(useRfidBridgeStatus(), locale);

  // Harakatsiz qolsa umumiy ro'yxatga qaytish (oyna ochiq paytda sanoq to'xtaydi)
  const dialogOpen = !!rfidModal || !!declineOrderIds || briefingQueue.length > 0;
  useEffect(() => {
    if (!cardWorker) return;
    const events = ["pointerdown", "keydown", "wheel", "touchmove"];
    events.forEach((e) => window.addEventListener(e, touchActivity, { passive: true }));
    const tick = () => {
      if (dialogOpen) touchActivity();
      const left = Math.ceil((CARD_VIEW_IDLE_MS - (Date.now() - lastActivityRef.current)) / 1000);
      if (left <= 0) setCardWorker(null);
      else setCardSecondsLeft(left);
    };
    tick();
    const interval = setInterval(tick, 1000);
    return () => {
      clearInterval(interval);
      events.forEach((e) => window.removeEventListener(e, touchActivity));
    };
  }, [cardWorker, dialogOpen, touchActivity]);

  /* ═══════════════ BOSHLASH MANTIQI (1, 2, 3-GURUH HISOBI BILAN) ═══════════════ */
  const initiateStartOrders = async (orderIds: number[]) => {
    if (orderIds.length === 0) return;

    const ordersToStart = workOrders.filter(w => orderIds.includes(w.id));
    const sample = ordersToStart[0];

    // Bir nechta odamning ishlari aralashib ketmaganini tekshirish
    const workerIds = new Set(ordersToStart.map(w => w.worker_id));
    if (workerIds.size > 1) {
      return showNotice(
        "warning",
        tr("Turli xodimlar ishlari", "Работы разных исполнителей"),
        tr("Siz bir vaqtda faqat bitta xodimga biriktirilgan ishlarni boshlashingiz mumkin!", "Вы можете запустить работы только одного исполнителя одновременно!")
      );
    }

    if (new Set(ordersToStart.map(w => w.machine_id)).size > 1) {
      return showNotice(
        "warning",
        tr("Turli texnikalar", "Разная техника"),
        tr("Bir vaqtda faqat bitta texnikadagi ishlarni boshlash mumkin!", "Одновременно можно начать работы только на одной технике!")
      );
    }

    if (!sample.worker_id) {
      return showNotice(
        "warning",
        tr("Topshiriq biriktirilmagan", "Задание не назначено"),
        tr("Ushbu ish hali chilangarga biriktirilmagan.", "Это задание еще не назначено.")
      );
    }

    scanBusyRef.current = false;

    // Backenddan 1, 2, 3-guruh yo'riqnomalarini so'raymiz
    try {
      const res = await api.post<BriefingResolveResponse>("/api/work-orders/resolve-briefing", {
        order_ids: orderIds,
      });

      // Agar ko'rsatilishi kerak bo'lgan yo'riqnomalar bo'lsa (3-guruh yoki yangi 2/1-guruh)
      if (res.items && res.items.length > 0) {
        setBriefingQueue(res.items);
        setCurrentBriefingIndex(0);
        setBriefingTargetOrderIds(orderIds);
      } else {
        // Yo'riqnomalar bu smenada ko'rilgan bo'lsa — to'g'ridan-to'g'ri RFID ga! (0 soniya kutish)
        setBriefingQueue([]);
        setRfidModal({
          orderIds,
          action: "start",
          sampleOrder: sample,
        });
        setScanState("waiting");
        setRfidErrorMsg(null);
        setScannedCardInfo(null);
      }
    } catch {
      // Xatolik bo'lsa to'g'ridan-to'g'ri RFID ga
      setRfidModal({
        orderIds,
        action: "start",
        sampleOrder: sample,
      });
      setScanState("waiting");
    }
  };

  /* ═══════════════ TUGATISH MANTIQI ═══════════════ */
  const initiateFinishOrders = (orderIds: number[]) => {
    if (orderIds.length === 0) return;

    const ordersToFinish = workOrders.filter(w => orderIds.includes(w.id));
    const sample = ordersToFinish[0];

    const workerIds = new Set(ordersToFinish.map(w => w.worker_id));
    if (workerIds.size > 1) {
      return showNotice(
        "warning",
        tr("Turli xodimlar ishlari", "Работы разных исполнителей"),
        tr("Bir vaqtda faqat bitta xodimning ishlarini yakunlashingiz mumkin!", "Можно завершить работы только одного исполнителя одновременно!")
      );
    }

    scanBusyRef.current = false;
    setBriefingQueue([]);

    setRfidModal({
      orderIds,
      action: "finish",
      sampleOrder: sample,
    });
    setScanState("waiting");
    setRfidErrorMsg(null);
    setScannedCardInfo(null);
  };

  /* ═══════════════ BAJARA OLMAYMAN — USTAGA QAYTARISH ═══════════════ */
  const initiateDeclineOrders = (orderIds: number[]) => {
    if (orderIds.length === 0) return;
    const list = workOrders.filter(w => orderIds.includes(w.id));
    if (new Set(list.map(w => w.worker_id)).size > 1) {
      return showNotice(
        "warning",
        tr("Turli xodimlar ishlari", "Работы разных исполнителей"),
        tr("Bir vaqtda faqat bitta xodimning ishlarini qaytarish mumkin!", "Можно вернуть работы только одного исполнителя одновременно!")
      );
    }
    setDeclineOrderIds(orderIds);
    setDeclineReasonId(null);
    setDeclineComment("");
    setDeclineInvalid(false);
  };

  const confirmDeclineReason = () => {
    if (!declineOrderIds) return;
    if (!declineReasonId) {
      setDeclineInvalid(true);
      return;
    }
    const sample = workOrders.find(w => declineOrderIds.includes(w.id));
    if (!sample) return;
    scanBusyRef.current = false;
    setBriefingQueue([]);
    setRfidModal({
      orderIds: declineOrderIds,
      action: "decline",
      sampleOrder: sample,
      reasonId: declineReasonId,
      comment: declineComment.trim(),
    });
    setDeclineOrderIds(null);
    setScanState("waiting");
    setRfidErrorMsg(null);
    setScannedCardInfo(null);
  };

  /* ═══════════════ YO'RIQNOMALAR KETMA-KETLIGIDAN O'TISH ═══════════════ */
  const handleNextBriefingOrScan = () => {
    if (safetyCountdown > 0) return;

    if (currentBriefingIndex < briefingQueue.length - 1) {
      setCurrentBriefingIndex(prev => prev + 1);
    } else {
      // Hamma yo'riqnomalar o'qib bo'lindi -> RFID ga o'tamiz
      const sample = workOrders.find(w => briefingTargetOrderIds.includes(w.id)) || workOrders[0];
      const targetIds = [...briefingTargetOrderIds];
      setBriefingQueue([]);
      setBriefingTargetOrderIds([]);

      setRfidModal({
        orderIds: targetIds,
        action: "start",
        sampleOrder: sample,
      });
      setScanState("waiting");
      setRfidErrorMsg(null);
      setScannedCardInfo(null);
    }
  };

  const selectedPlan = useMemo(() => {
    return plans.find(p => p.id === expandedPlanId) || null;
  }, [plans, expandedPlanId]);

  const selectedPlanOrders = useMemo(() => {
    if (!selectedPlan) return [];
    return workOrders.filter(w => w.plan_id === selectedPlan.id);
  }, [workOrders, selectedPlan]);

  // Karta rejimida — shu ishchining barcha texnikalardagi ishlari, aks holda tanlangan texnika ishlari
  const shownOrders = useMemo(
    () => (cardWorker ? workOrders.filter(w => w.worker_id === cardWorker.worker_id) : selectedPlanOrders),
    [cardWorker, workOrders, selectedPlanOrders]
  );

  const filteredOrders = useMemo(() => {
    if (!taskSearch.trim()) return shownOrders;
    const q = taskSearch.toLowerCase();
    return shownOrders.filter(o =>
      o.work_name.toLowerCase().includes(q) ||
      (o.item_number && o.item_number.toLowerCase().includes(q)) ||
      (o.worker_name && o.worker_name.toLowerCase().includes(q))
    );
  }, [shownOrders, taskSearch]);

  const groupedOrders = useMemo(() => {
    const map = new Map<string, WorkOrder[]>();
    filteredOrders.forEach(o => {
      const section = o.txk_type || selectedPlan?.txk_type || "TXK-Asosiy";
      const key = cardWorker ? `${o.machine_id}|${section}` : section;
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(o);
    });

    const groups = Array.from(map, ([key, list]) => {
      list.sort((a, b) =>
        (cardWorker ? statusRank(a) - statusRank(b) : 0) ||
        (a.item_number || "").localeCompare(b.item_number || "", undefined, { numeric: true })
      );
      const sectionKey = cardWorker ? key.slice(key.indexOf("|") + 1) : key;
      const match = sectionKey.match(/\d+/);
      const hour = match ? parseInt(match[0], 10) : 0;
      return {
        key,
        sectionKey,
        garage: cardWorker ? list[0].garage_number : null,
        hour,
        label: hour > 0 ? (locale === "ru" ? `Работы ТО ${hour} часов` : `${hour} soatlik davriylik ishlari`) : sectionKey,
        orders: list,
      };
    });

    return groups.sort((a, b) =>
      (cardWorker ? statusRank(a.orders[0]) - statusRank(b.orders[0]) : 0) || a.hour - b.hour
    );
  }, [filteredOrders, selectedPlan, cardWorker, locale]);

  // TXK dan chiqarilgan texnika ishlarida amal tugmalari ko'rsatilmaydi
  const closedPlanIds = useMemo(
    () => new Set(plans.filter(p => p.status === "completed").map(p => p.id)),
    [plans]
  );
  const canAct = (o: WorkOrder) =>
    !!o.worker_id && !closedPlanIds.has(o.plan_id) && (isStartable(o) || o.status === "in_progress");

  // ✅ CHECKBOX TANLASH MANTIQI
  const toggleSelectOrder = (id: number) => {
    setSelectedOrderIds(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
    );
  };

  const toggleSelectSection = (orders: WorkOrder[]) => {
    const actionable = orders.filter(canAct).map(o => o.id);

    const allSelected = actionable.length > 0 && actionable.every(id => selectedOrderIds.includes(id));
    if (allSelected) {
      setSelectedOrderIds(prev => prev.filter(id => !actionable.includes(id)));
    } else {
      setSelectedOrderIds(prev => Array.from(new Set([...prev, ...actionable])));
    }
  };

  // Tanlangan topshiriqlar holatini tahlil qilamiz
  const selectedOrdersData = useMemo(() => {
    const selected = workOrders.filter(w => selectedOrderIds.includes(w.id));
    const allAssigned = selected.length > 0 && selected.every(w => w.status === "assigned" || w.status === "rejected");
    const allInProgress = selected.length > 0 && selected.every(w => w.status === "in_progress");
    const isSingleWorker = new Set(selected.map(w => w.worker_id)).size <= 1;

    return {
      selected,
      allAssigned,
      allInProgress,
      isSingleWorker,
      isSingleMachine: new Set(selected.map(w => w.machine_id)).size <= 1,
    };
  }, [selectedOrderIds, workOrders]);

  const currentBriefing = briefingQueue[currentBriefingIndex];

  // Ekranga to'liq moslashadi (barcha o'lchamlarda): sahifaning o'zi aylanmaydi, faqat ro'yxat ichi.
  // Layout chekinishi 8px gacha qisqartiriladi: 100dvh - header(68) - footer(40) - chekinish(16)
  return (
    <div className="-m-2 sm:-m-4 xl:-m-6 h-[calc(100dvh-124px)] min-h-[320px] flex flex-col text-xs gap-2 overflow-hidden">

      {/* 1. YUQORI HEADER */}
      <div className="bg-white dark:bg-slate-900 px-2.5 py-1.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between gap-2 flex-wrap shrink-0">
        <div className="flex items-center gap-2 min-w-0">
          <div className="size-8 rounded-lg bg-blue-600 dark:bg-blue-700 flex items-center justify-center text-white shrink-0 shadow-md">
            <WrenchIcon className="size-4" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="hidden md:block text-sm font-extrabold text-slate-900 dark:text-white leading-tight">
                {t("kiosk_title")}
              </h1>

              {activeShift ? (
                <Badge className="bg-emerald-600 dark:bg-emerald-700 text-white font-mono text-[10px] flex items-center gap-1">
                  {t("active_shift_badge")} ({activeShift.shift_type === "day" ? t("day_shift") : t("night_shift")})
                </Badge>
              ) : (
                <Badge variant="outline" className="bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-400 border-amber-200 dark:border-amber-800 text-[10px]">
                  {t("no_active_shift")}
                </Badge>
              )}
            </div>
            {activeShift && activeShift.brigade_name && (
              <p className="hidden sm:block text-[11px] text-slate-500 dark:text-slate-400 font-medium">
                {t("current_brigade")}: <strong className="text-blue-700 dark:text-blue-400">{activeShift.brigade_name}</strong>
              </p>
            )}
          </div>
        </div>

        {/* Filtrlar va Yangilash */}
        <div className="flex items-center gap-1.5 flex-wrap">
          <div className="w-32">
            <DatePicker date={selectedDate} setDate={setSelectedDate} className="h-9 text-xs font-bold" />
          </div>

          <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-800 p-1 rounded-lg border border-slate-200 dark:border-slate-700">
            <button
              onClick={() => setSelectedShift("day")}
              className={cn(
                "px-2.5 py-1 rounded-md text-[11px] font-bold flex items-center gap-1.5 transition-all",
                selectedShift === "day" ? "bg-amber-500 text-white shadow-sm" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <SunIcon className="size-3.5" /> {t("day_shift")}
            </button>
            <button
              onClick={() => setSelectedShift("night")}
              className={cn(
                "px-2.5 py-1 rounded-md text-[11px] font-bold flex items-center gap-1.5 transition-all",
                selectedShift === "night" ? "bg-indigo-600 text-white shadow-sm" : "text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
              )}
            >
              <MoonIcon className="size-3.5" /> {t("night_shift")}
            </button>
          </div>

          <Button
            variant="outline"
            size="sm"
            onClick={async () => {
              await checkAndSyncActiveShift();
              await loadData();
            }}
            title={t("refresh")}
            aria-label={t("refresh")}
            className="h-9 px-2.5 text-xs font-bold bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200"
          >
            <RefreshCwIcon className="size-3.5 xl:mr-1.5 text-slate-600 dark:text-slate-400" />
            <span className="hidden xl:inline">{t("refresh")}</span>
          </Button>
        </div>
      </div>

      {/* KARTA EGASI YOKI KARTA TEKKIZISH TAKLIFI */}
      {cardWorker ? (
        <div className="flex items-center gap-2 flex-wrap rounded-xl bg-blue-600 text-white px-3 py-1.5 shrink-0 shadow-sm">
          <IdCardIcon className="size-5 shrink-0" />
          <div className="min-w-0 flex-1">
            <p className="font-extrabold text-sm leading-tight break-words">{cardWorker.full_name}</p>
            <p className="text-[11px] text-blue-100">
              {tr("Faqat sizning ishlaringiz", "Только ваши задания")}: <strong>{shownOrders.length}</strong>
              {" • "}{tr("bajarilgan", "выполнено")}: <strong>{shownOrders.filter(isDone).length}</strong>
            </p>
          </div>
          <Button
            size="sm"
            onClick={() => setCardWorker(null)}
            className="h-9 px-3 bg-white text-blue-700 hover:bg-blue-50 font-bold text-xs flex items-center gap-1.5"
          >
            <X className="size-4" /> {tr("Umumiy ro'yxat", "Общий список")}
            <span className="font-mono tabular-nums text-blue-400">{cardSecondsLeft}s</span>
          </Button>
        </div>
      ) : (
        <div className="flex items-center justify-center gap-2 rounded-lg border border-dashed border-blue-300 dark:border-blue-800 bg-blue-50/60 dark:bg-blue-950/30 text-blue-800 dark:text-blue-300 px-3 py-1 shrink-0 text-center">
          <IdCardIcon className="size-4 shrink-0" />
          <span className="font-bold text-[11px]">
            {tr("Faqat o'z ishlaringizni ko'rish uchun kartangizni tekkizing", "Приложите карту, чтобы видеть только свои задания")}
          </span>
        </div>
      )}

      {/* RFID QURILMA ULANMAGAN — ishchi kartani behuda qayta-qayta urmasin */}
      {rfidWarning && (
        <div
          role="alert"
          className="flex items-center gap-2 rounded-lg border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/60 text-amber-900 dark:text-amber-300 px-3 py-1.5 shrink-0"
        >
          <WifiOffIcon className="size-4 shrink-0 text-amber-600 dark:text-amber-400" />
          <span className="text-[11px] leading-snug">
            <strong className="font-black">{rfidWarning.title}.</strong> {rfidWarning.text}
          </span>
        </div>
      )}

      {/* KICHIK EKRAN YOKI YASHIRILGAN PANEL: texnikalar bir qatorda */}
      {!cardWorker && plans.length > 0 && (
        <div className={cn("flex items-center gap-1.5 overflow-x-auto shrink-0 pb-0.5", !listHidden && "lg:hidden")}>
          {listHidden && (
            <Button
              size="sm"
              variant="outline"
              onClick={toggleList}
              title={tr("Texnikalar panelini ochish", "Показать панель техники")}
              aria-label={tr("Texnikalar panelini ochish", "Показать панель техники")}
              className="hidden lg:flex h-9 px-2.5 shrink-0"
            >
              <PanelLeftOpenIcon className="size-4" />
            </Button>
          )}
          {plans.map((p) => {
            const pOrders = workOrders.filter(w => w.plan_id === p.id);
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => setExpandedPlanId(p.id)}
                className={cn(
                  "h-9 px-3 rounded-lg border-2 shrink-0 flex items-center gap-1.5 text-[11px] font-bold",
                  expandedPlanId === p.id
                    ? "bg-blue-600 border-blue-600 text-white"
                    : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200"
                )}
              >
                <span className="font-mono text-xs">#{p.garage_number}</span>
                <span className="opacity-70">{p.txk_type}</span>
                <span className="font-mono opacity-70">{pOrders.filter(isDone).length}/{pOrders.length}</span>
                {pOrders.some(w => w.status === "in_progress") && <span className="size-2 rounded-full bg-amber-400" />}
              </button>
            );
          })}
        </div>
      )}

      {/* 2. ASOSIY MAYDON */}
      <div className="flex-1 flex gap-2 min-h-0">

        {/* CHAP: TEXNIKALAR RO'YXATI (faqat katta ekranda; yashirsa bo'ladi) */}
        {!cardWorker && !listHidden && (
          <div className="hidden lg:flex w-60 xl:w-72 shrink-0 border border-slate-200 dark:border-slate-800 flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 min-h-0">
            <div className="px-3 py-2 border-b border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/50 flex items-center justify-between gap-2 shrink-0">
              <span className="font-bold text-slate-900 dark:text-white text-xs flex items-center gap-1.5 min-w-0">
                <TruckIcon className="size-4 text-blue-600 dark:text-blue-400 shrink-0" />
                <span className="truncate">{t("workshop_techs")} ({plans.length})</span>
              </span>
              <button
                type="button"
                onClick={toggleList}
                title={tr("Panelni yashirish", "Скрыть панель")}
                aria-label={tr("Panelni yashirish", "Скрыть панель")}
                className="size-7 rounded-md flex items-center justify-center text-slate-500 hover:bg-slate-200 dark:hover:bg-slate-700 shrink-0"
              >
                <PanelLeftCloseIcon className="size-4" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-2 space-y-1.5">
              {loading && plans.length === 0 ? (
                <div className="text-center py-10 text-slate-400">
                  <Loader2 className="size-6 animate-spin mx-auto mb-2 text-blue-600" />
                  {tr("Yuklanmoqda...", "Загрузка...")}
                </div>
              ) : plans.length === 0 ? (
                <div className="text-center py-10 text-slate-400 text-xs">
                  <p>{tr("Ushbu smenada texnikalar mavjud emas.", "В эту смену техники нет.")}</p>
                </div>
              ) : (
                plans.map((p) => {
                  const isSelected = expandedPlanId === p.id;
                  const pOrders = workOrders.filter(w => w.plan_id === p.id);
                  const inProgressCount = pOrders.filter(w => w.status === "in_progress").length;
                  const doneCount = pOrders.filter(isDone).length;
                  const isEarlier = p.plan_date !== selectedDateStr || p.shift_type !== selectedShift;

                  return (
                    <div
                      key={p.id}
                      onClick={() => setExpandedPlanId(p.id)}
                      className={cn(
                        "p-2.5 rounded-xl border-2 transition-all cursor-pointer flex flex-col gap-1",
                        isSelected
                          ? "bg-blue-50/70 dark:bg-blue-950/40 border-blue-600 dark:border-blue-500 shadow-sm"
                          : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700"
                      )}
                    >
                      <div className="flex items-center justify-between gap-1">
                        <Badge className="font-mono bg-slate-900 text-white text-xs px-2 py-0.5">
                          #{p.garage_number}
                        </Badge>
                        <Badge variant="outline" className="text-[10px] font-mono text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950 border-blue-200 dark:border-blue-800 font-bold">
                          {p.txk_type}
                        </Badge>
                      </div>

                      <div className="font-bold text-slate-900 dark:text-slate-100 text-xs truncate">
                        {p.machine_model}
                      </div>

                      {isEarlier && (
                        <span className="text-[10px] font-bold text-amber-700 dark:text-amber-400">
                          {shortDate(p.plan_date)} ({p.shift_type === "day" ? t("day_shift") : t("night_shift")}) {tr("dan TXK da", "— на ТО")}
                        </span>
                      )}

                      <div className="flex items-center justify-between gap-1 text-[11px] text-slate-500 dark:text-slate-400 pt-1 border-t border-slate-100 dark:border-slate-800">
                        <span>{t("tasks_count")}: <strong className="text-slate-800 dark:text-slate-200">{doneCount}/{pOrders.length}</strong></span>
                        {inProgressCount > 0 ? (
                          <span className="text-amber-700 dark:text-amber-400 font-bold bg-amber-50 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800 px-1.5 rounded text-[10px]">
                            {inProgressCount} {t("in_progress_count")}
                          </span>
                        ) : doneCount === pOrders.length && pOrders.length > 0 ? (
                          <span className="text-emerald-700 dark:text-emerald-400 font-bold bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-1.5 rounded text-[10px]">
                            {t("all_done")}
                          </span>
                        ) : null}
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        )}

        {/* O'NG: TOPSHIRIQLAR RO'YXATI — jadval emas, kenglikka moslashadigan qatorlar (gorizontal scroll yo'q) */}
        <div className="@container flex-1 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 min-h-0 min-w-0">
          {!selectedPlan && !cardWorker ? (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-400 dark:text-slate-600 p-4 text-center">
              {loading ? <Loader2 className="size-8 animate-spin text-blue-600" /> : <TruckIcon className="size-12 mb-3 opacity-20" />}
              {!loading && <p className="text-sm font-semibold">{t("no_tech_selected")}</p>}
            </div>
          ) : (
            <>
              <div className="px-2.5 py-1.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/40 flex items-center justify-between gap-2 flex-wrap shrink-0">
                {!cardWorker && selectedPlan ? (
                  <div className="flex items-center gap-2 min-w-0">
                    <Badge className="font-mono bg-slate-900 text-white text-xs px-2 py-0.5 font-bold shrink-0">
                      #{selectedPlan.garage_number}
                    </Badge>
                    <h2 className="font-bold text-slate-900 dark:text-white text-xs truncate">
                      {selectedPlan.machine_model} — <strong className="text-blue-700 dark:text-blue-400">{selectedPlan.txk_type}</strong>
                      <span className="text-slate-500 dark:text-slate-400 font-medium"> • {t("total_tasks")}: {selectedPlanOrders.length}</span>
                    </h2>
                  </div>
                ) : (
                  <h2 className="font-bold text-slate-900 dark:text-white text-xs">{tr("Mening ishlarim", "Мои задания")}</h2>
                )}

                <div className="relative w-full @lg:w-52">
                  <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
                  <Input
                    value={taskSearch}
                    onChange={e => setTaskSearch(e.target.value)}
                    placeholder={t("search_task_placeholder")}
                    className="pl-8 h-8 text-xs bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
                  />
                </div>
              </div>

              <div className="flex-1 overflow-y-auto overflow-x-hidden p-1.5 space-y-2 min-h-0">
                {shownOrders.length === 0 ? (
                  <div className="p-8 text-center text-slate-400">
                    <LayersIcon className="size-10 mx-auto mb-2 opacity-40" />
                    {cardWorker
                      ? tr("Sizga bu smenada ish biriktirilmagan. Ustaga murojaat qiling.", "В эту смену вам не назначены задания. Обратитесь к мастеру.")
                      : tr("Topshiriqlar mavjud emas", "Задания отсутствуют")}
                  </div>
                ) : (
                  groupedOrders.map((group) => {
                    const groupHours = group.orders.reduce((sum, o) => sum + (o.norm_hours || 0), 0);
                    const actionable = group.orders.filter(canAct);
                    const isAllSectionSelected = actionable.length > 0 && actionable.every(o => selectedOrderIds.includes(o.id));

                    return (
                      <div key={group.key} className="border border-slate-200 dark:border-slate-800 rounded-lg overflow-hidden bg-white dark:bg-slate-900">

                        <div className="px-2 py-1.5 bg-slate-100 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2">
                          <div className="flex items-center gap-1.5 min-w-0">
                            {actionable.length > 0 && (
                              <button
                                type="button"
                                onClick={() => toggleSelectSection(group.orders)}
                                className="size-6 flex items-center justify-center text-slate-500 hover:text-slate-900 dark:hover:text-white shrink-0"
                                title={tr("Bo'limdagi ishlarni tanlash", "Выбрать работы секции")}
                              >
                                {isAllSectionSelected ? (
                                  <CheckSquareIcon className="size-4 text-blue-600" />
                                ) : (
                                  <SquareIcon className="size-4 text-slate-400" />
                                )}
                              </button>
                            )}
                            {group.garage && (
                              <Badge className="bg-blue-600 text-white font-mono font-bold text-xs px-2 py-0.5 shrink-0">
                                #{group.garage}
                              </Badge>
                            )}
                            <Badge className="bg-slate-900 text-white font-mono font-bold text-[11px] px-2 py-0.5 shrink-0">
                              {group.sectionKey}
                            </Badge>
                            <span className="font-bold text-slate-900 dark:text-white text-[11px] truncate">
                              {group.label} • {group.orders.length}
                            </span>
                          </div>

                          <span className="font-mono text-emerald-800 dark:text-emerald-300 font-bold text-[11px] shrink-0">
                            {groupHours.toFixed(1)} h
                          </span>
                        </div>

                        <div className="divide-y divide-slate-100 dark:divide-slate-800">
                          {group.orders.map((order) => {
                            const isInProgress = order.status === "in_progress";
                            const actable = canAct(order);
                            const isCarryover = !!(order.carryover_id || order.is_carryover);
                            const isSelected = selectedOrderIds.includes(order.id);

                            return (
                              <div
                                key={order.id}
                                className={cn(
                                  "px-2 py-1.5 flex items-start gap-x-2 gap-y-1.5 flex-wrap @xl:flex-nowrap @xl:items-center",
                                  isSelected && "bg-blue-50/60 dark:bg-blue-950/30",
                                  isInProgress && !isSelected && "bg-amber-50/40 dark:bg-amber-950/20"
                                )}
                              >
                                <div className="flex items-start gap-2 flex-1 min-w-0 basis-full @xl:basis-0">
                                  <div className="w-5 pt-0.5 flex justify-center shrink-0">
                                    {actable ? (
                                      <input
                                        type="checkbox"
                                        checked={isSelected}
                                        onChange={() => toggleSelectOrder(order.id)}
                                        className="size-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                                      />
                                    ) : (
                                      <span className="text-slate-300 dark:text-slate-700">—</span>
                                    )}
                                  </div>
                                  <Badge variant="outline" className="font-mono font-bold text-[11px] px-1.5 py-0.5 shrink-0 border-slate-300 dark:border-slate-700 text-slate-900 dark:text-slate-100">
                                    {order.item_number || "—"}
                                  </Badge>
                                  <div className="min-w-0 flex-1">
                                    <div className="font-bold text-slate-900 dark:text-slate-100 leading-snug break-words">
                                      {order.work_name}
                                    </div>
                                    <div className="flex items-center gap-x-2 gap-y-0.5 flex-wrap mt-0.5 text-[11px] text-slate-500 dark:text-slate-400">
                                      <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400">
                                        {order.norm_hours} {order.unit}
                                      </span>
                                      {!cardWorker && (order.worker_name ? (
                                        <span className="font-bold text-slate-700 dark:text-slate-300">{order.worker_name}</span>
                                      ) : (
                                        <span className="italic text-slate-400 dark:text-slate-600">{t("not_assigned")}</span>
                                      ))}
                                      {isDeclinedByWorker(order) ? (
                                        <span
                                          className="inline-flex items-center gap-1 text-[10px] font-bold text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/60 border border-amber-300 dark:border-amber-800 px-1.5 rounded"
                                          title={order.reason_name || ""}
                                        >
                                          <UndoIcon className="size-3" /> {tr("Ustaga qaytarildi", "Возвращено мастеру")}
                                        </span>
                                      ) : (
                                        <span className={cn(
                                          "text-[10px] font-bold border px-1.5 rounded",
                                          order.status === "rejected"
                                            ? "bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800"
                                            : "bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700"
                                        )}>
                                          {statusLabel(order.status, locale)}
                                        </span>
                                      )}
                                      {order.started_at && order.status !== "assigned" && (
                                        <LiveTimeBadge order={order} now={currentNow} overdueText={t("overdue_alert")} />
                                      )}
                                      {isCarryover && (
                                        <span className="text-[9.5px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/70 border border-amber-300 dark:border-amber-800 px-1.5 rounded">
                                          {tr("Oldingi TXK qarzi", "Долг с пред. ТО")} ({order.txk_type})
                                        </span>
                                      )}
                                    </div>
                                  </div>
                                </div>

                                <div className="flex items-center gap-1.5 ml-auto shrink-0">
                                  {actable && !isDeclinedByWorker(order) && (
                                    <Button
                                      size="sm"
                                      variant="outline"
                                      onClick={() => initiateDeclineOrders([order.id])}
                                      title={tr("Bajara olmayman — sabab bilan ustaga qaytarish", "Не могу выполнить — вернуть мастеру")}
                                      className="h-9 px-2.5 border-amber-300 dark:border-amber-800 text-amber-800 dark:text-amber-300 hover:bg-amber-50 dark:hover:bg-amber-950/40 font-bold text-[11px] flex items-center gap-1"
                                    >
                                      <UndoIcon className="size-3.5" /> {tr("Bajara olmayman", "Не могу")}
                                    </Button>
                                  )}
                                  {actable && isStartable(order) && (
                                    <Button
                                      size="sm"
                                      onClick={() => initiateStartOrders([order.id])}
                                      className="h-9 min-w-28 px-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-sm flex items-center gap-1.5"
                                    >
                                      <PlayIcon className="size-3.5 fill-current" /> {t("btn_start")}
                                    </Button>
                                  )}
                                  {actable && isInProgress && (
                                    <Button
                                      size="sm"
                                      onClick={() => initiateFinishOrders([order.id])}
                                      className="h-9 min-w-28 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm flex items-center gap-1.5"
                                    >
                                      <CheckCircle2Icon className="size-4" /> {t("btn_finish")}
                                    </Button>
                                  )}
                                  {isDone(order) && (
                                    <span className="text-emerald-700 dark:text-emerald-400 font-bold text-[11px] inline-flex items-center gap-1">
                                      <CheckCheckIcon className="size-3.5" /> {t("status_done")}
                                    </span>
                                  )}
                                  {order.status === "pending" && (
                                    <span className="text-slate-400 dark:text-slate-600 italic text-[11px]">{t("status_waiting_master")}</span>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    );
                  })
                )}
              </div>

              {/* ═══════════ GURUHLI AMALLAR (ro'yxat ostida — qatorlarni yopmaydi, tor ekranda o'raladi) ═══════════ */}
              {selectedOrderIds.length > 0 && (
                <div className="flex items-center justify-end gap-1.5 flex-wrap px-2.5 py-2 border-t-2 border-blue-600 bg-blue-50/70 dark:bg-slate-800 shrink-0">
                  <span className="mr-auto text-xs font-bold text-slate-800 dark:text-slate-200">
                    <span className="inline-flex items-center justify-center min-w-5 h-5 px-1.5 mr-1.5 bg-blue-600 text-white text-[11px] font-mono rounded-full">
                      {selectedOrderIds.length}
                    </span>
                    {tr("ta topshiriq tanlandi", "заданий выбрано")}
                  </span>

                  {!selectedOrdersData.isSingleWorker && (
                    <span className="text-[11px] text-amber-700 dark:text-amber-400 font-bold">
                      {tr("Faqat bitta xodim ishlarini tanlang", "Выберите работы одного исполнителя")}
                    </span>
                  )}
                  {selectedOrdersData.allAssigned && !selectedOrdersData.isSingleMachine && (
                    <span className="text-[11px] text-amber-700 dark:text-amber-400 font-bold">
                      {tr("Boshlash uchun bitta texnika ishlarini tanlang", "Для старта выберите одну технику")}
                    </span>
                  )}

                  {selectedOrdersData.allAssigned && (
                    <Button
                      size="sm"
                      disabled={!selectedOrdersData.isSingleWorker || !selectedOrdersData.isSingleMachine}
                      onClick={() => initiateStartOrders(selectedOrderIds)}
                      className="h-9 px-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs flex items-center gap-1.5"
                    >
                      <PlayIcon className="size-3.5 fill-current" />
                      {tr(`Barchasini boshlash (${selectedOrderIds.length})`, `Начать все (${selectedOrderIds.length})`)}
                    </Button>
                  )}

                  {selectedOrdersData.allInProgress && (
                    <Button
                      size="sm"
                      disabled={!selectedOrdersData.isSingleWorker}
                      onClick={() => initiateFinishOrders(selectedOrderIds)}
                      className="h-9 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center gap-1.5"
                    >
                      <CheckCircle2Icon className="size-3.5" />
                      {tr(`Barchasini tugatish (${selectedOrderIds.length})`, `Завершить все (${selectedOrderIds.length})`)}
                    </Button>
                  )}

                  {(selectedOrdersData.allAssigned || selectedOrdersData.allInProgress) && (
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={!selectedOrdersData.isSingleWorker}
                      onClick={() => initiateDeclineOrders(selectedOrderIds)}
                      className="h-9 px-3 border-amber-300 dark:border-amber-800 text-amber-800 dark:text-amber-300 hover:bg-amber-50 dark:hover:bg-amber-950/40 font-bold text-xs flex items-center gap-1.5"
                    >
                      <UndoIcon className="size-3.5" />
                      {tr(`Bajara olmayman (${selectedOrderIds.length})`, `Не могу (${selectedOrderIds.length})`)}
                    </Button>
                  )}

                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => setSelectedOrderIds([])}
                    className="h-9 px-2.5 text-slate-600 dark:text-slate-300 text-xs font-semibold"
                  >
                    {tr("Bekor qilish", "Отменить")}
                  </Button>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* ═══════════════ 1. MEHNAT MUHOFAZASI MODALI (1, 2, 3-GURUH NAVBATI BILAN) ═══════════════ */}
      {currentBriefing && (
        <Dialog open onOpenChange={(open) => { if (!open) setBriefingQueue([]); }}>
          <DialogContent 
            onInteractOutside={(e) => e.preventDefault()} 
            className="max-w-2xl rounded-2xl p-0 overflow-hidden bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 flex flex-col max-h-[85vh] shadow-2xl [&>button]:hidden"
          >
            {/* Header: Guruh badge va qoida navbati */}
            <div className="px-6 py-4 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-3 shrink-0">
              <div className="flex items-center gap-3 min-w-0">
                <div className={cn(
                  "size-9 rounded-xl border flex items-center justify-center shrink-0",
                  currentBriefing.hazard_group === 3 && "bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/20",
                  currentBriefing.hazard_group === 2 && "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20",
                  currentBriefing.hazard_group === 1 && "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20"
                )}>
                  <ShieldAlertIcon className="size-5" />
                </div>
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className={cn(
                      "text-[10px] font-bold font-mono px-2 py-0.5",
                      currentBriefing.hazard_group === 3 && "bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950 dark:text-rose-300",
                      currentBriefing.hazard_group === 2 && "bg-amber-50 text-amber-700 border-amber-300 dark:bg-amber-950 dark:text-amber-300",
                      currentBriefing.hazard_group === 1 && "bg-emerald-50 text-emerald-700 border-emerald-300 dark:bg-emerald-950 dark:text-emerald-300"
                    )}>
                      {{ 1: "1-guruh (Oddiy)", 2: "2-guruh (O'rtacha)", 3: "3-guruh (Xavfli)" }[currentBriefing.hazard_group]}
                    </Badge>
                    {briefingQueue.length > 1 && (
                      <span className="text-[11px] font-bold text-slate-400">
                        ({currentBriefingIndex + 1} / {briefingQueue.length})
                      </span>
                    )}
                  </div>
                  <h3 className="font-extrabold text-sm sm:text-base text-slate-900 dark:text-white truncate mt-1">
                    {currentBriefing.measure_title}
                  </h3>
                </div>
              </div>

              <div className="flex items-center gap-3 shrink-0">
                {/* 10 Soniyalik Jonli Taymer */}
                {safetyCountdown > 0 ? (
                  <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-rose-50 dark:bg-rose-950/60 border border-rose-300 dark:border-rose-800 text-rose-700 dark:text-rose-300 font-mono font-black text-xs animate-pulse">
                    <TimerIcon className="size-3.5" />
                    <span>00:{String(safetyCountdown).padStart(2, "0")}</span>
                  </div>
                ) : (
                  <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-800 text-emerald-700 dark:text-emerald-300 font-bold text-xs">
                    <ShieldCheckIcon className="size-4 text-emerald-600 dark:text-emerald-400" />
                  </div>
                )}

                <button
                  type="button"
                  onClick={() => setBriefingQueue([])}
                  aria-label="Yopish"
                  className="size-8 rounded-lg flex items-center justify-center text-slate-400 hover:text-slate-700 hover:bg-slate-200 dark:hover:bg-slate-800 dark:hover:text-slate-200 transition-colors"
                >
                  <X className="size-5" />
                </button>
              </div>
            </div>

            {/* Qaysi ishlarga tegishli ekanligi */}
            <div className="px-6 py-2 bg-slate-100/60 dark:bg-slate-800/40 border-b border-slate-200/60 dark:border-slate-800 text-[11px] text-slate-600 dark:text-slate-400 flex items-center gap-1.5 overflow-x-auto whitespace-nowrap">
              <span className="font-bold">{tr("Qamrab olingan ishlar:", "Связанные работы:")}</span>
              <span>{currentBriefing.work_names.join(" • ")}</span>
            </div>

            {/* Qoida matni */}
            <div className="p-6 overflow-y-auto flex-1 bg-white dark:bg-slate-900">
              {currentBriefing.measure_content ? (
                <div
                  className="text-xs sm:text-[13px] text-slate-800 dark:text-slate-200 leading-relaxed font-medium space-y-2 [&>ol]:list-decimal [&>ol]:pl-5 [&>ul]:list-disc [&>ul]:pl-5"
                  dangerouslySetInnerHTML={{ __html: sanitizeHtml(currentBriefing.measure_content) }}
                />
              ) : (
                <div className="text-xs sm:text-[13px] text-slate-700 dark:text-slate-300 font-medium">
                  {currentBriefing.measure_description || currentBriefing.measure_title}
                </div>
              )}
            </div>

            {/* Pastki tugma */}
            <div className="p-4 bg-slate-50 dark:bg-slate-800/50 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between shrink-0">
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                {currentBriefing.hazard_group === 3 ? (
                  <strong className="text-rose-600 dark:text-rose-400">⚠️ Xavfli operatsiya: qoidalar bilan qat'iy tanishing!</strong>
                ) : (
                  <span>Yo'riqnomani diqqat bilan o'qing</span>
                )}
              </span>

              {safetyCountdown > 0 ? (
                <Button disabled className="h-9 px-5 font-bold text-xs bg-slate-200 dark:bg-slate-800 text-slate-500 cursor-not-allowed">
                  {tr(`O'qib chiqing (${safetyCountdown}s)`, `Ознакомьтесь (${safetyCountdown} сек)`)}
                </Button>
              ) : (
                <Button 
                  onClick={handleNextBriefingOrScan} 
                  className="h-9 px-5 font-bold text-xs bg-emerald-600 hover:bg-emerald-700 text-white shadow-md flex items-center gap-1.5"
                >
                  <span>
                    {currentBriefingIndex < briefingQueue.length - 1
                      ? tr(`Keyingi qoida (${currentBriefingIndex + 2}/${briefingQueue.length}) →`, `Следующее правило →`)
                      : tr("Tanishib chiqdim, RFID skanerlash →", "Ознакомился, сканировать RFID →")}
                  </span>
                  <ArrowRightIcon className="size-3.5" />
                </Button>
              )}
            </div>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ 1.5 BAJARA OLMAYMAN — SABAB TANLASH ═══════════════ */}
      {declineOrderIds && (
        <Dialog open onOpenChange={(o) => !o && setDeclineOrderIds(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl">
            <DialogHeader className="space-y-2">
              <div className="size-12 rounded-2xl bg-amber-100 dark:bg-amber-950 text-amber-600 dark:text-amber-400 flex items-center justify-center mx-auto">
                <UndoIcon className="size-6" />
              </div>
              <DialogTitle className="text-center text-base font-bold">
                {tr("Ishni bajara olmayman", "Не могу выполнить работу")}
              </DialogTitle>
              <DialogDescription className="text-center text-xs text-slate-500 dark:text-slate-400">
                {declineOrderIds.length > 1
                  ? tr(`${declineOrderIds.length} ta ish tanlangan`, `Выбрано заданий: ${declineOrderIds.length}`)
                  : workOrders.find(w => w.id === declineOrderIds[0])?.work_name}
                <br />
                {tr("Sababni tanlang, keyin kartangizni tekkizing. Ish ustaga qaytadi.",
                    "Выберите причину и приложите карту. Работа вернётся мастеру.")}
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
                <Input
                  value={declineComment}
                  onChange={(e) => setDeclineComment(e.target.value)}
                  maxLength={500}
                  className="h-9 text-xs"
                />
              </div>
            </div>
            <DialogFooter className="mt-3 flex gap-2 sm:justify-end">
              <Button variant="outline" onClick={() => setDeclineOrderIds(null)} className="h-10 text-xs font-bold rounded-xl">
                {t("btn_cancel")}
              </Button>
              <Button onClick={confirmDeclineReason} className="h-10 bg-amber-500 hover:bg-amber-600 text-white text-xs font-bold rounded-xl">
                <UndoIcon className="size-4 mr-1.5" /> {tr("Davom etish — karta", "Далее — карта")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ 2. RFID SKANERLASH MODALI ═══════════════ */}
      {rfidModal && (
        <RfidScanDialog
          open={true}
          action={rfidModal.action}
          order={{
            garageNumber: rfidModal.sampleOrder.garage_number,
            workName: rfidModal.orderIds.length > 1
              ? `${rfidModal.orderIds.length} ta topshiriq tanlangan`
              : rfidModal.sampleOrder.work_name,
            workerName: rfidModal.sampleOrder.worker_name,
          }}
          title={
            rfidModal.action === "decline"
              ? tr(
                  rfidModal.orderIds.length > 1 ? `${rfidModal.orderIds.length} ta ishni ustaga qaytarish` : "Ishni ustaga qaytarish",
                  rfidModal.orderIds.length > 1 ? `Вернуть мастеру ${rfidModal.orderIds.length} заданий` : "Вернуть мастеру"
                )
              : rfidModal.action === "start"
              ? tr(
                  rfidModal.orderIds.length > 1 ? `${rfidModal.orderIds.length} ta ishni boshlash` : "Ishni boshlash",
                  rfidModal.orderIds.length > 1 ? `Начать ${rfidModal.orderIds.length} заданий` : "Начать работу"
                )
              : tr(
                  rfidModal.orderIds.length > 1 ? `${rfidModal.orderIds.length} ta ishni yakunlash` : "Ishni yakunlash",
                  rfidModal.orderIds.length > 1 ? `Завершить ${rfidModal.orderIds.length} заданий` : "Завершить работу"
                )
          }
          state={scanState}
          scannedName={scannedCardInfo?.name}
          scannedUid={scannedCardInfo?.uid}
          errorMessage={rfidErrorMsg}
          locale={locale}
          deviceWarning={rfidWarning}
          labels={{
            tech: t("tech_label"),
            task: t("task_label"),
            worker: t("worker_label"),
            cancel: t("btn_cancel"),
          }}
          onCancel={() => {
            setRfidModal(null);
            scanBusyRef.current = false;
          }}
        />
      )}

      {/* ═══════════════ 3. MARKAZIY XABARLAR MODALI ═══════════════ */}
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