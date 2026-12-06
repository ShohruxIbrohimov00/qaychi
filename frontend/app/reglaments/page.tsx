"use client";

import { useEffect, useMemo, useState, useRef } from "react";
import {
  PlusIcon, PencilIcon, Trash2Icon, BookIcon, CheckCircle2Icon,
  SearchIcon, AlertCircleIcon, Loader2, PackageIcon, HistoryIcon,
  AlertTriangleIcon, ArrowRightIcon, WrenchIcon, SaveIcon, XIcon,
  TruckIcon, LayersIcon, BookOpenIcon, RefreshCwIcon, ChevronDownIcon,
  ShieldAlertIcon, GripVerticalIcon, InfoIcon, SparklesIcon,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter,
  DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";

import { cn } from "@/lib/utils";
import { modelKey } from "@/lib/model-key";
import { api } from "@/lib/api";
import { useI18nTheme, DICTIONARY } from "@/lib/i18n-theme";
import { getSession } from "@/services/auth";
import { AiReglamentImport } from "@/components/ai-reglament-import";
import {
  ALLOWED_INTERVALS, isValidInterval, itemRange, capacityOf, numberForPosition,
} from "@/lib/reglament-rules";

/* ═══════════════ MARKAZIY XABAR (alert o'rniga) ═══════════════ */
type NoticeKind = "error" | "warning" | "success" | "info";
interface NoticeState { kind: NoticeKind; title?: string; message: string }
type NotifyFn = (kind: NoticeKind, message: string, title?: string) => void;

/** Backenddan kelgan xatodan o'qiladigan matn chiqaradi (detail satr yoki Pydantic ro'yxati bo'lishi mumkin). */
function extractErrorMessage(e: any): string {
  const detail = e?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => d?.msg || (typeof d === "string" ? d : JSON.stringify(d))).join("\n");
  }
  return e?.message || "";
}

const NOTICE_STYLE: Record<NoticeKind, { ring: string; icon: string; Icon: typeof AlertCircleIcon }> = {
  error:   { ring: "bg-rose-100 dark:bg-rose-500/20",       icon: "text-rose-600 dark:text-rose-400",       Icon: AlertCircleIcon },
  warning: { ring: "bg-amber-100 dark:bg-amber-500/20",     icon: "text-amber-600 dark:text-amber-400",     Icon: AlertTriangleIcon },
  success: { ring: "bg-emerald-100 dark:bg-emerald-500/20", icon: "text-emerald-600 dark:text-emerald-400", Icon: CheckCircle2Icon },
  info:    { ring: "bg-blue-100 dark:bg-blue-500/20",       icon: "text-blue-600 dark:text-blue-400",       Icon: InfoIcon },
};

function NoticeDialog({ notice, onClose, ru }: { notice: NoticeState | null; onClose: () => void; ru: boolean }) {
  if (!notice) return null;
  const s = NOTICE_STYLE[notice.kind];
  const defaultTitle =
    notice.kind === "error" ? (ru ? "Ошибка" : "Xatolik")
    : notice.kind === "warning" ? (ru ? "Внимание" : "Diqqat")
    : notice.kind === "success" ? (ru ? "Готово" : "Tayyor")
    : (ru ? "Информация" : "Ma'lumot");
  return (
    <Dialog open onOpenChange={(o) => { if (!o) onClose(); }}>
      <DialogContent className="max-w-sm rounded-2xl p-6 text-center z-[10000]">
        <div className={cn("w-14 h-14 rounded-full flex items-center justify-center mx-auto mb-4", s.ring, s.icon)}>
          <s.Icon className="size-7" />
        </div>
        <DialogTitle className="text-[16px] font-bold text-slate-900 dark:text-slate-100 mb-2">
          {notice.title || defaultTitle}
        </DialogTitle>
        <DialogDescription className="text-[13px] text-slate-600 dark:text-slate-300 mb-6 leading-relaxed whitespace-pre-line">
          {notice.message}
        </DialogDescription>
        <Button className="w-full h-10 bg-blue-600 hover:bg-blue-700 text-white font-semibold" onClick={onClose} autoFocus>
          {ru ? "Понятно" : "Tushunarli"}
        </Button>
      </DialogContent>
    </Dialog>
  );
}

/* ═══════════════ TYPES ═══════════════ */
type TKey = keyof (typeof DICTIONARY)["uz"];

export type WorkType = "check" | "lubricate" | "replace" | "clean" | "adjust";
export type SectionType = "initial" | "recurring";

export interface PartItem {
  id?: number;
  work_id?: number;
  consumable_id?: number | null;   // katalogdagi qism (Ehtiyot qismlar sahifasi)
  name: string;
  part_number?: string | null;
  quantity: number;
  unit: string;
}

export interface ReglamentWorkHistory {
  id: number;
  work_id: number;
  action: string;
  field_name: string | null;
  old_value: string | null;
  new_value: string | null;
  changed_by_name: string;
  reason: string | null;
  changed_at: string;
}

export interface SafetyMeasureOption {
  id: number;
  code?: string | null;
  title: string;
}

export interface Work {
  id: number;
  section_id: number;
  item_number: string;
  name: string;
  work_type: WorkType;
  unit: string;
  norm_hours: number;
  description?: string | null;
  sort_order: number;
  is_active: boolean;
  parts: PartItem[];
  safety_measure_id?: number | null;
  safety_measure?: SafetyMeasureOption | null;
}

export interface ReglamentSection {
  id: number;
  reglament_id: number;
  txk_type: string;
  hour: number;
  title: string;
  section_type: SectionType;
  sort_order: number;
  works: Work[];
}

export interface Reglament {
  id: number;
  title?: string;
  manufacturer: string;
  model: string;
  version: string;
  cycle_hours: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  sections: ReglamentSection[];
}

export interface ReglamentListItem {
  id: number;
  title?: string;
  manufacturer: string;
  model: string;
  version: string;
  cycle_hours: number;
  is_active: boolean;
  txk_types: string[];
  sections_count: number;
  works_count: number;
}

/** Chap ro'yxat qatori: bitta texnika marka/modeli (backend: GET /api/reglaments/models) */
export interface ModelEntry {
  key: string;
  manufacturer: string;
  model: string;
  machines_count: number;
  garage_numbers: string[];
  has_machines: boolean;
  reglament_id: number | null;
  cycle_hours: number;
  txk_types: string[];
  sections_count: number;
  works_count: number;
}

export interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  location?: string | null;
  moto_hours: number;
  status: string;
  reglament_id?: number | null;
}

export interface ConsumableItem {
  id: number;
  machine_id?: number | null;
  manufacturer?: string | null;
  model?: string | null;
  name: string;
  consumable_type: string;
  brand?: string | null;
  part_number?: string | null;
  unit: string;
  quantity: number;
  interval_hours: number;
}

export interface UniqueModel {
  name: string;
  manufacturer: string;
  model: string;
  count: number;
  machineIds: number[];
}

/* ═══════════════ HELPERS ═══════════════ */
const fmt = (s: string, vars: Record<string, string | number>) =>
  s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? ""));

const WORK_TYPES: Record<
  WorkType,
  { labelKey: TKey; color: string; bg: string; border: string }
> = {
  check: {
    labelKey: "rg_wt_check",
    color: "text-emerald-700 dark:text-emerald-300",
    bg: "bg-emerald-50 dark:bg-emerald-500/10",
    border: "border-emerald-200 dark:border-emerald-500/30",
  },
  lubricate: {
    labelKey: "rg_wt_lubricate",
    color: "text-amber-700 dark:text-amber-300",
    bg: "bg-amber-50 dark:bg-amber-500/10",
    border: "border-amber-200 dark:border-amber-500/30",
  },
  replace: {
    labelKey: "rg_wt_replace",
    color: "text-rose-700 dark:text-rose-300",
    bg: "bg-rose-50 dark:bg-rose-500/10",
    border: "border-rose-200 dark:border-rose-500/30",
  },
  clean: {
    labelKey: "rg_wt_clean",
    color: "text-blue-700 dark:text-blue-300",
    bg: "bg-blue-50 dark:bg-blue-500/10",
    border: "border-blue-200 dark:border-blue-500/30",
  },
  adjust: {
    labelKey: "rg_wt_adjust",
    color: "text-purple-700 dark:text-purple-300",
    bg: "bg-purple-50 dark:bg-purple-500/10",
    border: "border-purple-200 dark:border-purple-500/30",
  },
};

// Davriyliklar ro'yxati endi yagona manbadan (lib/reglament-rules.ts) olinadi
const STANDARD_INTERVALS = ALLOWED_INTERVALS;

const compareSections = (a: ReglamentSection, b: ReglamentSection) => {
  const typeOrder = (type: SectionType) => (type === "recurring" ? 0 : 1);
  const typeDifference = typeOrder(a.section_type) - typeOrder(b.section_type);
  if (typeDifference !== 0) return typeDifference;

  const aIndex = STANDARD_INTERVALS.indexOf(a.hour);
  const bIndex = STANDARD_INTERVALS.indexOf(b.hour);
  const aOrder = aIndex === -1 ? Number.MAX_SAFE_INTEGER : aIndex;
  const bOrder = bIndex === -1 ? Number.MAX_SAFE_INTEGER : bIndex;
  return aOrder - bOrder || a.hour - b.hour || a.sort_order - b.sort_order;
};

/* ═══════════════ PAGE ═══════════════ */
export default function ReglamentsPage() {
  const { t, locale } = useI18nTheme();
  const dateLocale = locale === "ru" ? "ru-RU" : "uz-UZ";

  const [models, setModels] = useState<ModelEntry[]>([]);
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [listFilter, setListFilter] = useState<"all" | "filled" | "empty">("all");
  const [ensuring, setEnsuring] = useState(false);
  const [allConsumables, setAllConsumables] = useState<ConsumableItem[]>([]);
  const [safetyMeasures, setSafetyMeasures] = useState<SafetyMeasureOption[]>([]);

  const [selected, setSelected] = useState<Reglament | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  // AI (Gemini) bilan hujjatdan yuklash — faqat admin va muhandis
  const [aiOpen, setAiOpen] = useState(false);
  const [canUseAi, setCanUseAi] = useState(false);
  useEffect(() => {
    const r = (getSession()?.user?.role || "").toLowerCase();
    setCanUseAi(r === "admin" || r === "engineer");
  }, []);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [search, setSearch] = useState("");
  const [openSections, setOpenSections] = useState<Set<number>>(new Set());

  // O'ng tomondagi asosiy kontentga ref (avtomatik tepaga scroll qilish uchun)
  const rightScrollContainerRef = useRef<HTMLDivElement>(null);

  const toggleSection = (sectionId: number) => {
    setOpenSections((current) => {
      const next = new Set(current);
      if (next.has(sectionId)) next.delete(sectionId);
      else next.add(sectionId);
      return next;
    });
  };

  const [editingSection, setEditingSection] = useState<{ reglamentId: number; section?: ReglamentSection } | null>(null);
  const [editingWork, setEditingWork] = useState<{ sectionId: number; sectionHour: number; work?: Work } | null>(null);

  const [viewingHistory, setViewingHistory] = useState<{ work: Work; history: ReglamentWorkHistory[] } | null>(null);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState<{ title: string; message: string; onConfirm: () => void } | null>(null);

  // Markazdagi xabar oynasi (alert o'rniga)
  const [notice, setNotice] = useState<NoticeState | null>(null);
  const notify: NotifyFn = (kind, message, title) => setNotice({ kind, message, title });
  const showError = (e: any) => notify("error", extractErrorMessage(e) || t("rg_err_prefix"));

  // Sudrab tartiblash holati
  const [dragWork, setDragWork] = useState<{ id: number; sectionId: number } | null>(null);
  const [dropTarget, setDropTarget] = useState<{ id: number; pos: "before" | "after" } | null>(null);
  const [reordering, setReordering] = useState(false);

  // silent=true: ro'yxat fonda yangilanadi (sahifa "yuklanmoqda" holatiga o'tmaydi)
  const loadList = async (silent = false) => {
    try {
      if (!silent) setLoadingList(true);
      const [mData, cData, sData] = await Promise.all([
        api.get<ModelEntry[]>("/api/reglaments/models"),
        api.get<ConsumableItem[]>("/api/consumables"),
        api.get<SafetyMeasureOption[]>("/api/safety-measures?active_only=true"),
      ]);
      const list = mData || [];
      setModels(list);
      setAllConsumables(cData || []);
      setSafetyMeasures(sData || []);

      if (!selectedKey && list.length > 0) {
        const first = list.find((m) => m.reglament_id) || list[0];
        setSelectedKey(first.key);
        setSelectedId(first.reglament_id ?? null);
      }
    } catch (e: any) {
      console.error("Reglamentlarni yuklab bo'lmadi:", e);
      if (!silent) showError(e);
    } finally {
      setLoadingList(false);
    }
  };
  const loadDetail = async (id: number, autoOpen = false, silent = false) => {
    try {
      if (!silent) setLoadingDetail(true);
      const data = await api.get<Reglament>(`/api/reglaments/${id}`);
      setSelected(data);
      if (autoOpen) {
        const first = [...data.sections]
          .sort(compareSections)
          .find((s) => s.works.some((w) => w.is_active));
        setOpenSections(new Set(first ? [first.id] : []));
      }
    } catch (e: any) {
      console.error("Yuklashda xato:", e);
    } finally {
      setLoadingDetail(false);
    }
  };

  useEffect(() => { loadList(); }, []);

  // Yangi reglament tanlanganda tafsilotni yuklash va O'NG TOMONNI AVTOMATIK ENG TEPAGA QAYTARISH
  useEffect(() => { 
    if (selectedId) {
      loadDetail(selectedId, true);
      // Yangi reglament tanlanganda o'ng card ichidagi scroll doim boshidan boshlanadi.
      requestAnimationFrame(() => {
        if (rightScrollContainerRef.current) rightScrollContainerRef.current.scrollTop = 0;
      });
    } 
  }, [selectedId]);

  const L = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  // Tanlangan texnika modeli (chap ro'yxatdagi qator)
  const currentModel = useMemo(
    () => models.find((m) => m.key === selectedKey) || null,
    [models, selectedKey]
  );

  // Shu modelning moy-filtr va materiallari (marka/model kaliti bo'yicha — yozilish farqi muhim emas)
  const availableConsumables = useMemo(() => {
    if (!currentModel) return [];
    const key = currentModel.key;
    const seen = new Set<string>();
    const unique: ConsumableItem[] = [];
    for (const c of allConsumables) {
      if (!c.model || modelKey(c.manufacturer, c.model) !== key) continue;
      const k = `${c.name.trim().toLowerCase()}_${(c.part_number || "").trim().toLowerCase()}`;
      if (!seen.has(k)) {
        seen.add(k);
        unique.push(c);
      }
    }
    return unique;
  }, [allConsumables, currentModel]);

  // Chap ro'yxat: marka bo'yicha guruhlangan modellar (qidiruv va holat filtri bilan)
  const filledCount = useMemo(() => models.filter((m) => m.works_count > 0).length, [models]);
  const brandGroups = useMemo(() => {
    const q = search.trim().toLowerCase();
    const collator = new Intl.Collator(locale === "ru" ? "ru" : "uz", { sensitivity: "base", numeric: true });
    const filtered = models.filter((m) => {
      if (listFilter === "filled" && m.works_count === 0) return false;
      if (listFilter === "empty" && m.works_count > 0) return false;
      if (!q) return true;
      return `${m.manufacturer} ${m.model} ${m.garage_numbers.join(" ")}`.toLowerCase().includes(q);
    });
    const map = new Map<string, ModelEntry[]>();
    for (const m of filtered) {
      const brand = m.manufacturer || "—";
      if (!map.has(brand)) map.set(brand, []);
      map.get(brand)!.push(m);
    }
    return [...map.entries()]
      .map(([brand, list]) => ({ brand, list: list.sort((a, b) => collator.compare(a.model, b.model)) }))
      .sort((a, b) => collator.compare(a.brand, b.brand));
  }, [models, search, listFilter, locale]);

  // TXK jadvali sikli (backend app/services/txk_cycle.py bilan bir xil): eng katta takroriy, 250 ga karrali bo'lim
  const maxCycleHour = useMemo(() => {
    if (!selected) return 0;
    const hours = selected.sections
      .filter((s) => s.section_type === "recurring" && s.hour > 0 && s.hour % 250 === 0)
      .map((s) => s.hour);
    return hours.length ? Math.max(...hours) : 0;
  }, [selected]);

  const sectionGroups = useMemo(() => {
    if (!selected) return [];
    const sorted = [...selected.sections].sort(compareSections);
    return [
      { key: "recurring", label: t("rg_type_recurring"), list: sorted.filter((s) => s.section_type === "recurring") },
      { key: "initial", label: t("rg_type_initial"), list: sorted.filter((s) => s.section_type === "initial") },
    ].filter((g) => g.list.length > 0);
  }, [selected, t]);

  const selectModel = (m: ModelEntry) => {
    setSelectedKey(m.key);
    if (m.reglament_id) {
      setSelectedId(m.reglament_id);
    } else {
      setSelectedId(null);
      setSelected(null);
    }
  };

  /**
   * "Davriylik qo'shish": model uchun reglament hali bo'lmasa, backend uni AVTOMATIK
   * yaratadi (alohida nom yoki "reglament yaratish" bosqichi yo'q), so'ng bo'lim oynasi ochiladi.
   */
  const startAddSection = async () => {
    if (selected) {
      setEditingSection({ reglamentId: selected.id });
      return;
    }
    if (!currentModel) return;
    try {
      setEnsuring(true);
      const r = await api.post<Reglament>("/api/reglaments", {
        manufacturer: currentModel.manufacturer,
        model: currentModel.model,
      });
      setSelected(r);
      setSelectedId(r.id);
      setModels((list) => list.map((m) => (m.key === currentModel.key ? { ...m, reglament_id: r.id } : m)));
      setEditingSection({ reglamentId: r.id });
    } catch (e: any) {
      showError(e);
    } finally {
      setEnsuring(false);
    }
  };

  const handleSaveSection = async (e: React.FormEvent) => {
    e.preventDefault();
    const f = e.currentTarget as any;
    try {
      const hour = Number(f.hour.value);
      if (!isValidInterval(hour)) {
        notify(
          "warning",
          locale === "ru"
            ? `Такого интервала нет. Допустимые: ${ALLOWED_INTERVALS.join(", ")}`
            : `Bunday davriylik mavjud emas. Ruxsat etilganlari: ${ALLOWED_INTERVALS.join(", ")}`
        );
        return;
      }
      const sectionType = f.section_type.value;
      const autoTitle = fmt(
        sectionType === "initial"
          ? DICTIONARY.uz.rg_auto_initial
          : DICTIONARY.uz.rg_auto_recurring,
        { h: hour }
      );

      const payload = {
        txk_type: `TXK-${hour}`,
        hour,
        title: f.title.value || autoTitle,
        section_type: sectionType,
        sort_order: hour,
      };

      if (editingSection?.section) {
        await api.patch(`/api/reglaments/sections/${editingSection.section.id}`, payload);
      } else {
        await api.post(`/api/reglaments/${editingSection?.reglamentId}/sections`, { ...payload, works: [] });
      }

      if (selectedId) await loadDetail(selectedId);
      await loadList(true);
      setEditingSection(null);
    } catch (err: any) {
      showError(err);
    }
  };

  const handleDeleteSection = (sectionId: number, sectionTitle: string) => {
    setDeleteConfirm({
      title: t("rg_del_section_title"),
      message: fmt(t("rg_del_section_msg"), { title: sectionTitle }),
      onConfirm: async () => {
        try {
          await api.delete(`/api/reglaments/sections/${sectionId}`);
          if (selectedId) await loadDetail(selectedId);
          await loadList(true);
          setDeleteConfirm(null);
        } catch (err: any) {
          showError(err);
        }
      },
    });
  };

  const handleSaveWork = async (sectionId: number, data: any) => {
    try {
      // Punkt raqamini backend o'zi beradi ("auto" faqat yangi ish uchun majburiy maydonni to'ldirish uchun)
      const payload = {
        ...(data.id ? {} : { item_number: "auto" }),
        name: data.name,
        work_type: data.work_type,
        unit: "soat",
        norm_hours: data.norm_hours,
        description: data.description || null,
        safety_measure_id: data.safety_measure_id || null,
        change_reason: data.change_reason || undefined,
        parts: data.parts || [],
      };

      if (data.id) await api.patch(`/api/reglaments/works/${data.id}`, payload);
      else await api.post(`/api/reglaments/sections/${sectionId}/works`, payload);

      if (selected) await loadDetail(selected.id);
      await loadList(true);
      setEditingWork(null);
    } catch (e: any) {
      showError(e);
    }
  };

  const handleDeleteWork = (workId: number, workName: string) => {
    setDeleteConfirm({
      title: locale === "ru" ? "Удалить работу?" : "Ishni o'chirish",
      message: fmt(t("rg_del_work_confirm"), { name: workName }),
      onConfirm: async () => {
        try {
          await api.delete(`/api/reglaments/works/${workId}`);
          setDeleteConfirm(null);
          // Backend qolgan ishlarni bo'shliqsiz qayta raqamlaydi
          if (selected) await loadDetail(selected.id, false, true);
          await loadList(true);
        } catch (e: any) {
          setDeleteConfirm(null);
          showError(e);
        }
      },
    });
  };

  /** Ishni sudrab boshqa o'ringa qo'yish: raqamlar bo'lim diapazoni bo'yicha avtomatik qayta beriladi */
  const handleReorder = async (sectionId: number, orderedIds: number[]) => {
    if (!selected) return;
    const section = selected.sections.find((s) => s.id === sectionId);
    if (!section || reordering) return;

    // Optimistik yangilash: jadval darhol yangi tartib va raqamlarni ko'rsatadi
    const byId = new Map(section.works.map((w) => [w.id, w]));
    const reorderedActive = orderedIds
      .map((id, idx) => {
        const w = byId.get(id)!;
        const num = numberForPosition(section.hour, idx);
        return { ...w, item_number: String(num), sort_order: num };
      });
    const inactive = section.works.filter((w) => !w.is_active);
    setSelected({
      ...selected,
      sections: selected.sections.map((s) =>
        s.id === sectionId ? { ...s, works: [...reorderedActive, ...inactive] } : s
      ),
    });

    try {
      setReordering(true);
      await api.put(`/api/reglaments/sections/${sectionId}/reorder`, { work_ids: orderedIds });
      await loadDetail(selected.id, false, true);
    } catch (e: any) {
      showError(e);
      await loadDetail(selected.id, false, true); // serverdagi haqiqiy holatga qaytish
    } finally {
      setReordering(false);
    }
  };

  const clearDrag = () => {
    setDragWork(null);
    setDropTarget(null);
  };

  const handleDropOnWork = (section: ReglamentSection, sortedActive: Work[]) => {
    if (!dragWork || !dropTarget || dragWork.sectionId !== section.id) return clearDrag();
    const ids = sortedActive.map((w) => w.id).filter((id) => id !== dragWork.id);
    const targetIdx = ids.indexOf(dropTarget.id);
    if (targetIdx === -1) return clearDrag();
    ids.splice(dropTarget.pos === "before" ? targetIdx : targetIdx + 1, 0, dragWork.id);
    clearDrag();

    const unchanged = ids.every((id, i) => id === sortedActive[i].id);
    if (!unchanged) handleReorder(section.id, ids);
  };

  const loadWorkHistory = async (work: Work) => {
    try {
      setLoadingHistory(true);
      const data = await api.get<ReglamentWorkHistory[]>(`/api/reglaments/works/${work.id}/history`);
      setViewingHistory({ work, history: data || [] });
    } catch (e: any) {
      notify("error", t("rg_err_history"));
    } finally {
      setLoadingHistory(false);
    }
  };

  const unitLabel = (unit: string) => (unit === "soat" ? t("in_hours") : unit);

  /* ═══════════════ BITTA DAVRIYLIK BO'LIMI ═══════════════ */
  const renderSection = (section: ReglamentSection, reglamentId: number) => {
    const isOpen = openSections.has(section.id);
    const activeWorks = section.works.filter((w) => w.is_active);
    const isEmpty = activeWorks.length === 0;
    const totalNormHours = activeWorks.reduce((sum, w) => sum + (Number(w.norm_hours) || 0), 0);
    const formattedHours = Number(totalNormHours.toFixed(2));

    // Davriylik sig'imi va tartiblangan faol ishlar (raqam = o'rin, avtomatik)
    const sectionCapacity = capacityOf(section.hour);
    const sectionRange = itemRange(section.hour);
    const isFull = sectionCapacity > 0 && activeWorks.length >= sectionCapacity;
    const sortedWorks = [...activeWorks].sort((a, b) => a.sort_order - b.sort_order || a.id - b.id);
    const canDrag = sortedWorks.length > 1 && !reordering;

    // Tashlash joyini ko'rsatuvchi chiziq
    const dropLine = (id: number) => {
      if (!dropTarget || dropTarget.id !== id || !dragWork || dragWork.id === id) return "";
      return dropTarget.pos === "before"
        ? "shadow-[inset_0_3px_0_0_#2563eb]"
        : "shadow-[inset_0_-3px_0_0_#2563eb]";
    };

    return (
      <div
        key={section.id}
        className={cn(
          "border border-slate-200 dark:border-slate-800 rounded-xl bg-white dark:bg-slate-900 shadow-sm overflow-hidden flex flex-col transition-opacity",
          isEmpty && !isOpen && "opacity-70 hover:opacity-100"
        )}
      >
        <div
          role="button"
          tabIndex={0}
          aria-expanded={isOpen}
          onClick={() => toggleSection(section.id)}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              toggleSection(section.id);
            }
          }}
          className="flex items-center justify-between gap-3 px-5 py-4 bg-slate-50/80 dark:bg-slate-800/50 hover:bg-slate-100/80 dark:hover:bg-slate-800 cursor-pointer select-none transition-colors outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-inset"
        >
          <div className="flex items-center gap-3 min-w-0">
            <div
              className={cn(
                "w-14 h-12 rounded-xl flex flex-col items-center justify-center font-mono font-bold shrink-0 shadow-sm border",
                section.section_type === "initial"
                  ? "bg-amber-100 dark:bg-amber-500/20 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-500/30"
                  : "bg-slate-900 dark:bg-slate-700 text-white border-slate-900 dark:border-slate-600"
              )}
            >
              <span className="text-[9px] uppercase tracking-wide opacity-90 leading-none">
                {section.section_type === "initial" ? t("rg_type_initial") : t("rg_type_recurring")}
              </span>
              <span className="text-[16px] leading-none mt-1">{section.hour}</span>
            </div>
            <div className="min-w-0">
              <div className="font-bold text-slate-900 dark:text-slate-100 text-[15px] truncate">{section.title}</div>
              <div className="flex items-center gap-2 mt-1 flex-wrap">
                <Badge variant="outline" className="text-[10px] font-mono font-bold bg-white dark:bg-slate-900 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-500/30 px-2">
                  {section.txk_type}
                </Badge>
                <span className={cn("text-[11px] font-medium", isEmpty ? "text-slate-400 dark:text-slate-500" : "text-slate-600 dark:text-slate-300")}>
                  {fmt(t("rg_items_badge"), { n: activeWorks.length })}
                  {sectionCapacity > 0 && (
                    <span className={cn("ml-1 font-mono", isFull ? "text-rose-500" : "text-slate-400 dark:text-slate-500")}>
                      ({activeWorks.length}/{sectionCapacity})
                    </span>
                  )}
                </span>
                {sectionRange && (
                  <span className="text-[11px] font-mono text-slate-400 dark:text-slate-500">
                    №{sectionRange[0]}–{sectionRange[1]}
                  </span>
                )}
                {!isEmpty && (
                  <span className="inline-flex items-center font-mono font-bold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-500/30 text-[11px]">
                    {fmt(t("rg_section_total"), { h: formattedHours })}
                  </span>
                )}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-1 shrink-0" onClick={(e) => e.stopPropagation()}>
            <Button
              variant="ghost"
              size="icon"
              title={t("rg_tip_edit")}
              className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-500/10"
              onClick={() => setEditingSection({ reglamentId, section })}
            >
              <PencilIcon className="size-3.5" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              title={t("rg_tip_delete")}
              className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10"
              onClick={() => handleDeleteSection(section.id, section.title)}
            >
              <Trash2Icon className="size-3.5" />
            </Button>
            <ChevronDownIcon
              className={cn(
                "size-5 ml-1 text-slate-500 dark:text-slate-400 transition-transform duration-200",
                isOpen ? "rotate-180" : "rotate-0"
              )}
            />
          </div>
        </div>

        {isOpen && (
          <div className="border-t border-slate-100 dark:border-slate-800">
            <div className="flex items-center justify-between gap-3 px-5 py-2.5 bg-white dark:bg-slate-900 border-b border-slate-100 dark:border-slate-800">
              <span className="text-[12px] text-slate-500 dark:text-slate-400 flex items-center gap-2 min-w-0">
                <span className="shrink-0">{fmt(t("rg_items_badge"), { n: activeWorks.length })}</span>
                {sortedWorks.length > 1 && (
                  <span className="hidden sm:inline-flex items-center gap-1 text-[11px] text-slate-400 dark:text-slate-500 truncate">
                    <GripVerticalIcon className="size-3 shrink-0" />
                    {locale === "ru"
                      ? "Перетащите строку, чтобы изменить порядок — номера обновятся автоматически"
                      : "Qatorni ushlab sudrang — tartib o'zgaradi, raqamlar avtomatik yangilanadi"}
                  </span>
                )}
              </span>
              <Button
                variant="outline"
                disabled={isFull}
                title={isFull ? (locale === "ru" ? "В этом интервале нет свободных мест" : "Bu davriylikda joy qolmagan") : undefined}
                onClick={() => setEditingWork({ sectionId: section.id, sectionHour: section.hour })}
                className="h-8 text-[12px] text-blue-600 dark:text-blue-300 border-blue-200 dark:border-blue-500/30 hover:bg-blue-50 dark:hover:bg-blue-500/10 bg-white dark:bg-slate-900 shadow-sm shrink-0"
              >
                <PlusIcon className="size-3.5 mr-1.5" /> {t("rg_btn_add_work")}
              </Button>
            </div>

            {activeWorks.length === 0 ? (
              <div className="text-center py-10 text-slate-400 dark:text-slate-500 text-[13px]">
                {t("rg_no_works")}
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse whitespace-nowrap">
                  <thead className="bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                    <tr>
                      <th className="py-3 pl-3 pr-0 w-8" aria-label="drag" />
                      <th className="py-3 px-5 w-24">{t("rg_col_item_no")}</th>
                      <th className="py-3 px-5 min-w-[280px]">{t("rg_col_work_safety")}</th>
                      <th className="py-3 px-5 w-32 text-center">{t("rg_col_work_type")}</th>
                      <th className="py-3 px-5 w-32 text-center">{t("col_norm_hours")}</th>
                      <th className="py-3 px-5 min-w-[220px]">{t("rg_col_parts")}</th>
                      <th className="py-3 px-5 w-28 text-right">{t("col_actions")}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
                    {sortedWorks
                      .map((w) => {
                        const meta = WORK_TYPES[w.work_type] || WORK_TYPES.check;
                        const line = dropLine(w.id);
                        const isDragged = dragWork?.id === w.id;
                        return (
                          <tr
                            key={w.id}
                            onDragOver={(e) => {
                              if (!dragWork || dragWork.sectionId !== section.id) return;
                              e.preventDefault();
                              e.dataTransfer.dropEffect = "move";
                              const rect = e.currentTarget.getBoundingClientRect();
                              const pos = e.clientY < rect.top + rect.height / 2 ? "before" : "after";
                              if (dropTarget?.id !== w.id || dropTarget.pos !== pos) setDropTarget({ id: w.id, pos });
                            }}
                            onDrop={(e) => {
                              e.preventDefault();
                              handleDropOnWork(section, sortedWorks);
                            }}
                            className={cn(
                              "hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group",
                              isDragged && "opacity-40"
                            )}
                          >
                            <td className={cn("py-3.5 pl-3 pr-0 w-8", line)}>
                              <div
                                draggable={canDrag}
                                title={canDrag ? (locale === "ru" ? "Перетащить" : "Sudrab surish") : undefined}
                                onDragStart={(e) => {
                                  const row = (e.currentTarget as HTMLElement).closest("tr");
                                  if (row) e.dataTransfer.setDragImage(row, 24, 20);
                                  e.dataTransfer.effectAllowed = "move";
                                  e.dataTransfer.setData("text/plain", String(w.id));
                                  setDragWork({ id: w.id, sectionId: section.id });
                                }}
                                onDragEnd={clearDrag}
                                className={cn(
                                  "flex items-center justify-center h-8 w-6 rounded text-slate-300 dark:text-slate-600",
                                  canDrag
                                    ? "cursor-grab active:cursor-grabbing hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-500/10"
                                    : "opacity-40"
                                )}
                              >
                                <GripVerticalIcon className="size-4" />
                              </div>
                            </td>
                            <td className={cn("py-3.5 px-5", line)}>
                              <Badge className="font-mono bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 border border-slate-200 dark:border-slate-700 text-[12px] px-2 py-0.5 shadow-sm">
                                {w.item_number}
                              </Badge>
                            </td>
                            <td className={cn("py-3.5 px-5", line)}>
                              <div className="font-bold text-slate-900 dark:text-slate-100 whitespace-normal leading-snug">{w.name}</div>
                              {w.safety_measure && (
                                <div className="flex items-center gap-1.5 mt-1.5">
                                  <Badge variant="outline" className="text-[10px] bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-500/30 font-bold px-1.5 py-0 flex items-center gap-1 max-w-sm truncate">
                                    <ShieldAlertIcon className="size-3 text-rose-600 dark:text-rose-400 shrink-0" />
                                    {w.safety_measure.code ? `${w.safety_measure.code}: ` : ""}
                                    <span className="truncate">{w.safety_measure.title}</span>
                                  </Badge>
                                </div>
                              )}
                            </td>
                            <td className={cn("py-3.5 px-5 text-center", line)}>
                              <Badge variant="outline" className={cn("text-[11px] font-semibold border px-2 py-0.5", meta.bg, meta.color, meta.border)}>
                                {t(meta.labelKey)}
                              </Badge>
                            </td>
                            <td className={cn("py-3.5 px-5 text-center", line)}>
                              <span className="inline-flex items-center font-mono font-bold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-500/10 px-2.5 py-1 rounded border border-emerald-200 dark:border-emerald-500/30 text-[12px]">
                                {w.norm_hours}{" "}
                                <span className="font-normal text-emerald-600 dark:text-emerald-400 ml-1 text-[10px]">{unitLabel(w.unit)}</span>
                              </span>
                            </td>
                            <td className={cn("py-3.5 px-5", line)}>
                              {w.parts && w.parts.length > 0 ? (
                                <div className="flex flex-wrap gap-1.5">
                                  {w.parts.map((p, idx) => (
                                    <span key={idx} className="text-[11px] bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 px-2 py-1 rounded border border-slate-200 dark:border-slate-700 font-medium truncate max-w-[220px] flex items-center gap-1.5 shadow-xs">
                                      <PackageIcon className="size-3 text-slate-400 shrink-0" />
                                      <span className="truncate">{p.name}</span>
                                      <span className="font-mono text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-500/10 px-1 rounded border border-blue-100 dark:border-blue-500/30 shrink-0 font-bold">
                                        {p.quantity} {p.unit}
                                      </span>
                                    </span>
                                  ))}
                                </div>
                              ) : (
                                <span className="text-[11px] text-slate-400 dark:text-slate-500 italic">{t("rg_no_material")}</span>
                              )}
                            </td>
                            <td className={cn("py-3.5 px-5 text-right", line)}>
                              <div className="flex items-center justify-end gap-1 opacity-60 group-hover:opacity-100 focus-within:opacity-100 transition-opacity">
                                <Button variant="ghost" size="icon" onClick={() => loadWorkHistory(w)} className="h-8 w-8 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 dark:hover:bg-indigo-500/10" title={t("rg_tip_history")}>
                                  <HistoryIcon className="size-4" />
                                </Button>
                                <Button variant="ghost" size="icon" onClick={() => setEditingWork({ sectionId: section.id, sectionHour: section.hour, work: w })} className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-500/10" title={t("rg_tip_edit")}>
                                  <PencilIcon className="size-4" />
                                </Button>
                                <Button variant="ghost" size="icon" onClick={() => handleDeleteWork(w.id, w.name)} className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10" title={t("rg_tip_delete")}>
                                  <Trash2Icon className="size-4" />
                                </Button>
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    );
  };

  if (loadingList && models.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-[70vh] gap-3">
        <Loader2 className="size-8 animate-spin text-blue-600" />
        <span className="text-[13px] font-semibold text-slate-500 dark:text-slate-400">{t("rg_loading")}</span>
      </div>
    );
  }

  return (
    /*
      Desktopda sahifa viewport ichida qoladi.
      Scroll faqat chap ro'yxat va o'ng kontent ichida ishlaydi.
      175px — ilova headeri, footer/padding va sahifa oralig'i uchun ajratilgan joy.
    */
    <div className="w-full h-auto min-h-0 lg:h-[calc(100dvh-158px)] xl:h-[calc(100dvh-174px)] lg:min-h-[420px] flex flex-col lg:flex-row items-stretch gap-3 lg:gap-4 text-[13px] overflow-visible lg:overflow-hidden">
      {/* CHAP PANEL: texnika modellari (har bir marka/model — bitta reglament, avtomatik) */}
      <aside className="w-full lg:w-[300px] xl:w-[320px] shrink-0 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-sm flex flex-col h-[300px] lg:h-full min-h-0 overflow-hidden">
        <div className="p-3.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 space-y-2.5 shrink-0">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-slate-900 dark:text-slate-100 text-[13px] flex items-center gap-2">
              <TruckIcon className="size-4 text-blue-600 dark:text-blue-400" /> {L("Texnika modellari", "Модели техники")}
            </h2>
            <Badge variant="outline" className="text-[10px] font-mono bg-white dark:bg-slate-900 dark:text-slate-200 dark:border-slate-700">
              {filledCount}/{models.length}
            </Badge>
          </div>
          <div className="relative">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={L("Marka, model yoki garaj raqami...", "Марка, модель или гаражный номер...")}
              className="pl-9 h-9 text-[12px] bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700"
            />
          </div>
          <div className="grid grid-cols-3 gap-1 p-0.5 rounded-lg bg-slate-100 dark:bg-slate-800">
            {([
              ["all", L("Hammasi", "Все")],
              ["filled", L("Kiritilgan", "Заполнено")],
              ["empty", L("Bo'sh", "Пусто")],
            ] as const).map(([val, label]) => (
              <button
                key={val}
                type="button"
                onClick={() => setListFilter(val)}
                className={cn(
                  "h-7 rounded-md text-[11px] font-semibold transition-colors",
                  listFilter === val
                    ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 shadow-sm"
                    : "text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200"
                )}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <div className="flex-1 min-h-0 overflow-y-auto overscroll-contain [scrollbar-gutter:stable]">
          {brandGroups.length === 0 ? (
            <div className="p-8 text-center text-slate-400 dark:text-slate-500 text-[12px]">{t("rg_none_found")}</div>
          ) : brandGroups.map((group) => (
            <div key={group.brand}>
              <div className="sticky top-0 z-10 px-3 py-1.5 bg-slate-50/95 dark:bg-slate-800/95 backdrop-blur border-y border-slate-100 dark:border-slate-800 flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">{group.brand}</span>
                <span className="text-[10px] font-mono text-slate-400">{group.list.length}</span>
              </div>
              <div className="p-1.5 space-y-1">
                {group.list.map((m) => {
                  const active = m.key === selectedKey;
                  const filled = m.works_count > 0;
                  return (
                    <button
                      key={m.key}
                      type="button"
                      onClick={() => selectModel(m)}
                      className={cn(
                        "w-full text-left rounded-lg border px-2.5 py-2 flex items-center gap-2.5 transition-colors",
                        active
                          ? "border-blue-300 dark:border-blue-500/50 bg-blue-50/70 dark:bg-blue-500/10"
                          : "border-transparent hover:bg-slate-50 dark:hover:bg-slate-800/60"
                      )}
                    >
                      <div className={cn(
                        "size-8 rounded-md flex items-center justify-center shrink-0",
                        active ? "bg-blue-100 dark:bg-blue-500/20 text-blue-700 dark:text-blue-300" : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-300"
                      )}>
                        <TruckIcon className="size-4" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className={cn("font-semibold text-[12px] leading-snug truncate", active ? "text-blue-900 dark:text-blue-200" : "text-slate-900 dark:text-slate-100")}>
                          {m.model}
                        </div>
                        <div className="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5 truncate">
                          {m.has_machines
                            ? L(`${m.machines_count} ta texnika`, `${m.machines_count} ед. техники`)
                            : L("Parkda texnikasi yo'q", "Нет техники в парке")}
                          {filled ? ` · ${m.works_count} ${L("ta ish", "работ")}` : ""}
                        </div>
                      </div>
                      {filled ? (
                        <CheckCircle2Icon className="size-4 shrink-0 text-emerald-500" />
                      ) : (
                        <Badge variant="outline" className="text-[9px] shrink-0 border-amber-200 text-amber-700 dark:border-amber-500/30 dark:text-amber-300">
                          {L("Bo'sh", "Пусто")}
                        </Badge>
                      )}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </aside>

      {/* O'NG PANEL: pasport + davriyliklar bitta umumiy card ichida */}
      <section className="flex-1 min-w-0 min-h-[420px] lg:min-h-0 lg:h-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-sm flex flex-col overflow-hidden">
        <div
          ref={rightScrollContainerRef}
          className="flex-1 min-h-0 overflow-y-auto overflow-x-hidden overscroll-contain [scrollbar-gutter:stable]"
        >
          {!selected ? (
            <div className="p-12 flex flex-col items-center justify-center text-center space-y-3 min-h-[360px] h-full">
              <div className="w-14 h-14 bg-slate-50 dark:bg-slate-800 rounded-full flex items-center justify-center mb-1 border border-slate-100 dark:border-slate-700">
                <BookOpenIcon className="size-7 text-slate-300 dark:text-slate-600" />
              </div>
              {currentModel ? (
                <>
                  <h3 className="text-[15px] font-bold text-slate-800 dark:text-slate-100">
                    {currentModel.manufacturer} {currentModel.model}
                  </h3>
                  {currentModel.garage_numbers.length > 0 && (
                    <p className="text-[11px] text-slate-500 dark:text-slate-400 max-w-md">
                      {L("Garaj raqamlari", "Гаражные номера")}: {currentModel.garage_numbers.join(", ")}
                    </p>
                  )}
                  <p className="text-[12px] text-slate-500 dark:text-slate-400 max-w-sm">
                    {L(
                      "Bu model uchun TXK davriyliklari hali kiritilmagan. Birinchi davriylikni qo'shing — reglament shu modelga avtomatik biriktiriladi.",
                      "Для этой модели интервалы ТО ещё не заполнены. Добавьте первый интервал — регламент автоматически привяжется к модели."
                    )}
                  </p>
                  <div className="flex items-center gap-2 flex-wrap justify-center">
                    <Button onClick={startAddSection} disabled={ensuring} className="bg-blue-600 hover:bg-blue-700 text-white h-9 px-4 text-[12px] font-semibold">
                      {ensuring ? <Loader2 className="size-3.5 mr-1.5 animate-spin" /> : <PlusIcon className="size-3.5 mr-1.5" />}
                      {t("rg_btn_add_section")}
                    </Button>
                    {canUseAi && (
                      <Button onClick={() => setAiOpen(true)} variant="outline" className="h-9 px-4 text-[12px] font-semibold border-violet-300 dark:border-violet-700 text-violet-700 dark:text-violet-300 hover:bg-violet-50 dark:hover:bg-violet-950/40">
                        <SparklesIcon className="size-3.5 mr-1.5" /> {L("Hujjatdan AI bilan yuklash", "Загрузить из документа (ИИ)")}
                      </Button>
                    )}
                  </div>
                </>
              ) : (
                <>
                  <h3 className="text-[14px] font-bold text-slate-800 dark:text-slate-100">{t("rg_not_selected_title")}</h3>
                  <p className="text-[12px] text-slate-500 dark:text-slate-400 max-w-sm">{t("rg_not_selected_sub")}</p>
                </>
              )}
            </div>
          ) : loadingDetail ? (
            <div className="flex items-center justify-center min-h-[360px]">
              <Loader2 className="size-7 animate-spin text-blue-600" />
            </div>
          ) : (
            <div className="min-w-0">
              {/* Reglament pasporti — umumiy cardning ixcham header qismi */}
              <div className="p-4 sm:p-5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/20">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-11 h-11 rounded-lg bg-slate-900 dark:bg-slate-700 text-white flex items-center justify-center shrink-0">
                      <BookOpenIcon className="size-5" />
                    </div>
                    <div className="min-w-0">
                      <h1 className="text-[15px] sm:text-[16px] font-bold text-slate-900 dark:text-slate-100 leading-tight break-words mb-1">
                        {selected.manufacturer} {selected.model}
                      </h1>
                      <div className="flex items-center gap-x-2 gap-y-1 flex-wrap text-[11px] text-slate-500 dark:text-slate-400">
                        <span>{t("rg_total_lbl")} <strong className="font-semibold text-slate-700 dark:text-slate-200">{fmt(t("rg_sections_summary"), {
                          s: selected.sections.length,
                          w: selected.sections.reduce((a, b) => a + b.works.length, 0),
                        })}</strong></span>
                        {maxCycleHour > 0 && (
                          <Badge className="bg-indigo-50 dark:bg-indigo-500/10 text-indigo-700 dark:text-indigo-300 border-indigo-200 dark:border-indigo-500/30 font-semibold text-[10px]">
                            <RefreshCwIcon className="size-3 mr-1" /> {fmt(t("rg_cycle_repeats"), { h: maxCycleHour })}
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {canUseAi && (
                      <Button onClick={() => setAiOpen(true)} variant="outline" className="h-9 px-3 text-[12px] font-semibold border-violet-300 dark:border-violet-700 text-violet-700 dark:text-violet-300 hover:bg-violet-50 dark:hover:bg-violet-950/40" title={L("Reglament hujjatini (PDF, rasm, Word, Excel) AI bilan tahlil qilib qo'shish", "Добавить из документа регламента (PDF, фото, Word, Excel) с помощью ИИ")}>
                        <SparklesIcon className="size-3.5 mr-1.5" /> {L("AI bilan yuklash", "Загрузить (ИИ)")}
                      </Button>
                    )}
                    <Button onClick={startAddSection} className="bg-blue-600 hover:bg-blue-700 text-white h-9 px-3 shadow-sm text-[12px] font-semibold">
                      <PlusIcon className="size-3.5 mr-1.5" /> {t("rg_btn_add_section")}
                    </Button>
                  </div>
                </div>
              </div>

              {/* TXK davriyliklari shu card ichida davom etadi */}
              <div className="p-3 sm:p-4">
                {selected.sections.length === 0 ? (
                  <div className="p-10 text-center border border-dashed border-slate-300 dark:border-slate-700 rounded-lg space-y-3">
                    <LayersIcon className="size-8 text-slate-300 dark:text-slate-600 mx-auto" />
                    <h3 className="text-[13px] font-bold text-slate-800 dark:text-slate-100">{t("rg_no_sections_title")}</h3>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400">{t("rg_no_sections_sub")}</p>
                    <Button onClick={() => setEditingSection({ reglamentId: selected.id })} variant="outline" className="text-[12px] text-blue-600 dark:text-blue-300 border-blue-200 dark:border-blue-500/30 h-9 mt-1">
                      <PlusIcon className="size-3.5 mr-2" /> {t("rg_btn_add_section_short")}
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-5 pb-2">
                    {sectionGroups.map((group) => (
                      <div key={group.key} className="space-y-2.5">
                        <div className="flex items-center gap-2 px-1">
                          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">{group.label}</span>
                          <span className="text-[10px] font-mono font-bold text-slate-400 dark:text-slate-500 bg-slate-100 dark:bg-slate-800 px-1.5 rounded">{group.list.length}</span>
                          <div className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
                        </div>
                        {group.list.map((section) => renderSection(section, selected.id))}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </section>

      {/* ═══════════════ MODALLAR ═══════════════ */}

      {editingSection && (
        <Dialog open onOpenChange={() => setEditingSection(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6">
            <form onSubmit={handleSaveSection}>
              <DialogHeader className="mb-5">
                <DialogTitle className="text-[16px] font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                  <LayersIcon className="size-5 text-blue-600 dark:text-blue-400" />
                  {editingSection.section ? t("rg_section_edit_title") : t("rg_section_add_title")}
                </DialogTitle>
              </DialogHeader>

              <div className="space-y-4 py-2">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label className="text-[12px] text-slate-500 dark:text-slate-400 mb-1.5 block">{t("rg_apply_type_lbl")}</Label>
                    <Select name="section_type" defaultValue={editingSection.section?.section_type || "recurring"}>
                      <SelectTrigger className="h-10 text-[13px]"><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="initial">{t("rg_type_initial")}</SelectItem>
                        <SelectItem value="recurring">{t("rg_type_recurring")}</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label className="text-[12px] text-slate-500 dark:text-slate-400 mb-1.5 block">{t("rg_interval_lbl")}</Label>
                    <IntervalInput
                      defaultValue={editingSection.section?.hour}
                      ru={locale === "ru"}
                    />
                  </div>
                </div>
                <div>
                  <Label className="text-[12px] text-slate-500 dark:text-slate-400 mb-1.5 block">{t("rg_section_name_lbl")}</Label>
                  <Input name="title" defaultValue={editingSection.section?.title || ""} placeholder={t("rg_section_name_ph")} className="h-10 text-[14px]" />
                  <p className="text-[11px] text-slate-400 dark:text-slate-500 mt-1">{t("rg_section_name_hint")}</p>
                </div>
              </div>

              <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800">
                <Button type="button" variant="outline" onClick={() => setEditingSection(null)}>{t("btn_cancel")}</Button>
                <Button type="submit" className="bg-blue-600 hover:bg-blue-700 text-white font-semibold min-w-[120px]">
                  <SaveIcon className="size-4 mr-1.5" /> {t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {editingWork && (
        <WorkEditModal
          initial={editingWork.work}
          sectionHour={editingWork.sectionHour}
          activeCount={
            (selected?.sections.find((s) => s.id === editingWork.sectionId)?.works ?? [])
              .filter((w) => w.is_active).length
          }
          availableConsumables={availableConsumables}
          safetyMeasures={safetyMeasures}
          onNotify={notify}
          onClose={() => setEditingWork(null)}
          onSave={(data: any) => handleSaveWork(editingWork.sectionId, data)}
        />
      )}

      {viewingHistory && (
        <Dialog open onOpenChange={() => setViewingHistory(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6">
            <DialogHeader className="mb-2">
              <DialogTitle className="text-[15px] font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <HistoryIcon className="size-5 text-blue-600 dark:text-blue-400" />
                {t("rg_history_title")}
              </DialogTitle>
              <DialogDescription className="text-[13px] text-slate-500 dark:text-slate-400 pt-1">
                <strong className="text-slate-800 dark:text-slate-200">
                  {fmt(t("rg_history_item"), { n: viewingHistory.work.item_number })}
                </strong>{" "}
                {viewingHistory.work.name}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-3 py-3 max-h-80 overflow-y-auto pr-2">
              {loadingHistory ? (
                <div className="flex justify-center py-8"><Loader2 className="size-6 animate-spin text-blue-600" /></div>
              ) : viewingHistory.history.length === 0 ? (
                <div className="p-8 text-center text-slate-400 dark:text-slate-500 border border-dashed border-slate-200 dark:border-slate-700 rounded-xl text-[13px]">
                  {t("rg_history_empty")}
                </div>
              ) : (
                viewingHistory.history.map((log) => (
                  <div key={log.id} className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/60 space-y-2">
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="font-bold text-slate-800 dark:text-slate-100 flex items-center gap-1.5">
                        <div className="size-5 rounded-full bg-blue-100 dark:bg-blue-500/20 text-blue-700 dark:text-blue-300 flex items-center justify-center text-[10px] font-bold border border-blue-200 dark:border-blue-500/30">
                          {log.changed_by_name.charAt(0).toUpperCase()}
                        </div>
                        {log.changed_by_name}
                      </span>
                      <span className="text-slate-400 dark:text-slate-400 font-mono bg-white dark:bg-slate-900 px-1.5 py-0.5 rounded border border-slate-100 dark:border-slate-700">
                        {new Date(log.changed_at).toLocaleString(dateLocale, { dateStyle: "short", timeStyle: "short" })}
                      </span>
                    </div>
                    {log.field_name && (
                      <div className="flex items-center gap-2 font-mono text-[12px] bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 shadow-sm">
                        <span className="text-slate-500 dark:text-slate-400">{log.field_name}:</span>
                        <span className="line-through text-rose-600 dark:text-rose-400 font-bold decoration-2 opacity-80">{log.old_value ?? "-"}</span>
                        <ArrowRightIcon className="size-3.5 text-slate-400 mx-1" />
                        <span className="text-emerald-700 dark:text-emerald-300 font-black">{log.new_value}</span>
                      </div>
                    )}
                    {log.reason && (
                      <p className="text-[12px] text-slate-600 dark:text-slate-300 bg-amber-50 dark:bg-amber-500/10 p-2.5 rounded-lg border border-amber-100 dark:border-amber-500/30 leading-snug">
                        <strong className="text-amber-900 dark:text-amber-300 block mb-0.5">{t("rg_history_reason")}</strong> {log.reason}
                      </p>
                    )}
                  </div>
                ))
              )}
            </div>
          </DialogContent>
        </Dialog>
      )}

      {aiOpen && (selected || currentModel) && (
        <AiReglamentImport
          open={aiOpen}
          onClose={() => setAiOpen(false)}
          manufacturer={(selected?.manufacturer || currentModel?.manufacturer) as string}
          model={(selected?.model || currentModel?.model) as string}
          onSaved={async (id) => {
            await loadList(true);
            if (id) {
              setSelectedId(id);
              await loadDetail(id, true, true);
            }
          }}
        />
      )}

      {deleteConfirm && (
        <Dialog open onOpenChange={() => setDeleteConfirm(null)}>
          <DialogContent className="max-w-sm rounded-2xl p-6 text-center">
            <div className="w-14 h-14 rounded-full bg-rose-100 dark:bg-rose-500/20 flex items-center justify-center mx-auto mb-4 text-rose-600 dark:text-rose-400">
              <AlertCircleIcon className="size-7" />
            </div>
            <DialogTitle className="text-[16px] font-bold text-slate-900 dark:text-slate-100 mb-2">{deleteConfirm.title}</DialogTitle>
            <DialogDescription className="text-[13px] text-slate-600 dark:text-slate-300 mb-6 leading-relaxed">
              {deleteConfirm.message}
            </DialogDescription>
            <div className="flex gap-3">
              <Button variant="outline" className="flex-1 h-10" onClick={() => setDeleteConfirm(null)}>{t("btn_cancel")}</Button>
              <Button className="flex-1 bg-rose-600 hover:bg-rose-700 text-white h-10" onClick={deleteConfirm.onConfirm}>{t("btn_confirm")}</Button>
            </div>
          </DialogContent>
        </Dialog>
      )}

      {/* Markazdagi xabar oynasi (alert o'rniga) */}
      <NoticeDialog notice={notice} onClose={() => setNotice(null)} ru={locale === "ru"} />
    </div>
  );
}

/* ═══════════════ MODAL: WORK EDIT (QIDIRUVLI VA TO'G'RI YOPILGAN) ═══════════════ */
function WorkEditModal({
  initial,
  sectionHour,
  activeCount,
  availableConsumables,
  safetyMeasures,
  onNotify,
  onClose,
  onSave,
}: {
  initial?: Work;
  sectionHour: number;
  activeCount: number;
  availableConsumables: ConsumableItem[];
  safetyMeasures: SafetyMeasureOption[];
  onNotify: NotifyFn;
  onClose: () => void;
  onSave: (data: any) => void;
}) {
  const { t, locale } = useI18nTheme();
  const isEditing = Boolean(initial);
  const isRu = locale === "ru";
  // Punkt raqami qo'lda kiritilmaydi: yangi ish bo'lim oxiriga tushadi va avtomatik raqam oladi
  const range = itemRange(sectionHour);
  const displayedNumber = isEditing
    ? String(initial?.item_number ?? "")
    : String(numberForPosition(sectionHour, activeCount));
  const [name, setName] = useState(initial?.name || "");
  const [workType, setWorkType] = useState<WorkType>(initial?.work_type || "check");
  const [normHours, setNormHours] = useState(initial?.norm_hours?.toString() || "1.0");
  const [description, setDescription] = useState(initial?.description || "");

  const [safetyMeasureId, setSafetyMeasureId] = useState<number | null>(
    initial?.safety_measure_id || null
  );
  const [safetySearch, setSafetySearch] = useState("");
  const [safetyOpen, setSafetyOpen] = useState(false);

  const [changeReason, setChangeReason] = useState("");

  const [parts, setParts] = useState<PartItem[]>(
    initial?.parts ? JSON.parse(JSON.stringify(initial.parts)) : []
  );

  const [selectedConsumableId, setSelectedConsumableId] = useState<number | null>(null);
  const [consumableSearch, setConsumableSearch] = useState("");
  const [consumableOpen, setConsumableOpen] = useState(false);
  const [inputQty, setInputQty] = useState<string>("1");

  const normHoursChanged = isEditing && initial?.norm_hours?.toString() !== normHours;

  const currentSafetyMeasure = useMemo(() => {
    return safetyMeasures.find((sm) => sm.id === safetyMeasureId) || null;
  }, [safetyMeasures, safetyMeasureId]);

  const filteredSafetyMeasures = useMemo(() => {
    if (!safetySearch.trim()) return safetyMeasures;
    const q = safetySearch.toLowerCase();
    return safetyMeasures.filter(
      (sm) =>
        sm.title.toLowerCase().includes(q) ||
        (sm.code && sm.code.toLowerCase().includes(q))
    );
  }, [safetyMeasures, safetySearch]);

  const currentSelectedConsumable = useMemo(() => {
    return availableConsumables.find((c) => c.id === selectedConsumableId) || null;
  }, [availableConsumables, selectedConsumableId]);

  const filteredConsumables = useMemo(() => {
    if (!consumableSearch.trim()) return availableConsumables;
    const q = consumableSearch.toLowerCase();
    return availableConsumables.filter(
      (c) =>
        c.name.toLowerCase().includes(q) ||
        (c.brand && c.brand.toLowerCase().includes(q)) ||
        (c.part_number && c.part_number.toLowerCase().includes(q))
    );
  }, [availableConsumables, consumableSearch]);

  const isIntervalMismatch = useMemo(() => {
    if (workType !== "replace" || !currentSelectedConsumable) return false;
    return currentSelectedConsumable.interval_hours !== sectionHour;
  }, [workType, currentSelectedConsumable, sectionHour]);

  const handleSelectConsumable = (c: ConsumableItem) => {
    setSelectedConsumableId(c.id);
    setInputQty(c.quantity ? c.quantity.toString() : "1");
    setConsumableOpen(false);
    setConsumableSearch("");
  };

  const handleAddPart = () => {
    if (!currentSelectedConsumable) {
      onNotify("warning", t("rg_alert_pick_material"));
      return;
    }
    const qty = parseFloat(inputQty);
    if (isNaN(qty) || qty <= 0) {
      onNotify("warning", t("rg_alert_qty"));
      return;
    }

    const displayName = currentSelectedConsumable.brand
      ? `${currentSelectedConsumable.name} (${currentSelectedConsumable.brand})`
      : currentSelectedConsumable.name;

    const existingIndex = parts.findIndex(
      (p) => (p.consumable_id && p.consumable_id === currentSelectedConsumable.id) || p.name === displayName
    );
    if (existingIndex >= 0) {
      const updated = [...parts];
      updated[existingIndex].quantity = qty;
      setParts(updated);
    } else {
      setParts((prev) => [
        ...prev,
        {
          consumable_id: currentSelectedConsumable.id,
          name: displayName,
          part_number: currentSelectedConsumable.part_number || null,
          quantity: qty,
          unit: currentSelectedConsumable.unit,
        },
      ]);
    }

    setSelectedConsumableId(null);
    setInputQty("1");
  };

  const handleUpdatePartQty = (index: number, newQtyStr: string) => {
    const val = parseFloat(newQtyStr) || 0;
    const updated = [...parts];
    updated[index].quantity = val;
    setParts(updated);
  };

  const handleRemovePart = (index: number) => {
    setParts((prev) => prev.filter((_, idx) => idx !== index));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) {
      return onNotify("warning", isRu ? "Введите название работы" : "Ish nomini kiriting");
    }
    if (normHoursChanged && !changeReason.trim()) {
      return onNotify("warning", t("rg_alert_reason_required"));
    }

    onSave({
      id: initial?.id,
      name,
      work_type: workType,
      norm_hours: parseFloat(normHours) || 0,
      description,
      safety_measure_id: safetyMeasureId,
      change_reason: changeReason,
      parts,
    });
  };

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="w-[95vw] sm:max-w-2xl max-h-[90vh] overflow-y-auto overflow-x-hidden rounded-2xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
        <form onSubmit={handleSubmit} noValidate className="space-y-5">
          <DialogHeader className="mb-2">
            <DialogTitle className="text-[17px] font-bold flex items-center gap-2 text-slate-900 dark:text-slate-100">
              <WrenchIcon className="size-5 text-blue-600 dark:text-blue-400 shrink-0" />
              <span>{isEditing ? t("rg_work_edit_title") : t("rg_work_new_title")}</span>
            </DialogTitle>
            <DialogDescription className="text-[12px] text-slate-500 dark:text-slate-400">
              {t("rg_work_modal_desc_1")}{" "}
              <strong className="text-blue-700 dark:text-blue-300 font-mono font-bold">
                {sectionHour} {t("rg_moto_hour_unit")}
              </strong>
              . {t("rg_work_modal_desc_2")}
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
              {/* Punkt raqami — faqat ko'rsatiladi, qo'lda kiritilmaydi */}
              <div>
                <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">
                  {t("rg_item_code_lbl")}
                </Label>
                <div className="h-10 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/60 flex items-center justify-center font-mono font-bold text-[15px] text-slate-800 dark:text-slate-100 select-none">
                  {displayedNumber}
                </div>
                <p className="text-[10px] mt-1 leading-tight text-slate-400 dark:text-slate-500">
                  {isEditing
                    ? (isRu ? "Меняется перетаскиванием" : "Sudrab o'zgartiriladi")
                    : (isRu ? "Присваивается автоматически" : "Avtomatik beriladi")}
                  {range ? ` · ${range[0]}–${range[1]}` : ""}
                </p>
              </div>
              <div className="sm:col-span-3">
                <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">
                  {t("rg_work_name_lbl")} <span className="text-rose-500">*</span>
                </Label>
                <Input
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder={t("rg_work_name_ph")}
                  className="h-10 text-[13px] font-medium"
                  autoFocus
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">
                  {t("rg_work_type_lbl")}
                </Label>
                <Select value={workType} onValueChange={(v) => setWorkType(v as WorkType)}>
                  <SelectTrigger className="h-10 text-[13px]">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.entries(WORK_TYPES).map(([k, v]) => (
                      <SelectItem key={k} value={k}>
                        <span className="flex items-center gap-1.5 font-medium">
                          <span className={cn("size-2 rounded-full border", v.bg, v.border)} />
                          {t(v.labelKey)}
                        </span>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">
                  {t("rg_norm_lbl")} <span className="text-rose-500">*</span>
                </Label>
                <Input
                  type="number"
                  step="any"
                  min="0"
                  required
                  value={normHours}
                  onChange={(e) => setNormHours(e.target.value)}
                  className="h-10 font-mono font-bold text-[14px] text-emerald-800 dark:text-emerald-300 bg-emerald-50/60 dark:bg-emerald-500/10 border-emerald-300 dark:border-emerald-500/40"
                />
              </div>

              <div className="min-w-0">
                <div className="flex items-center justify-between mb-1">
                  <Label className="text-[12px] text-slate-700 dark:text-slate-200 font-bold flex items-center gap-1 truncate">
                    <ShieldAlertIcon className="size-3.5 text-rose-600 dark:text-rose-400 shrink-0" />
                    {t("rg_safety_lbl")}
                  </Label>
                  {safetyMeasureId && (
                    <button
                      type="button"
                      onClick={() => setSafetyMeasureId(null)}
                      className="text-[11px] text-rose-500 hover:underline"
                    >
                      {locale === "ru" ? "Сбросить" : "Tozalash"}
                    </button>
                  )}
                </div>

                <Popover open={safetyOpen} onOpenChange={setSafetyOpen}>
                  <PopoverTrigger asChild>
                    <div
                      role="button"
                      className="h-10 px-3 border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 rounded-md flex items-center justify-between cursor-pointer select-none text-[13px] shadow-xs"
                    >
                      <span className="truncate">
                        {currentSafetyMeasure ? (
                          <span className="font-semibold text-rose-700 dark:text-rose-300">
                            {currentSafetyMeasure.code ? `[${currentSafetyMeasure.code}] ` : ""}
                            {currentSafetyMeasure.title}
                          </span>
                        ) : (
                          <span className="text-slate-400 italic">{t("rg_safety_none")}</span>
                        )}
                      </span>
                      <ChevronDownIcon className={cn("size-4 text-slate-400 transition-transform shrink-0 ml-1", safetyOpen && "rotate-180")} />
                    </div>
                  </PopoverTrigger>
                  <PopoverContent align="start" className="w-[min(360px,calc(100vw-2rem))] p-2 space-y-2 z-[9999] bg-white dark:bg-slate-900 shadow-2xl border-slate-200 dark:border-slate-800">
                    <div className="relative">
                      <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
                      <Input
                        value={safetySearch}
                        onChange={(e) => setSafetySearch(e.target.value)}
                        placeholder={locale === "ru" ? "Поиск по правилам..." : "Qoida bo'yicha qidirish..."}
                        className="pl-8 h-8 text-[12px] bg-slate-50 dark:bg-slate-800"
                        autoFocus
                      />
                    </div>

                    <div className="max-h-48 overflow-y-auto space-y-1 pr-1">
                      <div
                        onClick={() => {
                          setSafetyMeasureId(null);
                          setSafetyOpen(false);
                          setSafetySearch("");
                        }}
                        className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer text-xs text-slate-400 italic"
                      >
                        {t("rg_safety_none")}
                      </div>

                      {filteredSafetyMeasures.length === 0 ? (
                        <div className="p-3 text-center text-xs text-slate-400">
                          {locale === "ru" ? "Ничего не найдено" : "Mos qoida topilmadi"}
                        </div>
                      ) : (
                        filteredSafetyMeasures.map((sm) => (
                          <div
                            key={sm.id}
                            onClick={() => {
                              setSafetyMeasureId(sm.id);
                              setSafetyOpen(false);
                              setSafetySearch("");
                            }}
                            className={cn(
                              "p-2 rounded-lg cursor-pointer text-[12px] flex items-center justify-between gap-1.5 transition-colors border",
                              safetyMeasureId === sm.id
                                ? "bg-rose-50 dark:bg-rose-950/60 border-rose-400 text-rose-800 dark:text-rose-200 font-bold"
                                : "border-transparent hover:bg-slate-50 dark:hover:bg-slate-800/80 text-slate-700 dark:text-slate-200"
                            )}
                          >
                            <span className="truncate">{sm.title}</span>
                            {sm.code && (
                              <Badge variant="outline" className="text-[10px] font-mono border-rose-300 text-rose-600 shrink-0">
                                {sm.code}
                              </Badge>
                            )}
                          </div>
                        ))
                      )}
                    </div>
                  </PopoverContent>
                </Popover>
              </div>
            </div>

            {normHoursChanged && (
              <div className="p-3.5 bg-amber-50/90 dark:bg-amber-500/10 border border-amber-300 dark:border-amber-500/40 rounded-xl space-y-2">
                <Label className="text-[12px] font-bold text-amber-950 dark:text-amber-200 flex items-center gap-1.5">
                  <AlertTriangleIcon className="size-4 text-amber-600 dark:text-amber-400 shrink-0" />
                  {t("rg_norm_change_title")}
                </Label>
                <Textarea
                  required
                  className="bg-white dark:bg-slate-900 text-[13px] border-amber-200 dark:border-amber-500/30"
                  placeholder={t("rg_norm_change_ph")}
                  value={changeReason}
                  onChange={(e) => setChangeReason(e.target.value)}
                />
              </div>
            )}

            <div>
              <Label className="text-[12px] text-slate-600 dark:text-slate-300 mb-1 block">
                {t("rg_description_lbl")}
              </Label>
              <Textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder={t("rg_description_ph")}
                className="text-[13px] min-h-[50px]"
              />
            </div>
          </div>

          {/* ══ MATERIAL VA EHTIYOT QISMLAR (POPOVER) ══ */}
          <div className="border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/40 rounded-xl p-4 space-y-3 min-w-0">
            <div className="flex items-center justify-between">
              <h4 className="font-bold text-[13px] text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <PackageIcon className="size-4 text-blue-600 dark:text-blue-400 shrink-0" />
                {t("rg_parts_title")}
              </h4>
              <Badge variant="outline" className="bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-200 font-mono text-[11px] shrink-0">
                {fmt(t("rg_parts_attached"), { n: parts.length })}
              </Badge>
            </div>

            {parts.length > 0 ? (
              <div className="space-y-2">
                {parts.map((p, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-2.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-[13px] shadow-xs gap-2 min-w-0"
                  >
                    <div className="flex items-center gap-2 min-w-0 flex-1">
                      <span className="w-5 h-5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 flex items-center justify-center text-[10px] font-bold shrink-0">
                        {idx + 1}
                      </span>
                      <div className="min-w-0 flex-1">
                        <div className="font-bold text-slate-800 dark:text-slate-100 truncate" title={p.name}>
                          {p.name}
                        </div>
                        {p.part_number && (
                          <div className="text-[11px] font-mono text-slate-400 truncate">№: {p.part_number}</div>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <div className="flex items-center bg-blue-50/80 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-500/30 rounded-md px-1.5 py-0.5">
                        <input
                          type="number"
                          step="0.1"
                          min="0.1"
                          value={p.quantity}
                          onChange={(e) => handleUpdatePartQty(idx, e.target.value)}
                          className="w-14 sm:w-16 h-7 bg-transparent text-right font-mono font-bold text-blue-700 dark:text-blue-300 text-[13px] outline-none"
                        />
                        <span className="text-[12px] font-medium text-blue-600 dark:text-blue-400 ml-1.5 pr-1 select-none">
                          {p.unit}
                        </span>
                      </div>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        onClick={() => handleRemovePart(idx)}
                        className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10 shrink-0"
                        title={t("rg_tip_delete")}
                      >
                        <XIcon className="size-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[12px] text-slate-400 dark:text-slate-500 italic py-1">
                {t("rg_parts_empty")}
              </p>
            )}

            {/* Ehtiyot qism tanlash qatori */}
            <div className="pt-2 border-t border-slate-200 dark:border-slate-700 min-w-0">
              <Label className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1.5 block">
                {t("rg_parts_pick_lbl")}
              </Label>

              {availableConsumables.length === 0 ? (
                <div className="p-3 bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 rounded-lg text-amber-800 dark:text-amber-300 text-[12px]">
                  {t("rg_parts_no_catalog")}
                </div>
              ) : (
                <div className="space-y-3 min-w-0">
                  <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 w-full min-w-0">
                    
                    {/* Ehtiyot qism Popover trigger */}
                    <div className="flex-1 min-w-0 overflow-hidden">
                      <Popover open={consumableOpen} onOpenChange={setConsumableOpen}>
                        <PopoverTrigger asChild>
                          <div
                            role="button"
                            className="h-10 px-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md flex items-center justify-between cursor-pointer select-none text-[13px] shadow-xs w-full min-w-0 overflow-hidden"
                          >
                            <div className="flex-1 min-w-0 truncate text-left pr-2">
                              {currentSelectedConsumable ? (
                                <span className="font-semibold text-slate-900 dark:text-white truncate inline-block max-w-full align-middle">
                                  {currentSelectedConsumable.name}
                                  {currentSelectedConsumable.brand && (
                                    <span className="text-slate-400 font-normal ml-1">
                                      ({currentSelectedConsumable.brand})
                                    </span>
                                  )}
                                  <span className="text-blue-600 dark:text-blue-400 font-mono text-[11px] font-bold ml-1.5 shrink-0">
                                    [{currentSelectedConsumable.interval_hours} {t("in_hours")}]
                                  </span>
                                </span>
                              ) : (
                                <span className="text-slate-400 truncate block">{t("rg_pick_material_ph")}</span>
                              )}
                            </div>
                            <ChevronDownIcon className={cn("size-4 text-slate-400 transition-transform shrink-0 ml-1", consumableOpen && "rotate-180")} />
                          </div>
                        </PopoverTrigger>

                        <PopoverContent align="start" className="w-[min(420px,calc(100vw-2rem))] p-2 space-y-2 z-[9999] bg-white dark:bg-slate-900 shadow-2xl border-slate-200 dark:border-slate-800">
                          <div className="relative">
                            <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
                            <Input
                              value={consumableSearch}
                              onChange={(e) => setConsumableSearch(e.target.value)}
                              placeholder={locale === "ru" ? "Поиск по названию, марке..." : "Nom, brend yoki P/N bo'yicha qidirish..."}
                              className="pl-8 h-8 text-[12px] bg-slate-50 dark:bg-slate-800"
                              autoFocus
                            />
                          </div>

                          <div className="max-h-52 overflow-y-auto space-y-1 pr-1">
                            {filteredConsumables.length === 0 ? (
                              <div className="p-3 text-center text-xs text-slate-400">
                                {locale === "ru" ? "Ничего не найдено" : "Mos ehtiyot qism topilmadi"}
                              </div>
                            ) : (
                              filteredConsumables.map((c) => (
                                <div
                                  key={c.id}
                                  onClick={() => handleSelectConsumable(c)}
                                  className={cn(
                                    "p-2 rounded-lg cursor-pointer text-[12px] flex items-center justify-between gap-2 transition-colors border",
                                    selectedConsumableId === c.id
                                      ? "bg-blue-50 dark:bg-blue-950/60 border-blue-500 font-bold text-blue-900 dark:text-blue-200"
                                      : "border-transparent hover:bg-slate-50 dark:hover:bg-slate-800/80 text-slate-700 dark:text-slate-200"
                                  )}
                                >
                                  <div className="flex items-center gap-1.5 min-w-0 flex-1 truncate">
                                    <span className="truncate">{c.name}</span>
                                    {c.brand && <span className="text-slate-400 text-[11px] font-normal shrink-0">({c.brand})</span>}
                                    <span className="text-slate-400 font-mono text-[11px] font-normal shrink-0">[{c.unit}]</span>
                                  </div>
                                  <span className="font-mono text-[11px] text-blue-600 dark:text-blue-400 shrink-0 font-bold ml-1">
                                    {c.interval_hours} {t("in_hours")}
                                  </span>
                                </div>
                              ))
                            )}
                          </div>
                        </PopoverContent>
                      </Popover>
                    </div>

                    {/* Miqdor va Biriktirish tugmasi */}
                    <div className="flex items-center gap-2 shrink-0">
                      <div className="flex items-center bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md px-2 h-10 w-28 sm:w-32 shrink-0">
                        <input
                          type="number"
                          step="0.1"
                          min="0.1"
                          placeholder={t("rg_qty_ph")}
                          value={inputQty}
                          onChange={(e) => setInputQty(e.target.value)}
                          className="w-full bg-transparent text-right font-mono font-bold text-[13px] outline-none text-slate-900 dark:text-slate-100"
                        />
                        <span className="text-[12px] text-slate-500 dark:text-slate-400 font-medium ml-1.5 shrink-0 select-none">
                          {currentSelectedConsumable ? currentSelectedConsumable.unit : t("rg_unit_default")}
                        </span>
                      </div>

                      <Button
                        type="button"
                        onClick={handleAddPart}
                        disabled={!selectedConsumableId}
                        className="h-10 bg-blue-600 hover:bg-blue-700 text-white shrink-0 px-3.5 font-medium shadow-sm whitespace-nowrap"
                      >
                        <PlusIcon className="size-4 mr-1" /> {t("rg_btn_attach")}
                      </Button>
                    </div>
                  </div>

                  {isIntervalMismatch && (
                    <div className="flex items-start gap-2 p-3 bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 rounded-lg text-amber-800 dark:text-amber-300 text-[12px] min-w-0">
                      <AlertTriangleIcon className="size-4 shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
                      <div className="min-w-0">
                        <p className="font-bold">{t("rg_mismatch_title")}</p>
                        <p className="mt-1 break-words">
                          {fmt(t("rg_mismatch_body"), {
                            name: currentSelectedConsumable?.name ?? "",
                            interval: currentSelectedConsumable?.interval_hours ?? "",
                            hour: sectionHour,
                          })}
                        </p>
                        <p className="mt-1 font-semibold">
                          {fmt(t("rg_mismatch_tip"), { interval: currentSelectedConsumable?.interval_hours ?? "" })}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

          <DialogFooter className="mt-5 pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-end gap-2">
            <Button variant="outline" type="button" onClick={onClose} className="h-10">
              {t("btn_cancel")}
            </Button>
            <Button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white min-w-[130px] h-10 font-semibold shadow-sm"
            >
              <SaveIcon className="size-4 mr-2" /> {t("btn_save")}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

/* ═══════════════ DAVRIYLIK KIRITISH (yozib yoki tezkor tugmalardan tanlash) ═══════════════ */
function IntervalInput({ defaultValue, ru }: { defaultValue?: number; ru: boolean }) {
  const [text, setText] = useState(defaultValue ? String(defaultValue) : "");
  const num = Number(text);
  const valid = text.trim() !== "" && isValidInterval(num);
  const showError = text.trim() !== "" && !valid;
  const range = valid ? itemRange(num) : null;

  return (
    <div className="space-y-1.5">
      {/* Formadagi f.hour.value shu yerdan o'qiladi */}
      <input type="hidden" name="hour" value={valid ? String(num) : ""} />
      <Input
        value={text}
        onChange={(e) => setText(e.target.value.replace(/\D/g, ""))}
        inputMode="numeric"
        list="reglament-interval-options"
        placeholder={ru ? "напр. 500" : "masalan 500"}
        className={cn(
          "h-10 text-[14px] font-mono font-bold",
          showError && "border-rose-400 focus-visible:ring-rose-300"
        )}
      />
      <datalist id="reglament-interval-options">
        {ALLOWED_INTERVALS.map((h) => (
          <option key={h} value={String(h)} />
        ))}
      </datalist>

      <div className="flex flex-wrap gap-1">
        {ALLOWED_INTERVALS.map((h) => (
          <button
            key={h}
            type="button"
            onClick={() => setText(String(h))}
            className={cn(
              "px-1.5 py-0.5 rounded border text-[10px] font-mono font-bold transition-colors",
              num === h
                ? "bg-blue-600 text-white border-blue-600"
                : "bg-slate-50 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:border-blue-400"
            )}
          >
            {h}
          </button>
        ))}
      </div>

      <p className={cn("text-[10px] leading-tight", showError ? "text-rose-500" : "text-slate-400 dark:text-slate-500")}>
        {showError
          ? (ru ? "Такого интервала нет в списке" : "Bunday davriylik ro'yxatda yo'q")
          : range
          ? `${ru ? "Номера пунктов" : "Punkt raqamlari"}: ${range[0]}–${range[1]}`
          : ""}
      </p>
    </div>
  );
}