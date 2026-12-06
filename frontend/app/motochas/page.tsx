"use client";

import { Fragment, useEffect, useMemo, useRef, useState } from "react";
import {
  Loader2, GaugeIcon, SearchIcon,
  RefreshCwIcon, SaveIcon, SaveAllIcon, TruckIcon, CheckCircle2Icon,
  XIcon, DatabaseIcon, ArrowRightIcon, FilterIcon
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { DatePicker } from "@/components/ui/date-picker";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
interface TxkScheduleItem {
  hour: number;
  txk_type: string;
}

export interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  moto_hours: number;
  moto_hours_updated_at: string | null;
  cycle_max?: number;
  txk_schedule?: TxkScheduleItem[];      // reglament TXK jadvali (soat -> tur)
  last_txk_point?: number | null;        // oxirgi TXK qaysi hisoblagich nuqtasiga tegishli
  last_txk_hours?: number | null;
  last_txk_date?: string | null;
  last_txk_type?: string | null;
  next_txk_hours?: number | null;        // birinchi xizmat ko'rsatilmagan nuqta
  next_txk_type?: string | null;
  due_txk_hours?: number | null;         // hozir rejalashtirilishi kerak bo'lgan TXK
  due_txk_type?: string | null;
  txk_overdue_by?: number;
  next_txk_is_forecast?: boolean;        // oxirgi TXK kiritilmagan — hisoblagich bo'yicha taxmin
  hours_to_next_txk?: number | null;
  status: string;
  is_active: boolean;
}

interface CycleEdit {
  hours: string;
  txkType: string;   // "" — avtomatik (hisoblagich nuqtasidan)
  date: string;
  dirty: boolean;
}

type PreviewState = { loading: true } | { machine: Machine } | { error: string };

/*
 * BARCHA HISOB BACKENDDA (app/services/txk_cycle.py):
 *   TXK nuqtalari moto-soat hisoblagichida: 250, 500, 750, ...
 *   nuqta turi = shu nuqtani qoldiqsiz bo'ladigan eng katta reglament bo'limi;
 *   kechikib/erta qilingan TXK jadvalni surmaydi.
 * Sahifa faqat kiritadi va backend natijasini (dry_run bilan oldindan) ko'rsatadi.
 */
const tr = (locale: string, uz: string, ru: string) => (locale === "ru" ? ru : uz);
const fmt = (n: number | null | undefined) => (n === null || n === undefined ? "—" : n.toLocaleString());

/** "YYYY-MM-DD" <-> Date (mahalliy vaqt, UTC siljishisiz) */
const isoToDate = (s: string): Date | undefined => {
  if (!s) return undefined;
  const [y, mo, d] = s.slice(0, 10).split("-").map(Number);
  return y && mo && d ? new Date(y, mo - 1, d) : undefined;
};
const dateToIso = (d?: Date): string =>
  d ? `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}` : "";

const isCalibrated = (m: Machine) => m.last_txk_hours !== null && m.last_txk_hours !== undefined;
const isOverdue = (m: Machine) =>
  !m.next_txk_is_forecast &&
  m.next_txk_hours !== null && m.next_txk_hours !== undefined && m.moto_hours >= m.next_txk_hours;

function initialEdit(m: Machine): CycleEdit {
  if (!isCalibrated(m)) return { hours: "", txkType: "", date: "", dirty: false };
  return {
    hours: String(m.last_txk_hours),
    txkType: "",
    date: m.last_txk_date ? m.last_txk_date.slice(0, 10) : "",
    dirty: false,
  };
}

/** Tez mahalliy tekshiruv (to'liq tekshiruv backendda). clear — moslashni bekor qilish. */
function localCheck(edit: CycleEdit, m: Machine, locale: string): { clear: boolean; error: string | null } {
  if (edit.hours.trim() === "") return { clear: true, error: null };
  const hours = Number(edit.hours);
  if (!Number.isFinite(hours) || hours < 0) {
    return { clear: false, error: tr(locale, "Moto-soat noto'g'ri", "Некорректные моточасы") };
  }
  if (hours > m.moto_hours + 0.5) {
    return {
      clear: false,
      error: tr(
        locale,
        `Oxirgi TXK soati joriy moto-soatdan (${fmt(m.moto_hours)}) katta bo'lishi mumkin emas`,
        `Моточасы последнего ТО не могут быть больше текущих (${fmt(m.moto_hours)})`
      ),
    };
  }
  if (edit.date) {
    const d = new Date(edit.date);
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    if (isNaN(d.getTime()) || d > tomorrow) {
      return { clear: false, error: tr(locale, "Sana noto'g'ri yoki kelajakda", "Дата некорректна или в будущем") };
    }
  }
  return { clear: false, error: null };
}

function calibratePayload(edit: CycleEdit) {
  if (edit.hours.trim() === "") return { hours: null, txk_type: null, date: null };
  return { hours: Number(edit.hours), txk_type: edit.txkType || null, date: edit.date || null };
}

const errText = (e: any) => e?.response?.data?.detail
  ? (typeof e.response.data.detail === "string" ? e.response.data.detail : JSON.stringify(e.response.data.detail))
  : e?.message || "Xato";

export default function MotoChasPage() {
  const { t, locale } = useI18nTheme();

  const [machines, setMachines] = useState<Machine[]>([]);
  const [loading, setLoading] = useState(true);
  const [savingIds, setSavingIds] = useState<Set<number>>(new Set());
  const [savingBulk, setSavingBulk] = useState(false);

  const [search, setSearch] = useState("");
  const [cycleEdits, setCycleEdits] = useState<Record<number, CycleEdit>>({});
  const [previews, setPreviews] = useState<Record<number, PreviewState>>({});
  const previewTimers = useRef<Record<number, ReturnType<typeof setTimeout>>>({});

  const [statusFilter, setStatusFilter] = useState<"all" | "calibrated" | "uncalibrated" | "overdue" | "dirty">("all");

  /* ═══════════════ MA'LUMOTLARNI BAZADAN YUKLASH ═══════════════ */
  const loadData = async () => {
    setLoading(true);
    try {
      const mData = await api.get<Machine[]>("/api/machines?active_only=true");
      const mList = mData || [];
      setMachines(mList);

      const edits: Record<number, CycleEdit> = {};
      mList.forEach((m) => {
        edits[m.id] = initialEdit(m);
      });
      setCycleEdits(edits);
      setPreviews({});
    } catch (e: any) {
      console.error("Ma'lumotlarni yuklashda xato:", e);
      alert(tr(locale, "Texnikalarni yuklab bo'lmadi: ", "Не удалось загрузить технику: ") + errText(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /** Tahrir o'zgarganda backenddan oldindan ko'rinish (saqlanmaydi). */
  const schedulePreview = (m: Machine, edit: CycleEdit) => {
    clearTimeout(previewTimers.current[m.id]);
    const { clear, error } = localCheck(edit, m, locale);
    if (clear || error) {
      setPreviews((p) => {
        const n = { ...p };
        delete n[m.id];
        return n;
      });
      return;
    }
    setPreviews((p) => ({ ...p, [m.id]: { loading: true } }));
    previewTimers.current[m.id] = setTimeout(async () => {
      try {
        const res = await api.post<Machine>(`/api/machines/${m.id}/calibrate?dry_run=true`, calibratePayload(edit));
        setPreviews((p) => ({ ...p, [m.id]: { machine: res } }));
      } catch (e: any) {
        setPreviews((p) => ({ ...p, [m.id]: { error: errText(e) } }));
      }
    }, 400);
  };

  const updateEdit = (m: Machine, patch: Partial<CycleEdit>) => {
    const next = { ...(cycleEdits[m.id] ?? initialEdit(m)), ...patch, dirty: true };
    setCycleEdits((prev) => ({ ...prev, [m.id]: next }));
    schedulePreview(m, next);
  };

  const dirtyCount = useMemo(
    () => Object.values(cycleEdits).filter((e) => e.dirty).length,
    [cycleEdits]
  );

  /* ═══════════════ GURUHLASH VA SARALASH (FILTR BILAN) ═══════════════ */
  const { groups, rowIndex } = useMemo(() => {
    const q = search.trim().toLowerCase();

    const filtered = machines.filter((m) => {
      if (m.status === "inactive") return false;

      if (statusFilter === "calibrated" && !isCalibrated(m)) return false;
      if (statusFilter === "uncalibrated" && isCalibrated(m)) return false;
      if (statusFilter === "overdue" && !isOverdue(m)) return false;
      if (statusFilter === "dirty" && !cycleEdits[m.id]?.dirty) return false;

      if (q) {
        return (
          m.garage_number.toLowerCase().includes(q) ||
          m.model.toLowerCase().includes(q) ||
          m.manufacturer.toLowerCase().includes(q)
        );
      }
      return true;
    });

    const map = new Map<string, Machine[]>();
    filtered.forEach((m) => {
      const key = m.manufacturer.trim() || "Noma'lum";
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(m);
    });

    const arr = Array.from(map.entries()).sort((a, b) =>
      a[0].localeCompare(b[0], "ru", { numeric: true })
    );

    arr.forEach(([, list]) =>
      list.sort(
        (a, b) =>
          (parseInt(a.garage_number, 10) || 0) - (parseInt(b.garage_number, 10) || 0)
      )
    );

    const rowIndex: Record<number, number> = {};
    let counter = 0;
    arr.forEach(([, list]) =>
      list.forEach((m) => {
        counter += 1;
        rowIndex[m.id] = counter;
      })
    );

    return { groups: arr, rowIndex };
  }, [machines, search, statusFilter, cycleEdits]);

  const stats = useMemo(() => {
    let withCycle = 0;
    let overdue = 0;
    machines.forEach((m) => {
      if (isCalibrated(m)) withCycle++;
      if (isOverdue(m)) overdue++;
    });
    return { total: machines.length, withCycle, withoutCycle: machines.length - withCycle, overdue };
  }, [machines]);

  /** Backend javobini (haqiqiy saqlangan holat) jadvalga qo'yadi. */
  const applySaved = (saved: Machine) => {
    setMachines((prev) => prev.map((x) => (x.id === saved.id ? { ...x, ...saved } : x)));
    setCycleEdits((prev) => ({ ...prev, [saved.id]: initialEdit(saved) }));
    setPreviews((p) => {
      const n = { ...p };
      delete n[saved.id];
      return n;
    });
  };

  const calibrate = (m: Machine, edit: CycleEdit) =>
    api.post<Machine>(`/api/machines/${m.id}/calibrate`, calibratePayload(edit));

  const confirmClear = (list: Machine[]) => {
    if (list.length === 0) return true;
    return confirm(
      tr(
        locale,
        `${list.map((m) => "#" + m.garage_number).join(", ")}: oxirgi TXK ma'lumoti o'chiriladi, keyingi TXK hisoblagich bo'yicha taxmin qilinadi. Davom etasizmi?`,
        `${list.map((m) => "#" + m.garage_number).join(", ")}: данные о последнем ТО будут удалены, следующее ТО — прогноз по счётчику. Продолжить?`
      )
    );
  };

  /* ═══════════════ YAKKA TEXNIKANI SAQLASH ═══════════════ */
  const saveCycle = async (m: Machine) => {
    const edit = cycleEdits[m.id];
    if (!edit || !edit.dirty) return;

    const { error, clear } = localCheck(edit, m, locale);
    if (error) return alert(`#${m.garage_number}: ${error}`);
    if (clear && !confirmClear([m])) return;

    setSavingIds((prev) => new Set(prev).add(m.id));
    try {
      applySaved(await calibrate(m, edit));
    } catch (e: any) {
      alert(`#${m.garage_number}: ` + errText(e));
    } finally {
      setSavingIds((prev) => {
        const n = new Set(prev);
        n.delete(m.id);
        return n;
      });
    }
  };

  /* ═══════════════ BARCHA O'ZGARISHLARNI BIRDA SAQLASH ═══════════════ */
  const saveAllDirty = async () => {
    const dirty = machines.filter((m) => cycleEdits[m.id]?.dirty);
    if (dirty.length === 0) return;

    const toClear: Machine[] = [];
    for (const m of dirty) {
      const { error, clear } = localCheck(cycleEdits[m.id], m, locale);
      if (error) return alert(`#${m.garage_number}: ${error}`);
      if (clear) toClear.push(m);
    }
    if (!confirmClear(toClear)) return;

    setSavingBulk(true);
    try {
      const results = await Promise.allSettled(
        dirty.map(async (m) => applySaved(await calibrate(m, cycleEdits[m.id])))
      );

      const failed = results
        .map((r, i) => ({ r, m: dirty[i] }))
        .filter((x): x is { r: PromiseRejectedResult; m: Machine } => x.r.status === "rejected");
      const okCount = results.length - failed.length;

      if (failed.length === 0) {
        alert(
          locale === "ru"
            ? `✅ Успешно сохранено: ${okCount} ед.!`
            : `✅ ${okCount} ta texnikaning TXK ma'lumoti saqlandi!`
        );
      } else {
        alert(
          `${tr(locale, "Saqlandi", "Сохранено")}: ${okCount}\n` +
            `${tr(locale, "Xatolik", "Ошибка")}:\n` +
            failed.map((f) => `#${f.m.garage_number}: ${errText(f.r.reason)}`).join("\n")
        );
      }
    } finally {
      setSavingBulk(false);
    }
  };

  const resetCycle = (m: Machine) => {
    clearTimeout(previewTimers.current[m.id]);
    setCycleEdits((prev) => ({ ...prev, [m.id]: initialEdit(m) }));
    setPreviews((p) => {
      const n = { ...p };
      delete n[m.id];
      return n;
    });
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-8 animate-spin text-blue-600" />
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
          {locale === "ru" ? "Загрузка данных базы..." : "Baza ma'lumotlari yuklanmoqda..."}
        </span>
      </div>
    );
  }

  return (
    <div className="w-full space-y-3.5 pb-16 text-xs">

      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shrink-0">
            <GaugeIcon className="size-5 text-amber-400 dark:text-white" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-white leading-tight">
              {t("mc_title")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {t("mc_sub")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            disabled={loading}
            className="h-9 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 font-bold"
          >
            <RefreshCwIcon className={cn("size-3.5 mr-1.5", loading && "animate-spin")} /> {t("refresh")}
          </Button>
          <Button
            onClick={saveAllDirty}
            disabled={savingBulk || dirtyCount === 0}
            size="sm"
            className="bg-blue-600 hover:bg-blue-700 text-white h-9 px-4 font-bold shadow-sm text-xs disabled:opacity-50"
          >
            {savingBulk ? <Loader2 className="size-3.5 animate-spin mr-1.5" /> : <SaveAllIcon className="size-3.5 mr-1.5" />}
            {t("mc_btn_save_all")} {dirtyCount > 0 && `(${dirtyCount})`}
          </Button>
        </div>
      </div>

      {/* 2. TOOLBAR: BOSILADIGAN QULAY FILTR TUGMALARI */}
      <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row items-center justify-between gap-3">
        
        {/* ✅ BOSILADIGAN TABS (Jami / Moslangan / Kiritilmagan / O'zgartirilgan) */}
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
            <span>{t("mc_stat_total")}:</span>
            <span className="font-mono">{stats.total}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("calibrated")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "calibrated"
                ? "bg-emerald-600 text-white shadow-xs"
                : "text-emerald-700 dark:text-emerald-400 bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-200/60 dark:border-emerald-800/60 hover:bg-emerald-100"
            )}
          >
            <span>{t("mc_stat_calibrated")}:</span>
            <span className="font-mono">{stats.withCycle}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("uncalibrated")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "uncalibrated"
                ? "bg-rose-600 text-white shadow-xs"
                : "text-rose-700 dark:text-rose-400 bg-rose-50/70 dark:bg-rose-950/40 border border-rose-200/60 dark:border-rose-800/60 hover:bg-rose-100"
            )}
          >
            <span>{t("mc_stat_not_entered")}:</span>
            <span className="font-mono">{stats.withoutCycle}</span>
          </button>

          <button
            type="button"
            onClick={() => setStatusFilter("overdue")}
            className={cn(
              "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5",
              statusFilter === "overdue"
                ? "bg-rose-700 text-white shadow-xs"
                : "text-rose-800 dark:text-rose-300 bg-white dark:bg-slate-900 border border-rose-300/70 dark:border-rose-800/60 hover:bg-rose-50"
            )}
          >
            <span>{tr(locale, "TXK kechikkan", "ТО просрочено")}:</span>
            <span className="font-mono">{stats.overdue}</span>
          </button>

          {dirtyCount > 0 && (
            <button
              type="button"
              onClick={() => setStatusFilter("dirty")}
              className={cn(
                "px-3 py-1.5 rounded-md transition-all font-bold text-xs flex items-center gap-1.5 animate-pulse",
                statusFilter === "dirty"
                  ? "bg-amber-600 text-white shadow-xs"
                  : "text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/60 border border-amber-300 dark:border-amber-800 hover:bg-amber-100"
              )}
            >
              <span>Saqlanmagan:</span>
              <span className="font-mono">{dirtyCount}</span>
            </button>
          )}
        </div>

        {/* Qidiruv */}
        <div className="relative w-full md:w-80">
          <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t("mc_search_ph")}
            className="pl-8 h-8.5 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
          />
        </div>
      </div>

      {/* 3. JADVAL */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
            <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 font-bold uppercase tracking-wider text-[11px]">
              <tr>
                <th className="py-3 px-3 w-10 text-center text-slate-400">№</th>
                <th className="py-3 px-3 w-28">{t("col_garage_num")}</th>
                <th className="py-3 px-3 min-w-[130px]">{t("mc_col_brand")}</th>
                <th className="py-3 px-3 min-w-[130px]">{t("mc_col_model")}</th>
                <th className="py-3 px-3 w-36 text-center bg-slate-100/60 dark:bg-slate-800 font-bold text-slate-800 dark:text-slate-200 border-l border-slate-200 dark:border-slate-800">
                  {t("mc_col_current_hours")}
                </th>

                <th className="py-3 px-4 min-w-[340px] text-center bg-amber-50/50 dark:bg-amber-950/30 text-amber-950 dark:text-amber-200 font-bold border-l border-amber-200 dark:border-slate-800">
                  {tr(locale, "Oxirgi o'tkazilgan TXK", "Последнее выполненное ТО")}
                </th>

                <th className="py-3 px-4 min-w-[280px] bg-blue-50/40 dark:bg-blue-950/30 text-blue-950 dark:text-blue-200 font-bold border-l border-blue-200 dark:border-slate-800">
                  {t("mc_col_calc_result")}
                </th>

                <th className="py-3 px-3 w-28 text-center border-l border-slate-200 dark:border-slate-800">
                  {t("col_actions")}
                </th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {groups.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-12 text-center text-slate-400">
                    {statusFilter === "calibrated" && "Sikli moslangan texnikalar topilmadi"}
                    {statusFilter === "uncalibrated" && "Kiritilmagan texnikalar topilmadi"}
                    {statusFilter === "dirty" && "O'zgartirilgan texnikalar mavjud emas"}
                    {statusFilter === "overdue" && tr(locale, "TXK muddati o'tgan texnika yo'q", "Нет техники с просроченным ТО")}
                    {statusFilter === "all" && t("mc_no_machines")}
                  </td>
                </tr>
              ) : (
                groups.map(([manufacturer, list]) => (
                  <Fragment key={manufacturer}>
                    <tr className="bg-slate-100/80 dark:bg-slate-800/80 border-y border-slate-200 dark:border-slate-800">
                      <td colSpan={8} className="py-2 px-3">
                        <div className="flex items-center gap-2">
                          <TruckIcon className="size-3.5 text-slate-500" />
                          <span className="font-bold text-slate-800 dark:text-slate-200 uppercase">{manufacturer}</span>
                          <Badge variant="outline" className="text-[10px] bg-white dark:bg-slate-900">
                            {list.length} {t("mc_units_suffix")}
                          </Badge>
                        </div>
                      </td>
                    </tr>

                    {list.map((m) => {
                      const edit = cycleEdits[m.id] ?? initialEdit(m);
                      const isSaving = savingIds.has(m.id);
                      const schedule = m.txk_schedule ?? [];

                      // Tahrirlanayotgan bo'lsa — backenddan oldindan ko'rinish; aks holda saqlangan holat
                      const local = edit.dirty ? localCheck(edit, m, locale) : { clear: false, error: null };
                      const pv = edit.dirty ? previews[m.id] : undefined;
                      const error = local.error ?? (pv && "error" in pv ? pv.error : null);
                      const pvLoading = !!pv && "loading" in pv;
                      const view: Machine | null = edit.dirty
                        ? (pv && "machine" in pv ? pv.machine : local.clear ? { ...m, last_txk_hours: null, next_txk_is_forecast: true } : null)
                        : m;
                      const overdue = view ? isOverdue(view) : false;
                      const showDue = !!view && !!view.due_txk_type && (
                        view.due_txk_type !== view.next_txk_type || view.due_txk_hours !== view.next_txk_hours
                      );

                      return (
                        <tr key={m.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition-colors">
                          <td className="py-3 px-3 text-center text-slate-400 font-mono text-[11px]">
                            {rowIndex[m.id]}
                          </td>

                          <td className="py-3 px-3">
                            <Badge className="font-mono bg-slate-900 text-white font-bold text-xs px-2.5 py-0.5 rounded">
                              #{m.garage_number}
                            </Badge>
                          </td>

                          <td className="py-3 px-3 font-bold text-slate-800 dark:text-slate-200">{m.manufacturer}</td>
                          <td className="py-3 px-3 text-slate-600 dark:text-slate-400">{m.model}</td>

                          {/* JORIY MOTO-SOAT */}
                          <td className="py-3 px-3 text-center bg-slate-50 dark:bg-slate-800/40 border-l border-slate-200 dark:border-slate-800 font-mono font-bold text-slate-800 dark:text-slate-200">
                            {fmt(m.moto_hours)} m/ch
                          </td>

                          {/* OXIRGI TXK: MOTO-SOAT (+ ixtiyoriy tur va sana) */}
                          <td className="py-3 px-4 border-l border-amber-200 dark:border-slate-800 bg-amber-50/20 dark:bg-amber-950/15">
                            <div className="flex items-center justify-center gap-1.5">
                              <input
                                type="number"
                                step="any"
                                min="0"
                                value={edit.hours}
                                onChange={(e) => updateEdit(m, { hours: e.target.value })}
                                onFocus={(e) => e.target.select()}
                                placeholder={tr(locale, "Moto-soat", "Моточасы")}
                                className={cn(
                                  "w-28 h-8 text-center font-mono font-bold text-xs rounded-lg border outline-none transition-all",
                                  edit.dirty
                                    ? "bg-amber-50 dark:bg-amber-950 border-amber-400 text-amber-950 dark:text-amber-200 shadow-xs ring-2 ring-amber-200 dark:ring-amber-800"
                                    : "bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white focus:border-amber-500"
                                )}
                              />

                              <Select
                                value={edit.txkType || "auto"}
                                onValueChange={(v) => updateEdit(m, { txkType: v === "auto" ? "" : v })}
                              >
                                <SelectTrigger
                                  title={tr(locale, "TXK turi: avtomatik — hisoblagich nuqtasidan", "Тип ТО: авто — по точке счётчика")}
                                  className={cn(
                                    "h-8 w-36 px-2 text-xs font-bold rounded-lg transition-all",
                                    edit.dirty
                                      ? "bg-amber-50 dark:bg-amber-950 border-amber-400 text-amber-950 dark:text-amber-200"
                                      : "bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white"
                                  )}
                                >
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  <SelectItem value="auto" className="text-xs font-semibold">
                                    {tr(locale, "Tur: avtomatik", "Тип: авто")}
                                  </SelectItem>
                                  {schedule.map((s) => (
                                    <SelectItem key={s.hour} value={s.txk_type} className="text-xs font-semibold">
                                      {s.txk_type}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>

                              <div className="w-36 shrink-0" title={tr(locale, "Oxirgi TXK sanasi (ixtiyoriy)", "Дата последнего ТО (необязательно)")}>
                                <DatePicker
                                  date={isoToDate(edit.date)}
                                  setDate={(d) => updateEdit(m, { date: dateToIso(d) })}
                                  maxDate={new Date()}
                                  placeholder={tr(locale, "Sana", "Дата")}
                                  className={cn(
                                    "h-8 px-2 rounded-lg text-[11px] font-bold transition-all",
                                    edit.dirty
                                      ? "bg-amber-50 dark:bg-amber-950 border-amber-400 text-amber-950 dark:text-amber-200"
                                      : "bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white"
                                  )}
                                />
                              </div>

                              {edit.dirty && (
                                <Button
                                  variant="ghost"
                                  size="icon"
                                  onClick={() => resetCycle(m)}
                                  className="h-7 w-7 text-slate-400 hover:text-slate-600"
                                  title={t("btn_cancel")}
                                >
                                  <XIcon className="size-3.5" />
                                </Button>
                              )}
                            </div>
                            {error && edit.dirty && (
                              <p className="mt-1 text-center text-[10px] font-semibold text-rose-600 dark:text-rose-400 whitespace-normal">
                                {error}
                              </p>
                            )}
                          </td>

                          {/* NATIJA (backend hisobi) */}
                          <td className="py-3 px-4 border-l border-blue-200 dark:border-slate-800 bg-blue-50/20 dark:bg-blue-950/15">
                            {pvLoading ? (
                              <span className="inline-flex items-center gap-1.5 text-slate-400 text-[11px]">
                                <Loader2 className="size-3 animate-spin" /> {tr(locale, "Hisoblanmoqda...", "Расчёт...")}
                              </span>
                            ) : view ? (
                              <div className="flex items-center gap-3">
                                <div className="flex flex-col">
                                  <span className="text-[10px] text-slate-400 font-semibold uppercase">
                                    {tr(locale, "Oxirgi", "Последнее")}
                                  </span>
                                  {isCalibrated(view) ? (
                                    <span className="font-mono font-bold text-indigo-950 dark:text-indigo-200">
                                      {view.last_txk_type}
                                      <span className="text-[10px] text-slate-400 font-normal"> · {fmt(view.last_txk_point)}</span>
                                    </span>
                                  ) : (
                                    <span className="text-[11px] italic text-slate-400">{tr(locale, "kiritilmagan", "не указано")}</span>
                                  )}
                                </div>

                                <ArrowRightIcon className="size-3.5 text-slate-300 dark:text-slate-700 shrink-0" />

                                <div className="flex flex-col items-center gap-0.5">
                                  <span className="text-[10px] text-slate-400 font-semibold uppercase">
                                    {view.next_txk_is_forecast ? tr(locale, "Keyingi (taxmin)", "Следующее (прогноз)") : t("mc_next_txk_lbl")}
                                  </span>
                                  <Badge className={cn(
                                    "text-white font-bold text-[10px] px-1.5 py-0.2 rounded",
                                    overdue ? "bg-rose-600" : view.next_txk_is_forecast ? "bg-slate-500" : "bg-blue-600"
                                  )}>
                                    {view.next_txk_type} ({fmt(view.next_txk_hours)} m/ch)
                                  </Badge>
                                  {showDue && (
                                    <span className="text-[10px] font-bold text-rose-700 dark:text-rose-300">
                                      {tr(locale, "Rejalashtirish", "Планировать")}: {view.due_txk_type} ({fmt(view.due_txk_hours)})
                                    </span>
                                  )}
                                </div>

                                <div className="flex flex-col text-right ml-auto">
                                  <span className="text-[10px] text-slate-400 font-semibold uppercase">
                                    {overdue ? tr(locale, "Kechikkan", "Просрочено") : t("mc_rem_lbl")}
                                  </span>
                                  <span
                                    className={cn(
                                      "font-mono font-bold text-[11px]",
                                      overdue ? "text-rose-600 dark:text-rose-400" : "text-emerald-700 dark:text-emerald-400"
                                    )}
                                  >
                                    {fmt(overdue
                                      ? view.txk_overdue_by ?? 0
                                      : Math.round(((view.next_txk_hours ?? 0) - view.moto_hours) * 10) / 10)} m/ch
                                  </span>
                                </div>
                              </div>
                            ) : (
                              <span className="text-slate-400 italic text-[11px]">
                                {t("mc_cycle_not_entered")}
                              </span>
                            )}
                          </td>

                          {/* AMAL */}
                          <td className="py-3 px-3 text-center border-l border-slate-200 dark:border-slate-800">
                            {edit.dirty ? (
                              <Button
                                size="sm"
                                onClick={() => saveCycle(m)}
                                disabled={isSaving || !!error || pvLoading}
                                className="h-7 px-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-lg shadow-xs text-xs disabled:opacity-50"
                              >
                                {isSaving ? (
                                  <Loader2 className="size-3 animate-spin mr-1" />
                                ) : (
                                  <SaveIcon className="size-3 mr-1" />
                                )}
                                {t("btn_save")}
                              </Button>
                            ) : isCalibrated(m) ? (
                              <span className="text-[11px] text-emerald-700 dark:text-emerald-400 font-bold inline-flex items-center gap-1">
                                <CheckCircle2Icon className="size-3.5" /> {t("mc_st_calibrated")}
                              </span>
                            ) : (
                              <span className="text-[10px] text-slate-400">{t("mc_st_waiting")}</span>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </Fragment>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* 4. IZOH */}
      <div className="flex items-start gap-2 p-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl text-[11px] text-slate-600 dark:text-slate-400 shadow-xs">
        <DatabaseIcon className="size-4 shrink-0 mt-0.5 text-blue-600 dark:text-blue-400" />
        <p>
          <strong className="text-slate-900 dark:text-white">{t("mc_footer_rule_title")}</strong> {t("mc_footer_rule_text")}{" "}
          {tr(
            locale,
            "TXK nuqtalari moto-soat hisoblagichida: 250, 500, 750 ... Turi reglamentdan: nuqtani qoldiqsiz bo'ladigan eng katta bo'lim (masalan 1500 -> TXK-1500, 3000 -> TXK-3000). Kechikib yoki erta qilingan TXK jadvalni surmaydi. Faqat oxirgi TXK moto-soatini kiriting — turi avtomatik aniqlanadi (kerak bo'lsa qo'lda tanlang). Bir nechta TXK o'tkazib yuborilgan bo'lsa, \"Rejalashtirish\" da ular ichidagi eng to'liq TXK ko'rsatiladi. Maydonni tozalab saqlash ma'lumotni o'chiradi.",
            "Точки ТО — по счётчику моточасов: 250, 500, 750 ... Тип — из регламента: наибольший раздел, на который точка делится без остатка (1500 -> ТО-1500, 3000 -> ТО-3000). Опоздание или раннее ТО не сдвигает график. Укажите только моточасы последнего ТО — тип определяется автоматически (при необходимости выберите вручную). Если пропущено несколько ТО, в «Планировать» показано наиболее полное из них. Очистка поля удаляет данные."
          )}
        </p>
      </div>

    </div>
  );
}