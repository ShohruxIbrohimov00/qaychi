"use client";

/*
  EHTIYOT QISMLAR (moy, filtr, sapun ...)

  Tuzilma (backend: app/services/consumables.py):
    * KATALOG — har bir qism faqat BIR MARTA yoziladi (nom + tur + brend + katalog raqami).
    * MODELGA BOG'LANISH — bitta qism bir nechta texnika modeliga, har biriga o'z miqdori va
      davriyligi bilan biriktiriladi. Texnikalar uchun alohida nusxa yaratilmaydi.
    * Reglament punktiga material qo'shilganda u shu katalogdagi qismga ulanadi.
*/

import { useEffect, useMemo, useState } from "react";
import {
  PackageIcon, PlusIcon, PencilIcon, Trash2Icon, SearchIcon, Loader2, XIcon,
  AlertCircleIcon, TruckIcon, LinkIcon, UnlinkIcon, CheckCircle2Icon, BookOpenIcon,
  DatabaseIcon, SaveIcon, CheckIcon,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useI18nTheme } from "@/lib/i18n-theme";
import { ALLOWED_INTERVALS, isValidInterval } from "@/lib/reglament-rules";

/* ═══════════════ TYPES ═══════════════ */
type ConsumableType = "oil" | "filter" | "sapol" | "other";

interface ModelEntry {
  key: string;
  manufacturer: string;
  model: string;
  machines_count: number;
  garage_numbers: string[];
  has_machines: boolean;
}

interface Link {
  id: number;
  consumable_id: number;
  manufacturer: string;
  model: string;
  model_key: string;
  quantity: number;
  interval_hours: number;
}

interface CatalogItem {
  id: number;
  name: string;
  consumable_type: ConsumableType;
  brand: string | null;
  part_number: string | null;
  unit: string;
  is_active: boolean;
  models: Link[];
  used_in_reglament_works: number;
}

interface ModelRow {
  link: Link;
  item: CatalogItem;
}

const UNITS = ["litr", "dona", "kg", "komplekt", "metr"];
const QUICK_INTERVALS = ALLOWED_INTERVALS.slice(0, 9);

/* ═══════════════ PAGE ═══════════════ */
export default function ConsumablesPage() {
  const { locale } = useI18nTheme();
  const L = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const TYPES: Record<ConsumableType, { label: string; cls: string }> = {
    oil: { label: L("Moy", "Масло"), cls: "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-500/10 dark:text-amber-300 dark:border-amber-500/30" },
    filter: { label: L("Filtr", "Фильтр"), cls: "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-500/10 dark:text-blue-300 dark:border-blue-500/30" },
    sapol: { label: L("Sapun", "Сапун"), cls: "bg-teal-50 text-teal-700 border-teal-200 dark:bg-teal-500/10 dark:text-teal-300 dark:border-teal-500/30" },
    other: { label: L("Boshqa", "Другое"), cls: "bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700" },
  };

  const [tab, setTab] = useState<"models" | "catalog">("models");
  const [models, setModels] = useState<ModelEntry[]>([]);
  const [catalog, setCatalog] = useState<CatalogItem[]>([]);
  const [loading, setLoading] = useState(true);

  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [modelSearch, setModelSearch] = useState("");
  const [itemSearch, setItemSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState<ConsumableType | "all">("all");

  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  const showError = (e: any) => setNotice({ kind: "error", text: e?.message || L("Xatolik yuz berdi", "Произошла ошибка") });
  const showOk = (text: string) => setNotice({ kind: "success", text });

  // Dialoglar
  const [itemDialog, setItemDialog] = useState<{ edit?: CatalogItem; presetModelKeys?: string[] } | null>(null);
  const [linkDialog, setLinkDialog] = useState<{ item?: CatalogItem; presetModelKeys?: string[] } | null>(null);
  const [editLink, setEditLink] = useState<ModelRow | null>(null);
  const [confirm, setConfirm] = useState<{ title: string; text: string; action: () => Promise<void> } | null>(null);

  const load = async (silent = false) => {
    try {
      if (!silent) setLoading(true);
      const [m, c] = await Promise.all([
        api.get<ModelEntry[]>("/api/reglaments/models"),
        api.get<CatalogItem[]>("/api/consumables/catalog"),
      ]);
      setModels(m || []);
      setCatalog(c || []);
      if (!selectedKey && m && m.length) {
        // Birinchi bo'lib qismlari bor modelni ochamiz
        const withItems = new Set((c || []).flatMap((i) => i.models.map((l) => l.model_key)));
        setSelectedKey((m.find((x) => withItems.has(x.key)) || m[0]).key);
      }
    } catch (e) {
      showError(e);
    } finally {
      setLoading(false);
    }
  };

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { load(); }, []);

  useEffect(() => {
    if (!notice) return;
    const t = setTimeout(() => setNotice(null), notice.kind === "error" ? 7000 : 3500);
    return () => clearTimeout(t);
  }, [notice]);

  /* ─────────── Hosila ma'lumotlar ─────────── */
  const countByModel = useMemo(() => {
    const map = new Map<string, number>();
    for (const i of catalog) {
      const keys = new Set(i.models.map((l) => l.model_key));
      keys.forEach((k) => map.set(k, (map.get(k) || 0) + 1));
    }
    return map;
  }, [catalog]);

  const brandGroups = useMemo(() => {
    const q = modelSearch.trim().toLowerCase();
    const collator = new Intl.Collator(locale === "ru" ? "ru" : "uz", { numeric: true, sensitivity: "base" });
    const map = new Map<string, ModelEntry[]>();
    for (const m of models) {
      if (q && !`${m.manufacturer} ${m.model} ${m.garage_numbers.join(" ")}`.toLowerCase().includes(q)) continue;
      const b = m.manufacturer || "—";
      if (!map.has(b)) map.set(b, []);
      map.get(b)!.push(m);
    }
    return [...map.entries()]
      .map(([brand, list]) => ({ brand, list: list.sort((a, b) => collator.compare(a.model, b.model)) }))
      .sort((a, b) => collator.compare(a.brand, b.brand));
  }, [models, modelSearch, locale]);

  const currentModel = useMemo(() => models.find((m) => m.key === selectedKey) || null, [models, selectedKey]);

  const matchesItem = (i: CatalogItem) => {
    if (typeFilter !== "all" && i.consumable_type !== typeFilter) return false;
    const q = itemSearch.trim().toLowerCase();
    return !q || `${i.name} ${i.brand || ""} ${i.part_number || ""}`.toLowerCase().includes(q);
  };

  const modelRows: ModelRow[] = useMemo(() => {
    if (!currentModel) return [];
    const rows: ModelRow[] = [];
    for (const item of catalog) {
      if (!matchesItem(item)) continue;
      for (const link of item.models) if (link.model_key === currentModel.key) rows.push({ link, item });
    }
    return rows.sort((a, b) =>
      a.item.consumable_type.localeCompare(b.item.consumable_type) ||
      a.link.interval_hours - b.link.interval_hours ||
      a.item.name.localeCompare(b.item.name)
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [catalog, currentModel, itemSearch, typeFilter]);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  const catalogRows = useMemo(() => catalog.filter(matchesItem), [catalog, itemSearch, typeFilter]);

  /* ─────────── Amallar ─────────── */
  const unlink = (row: ModelRow) =>
    setConfirm({
      title: L("Modeldan uzish", "Отвязать от модели"),
      text: L(
        `"${row.item.name}" ${row.link.manufacturer} ${row.link.model} modelidan (har ${row.link.interval_hours} soat) uziladi. Katalogdagi qismning o'zi qoladi.`,
        `"${row.item.name}" будет отвязан от ${row.link.manufacturer} ${row.link.model} (каждые ${row.link.interval_hours} ч). Сама позиция в каталоге останется.`
      ),
      action: async () => {
        await api.delete(`/api/consumables/links/${row.link.id}`);
        showOk(L("Uzildi", "Отвязано"));
      },
    });

  const removeItem = (item: CatalogItem) =>
    setConfirm({
      title: L("Qismni katalogdan o'chirish", "Удалить из каталога"),
      text: L(
        `"${item.name}" katalogdan va barcha ${new Set(item.models.map((l) => l.model_key)).size} ta modeldan o'chiriladi.`,
        `"${item.name}" будет удалён из каталога и всех моделей (${new Set(item.models.map((l) => l.model_key)).size}).`
      ),
      action: async () => {
        await api.delete(`/api/consumables/catalog/${item.id}`);
        showOk(L("O'chirildi", "Удалено"));
      },
    });

  /* ─────────── Render yordamchilari ─────────── */
  const typeBadge = (t: ConsumableType) => (
    <Badge variant="outline" className={cn("text-[10px] font-semibold px-1.5 py-0", TYPES[t]?.cls)}>{TYPES[t]?.label || t}</Badge>
  );
  // Ehtiyot qismning O'Z brendi va katalog raqami (texnika markasi emas) — "Tahrirlash" orqali kiritiladi
  const brandCell = (i: CatalogItem) =>
    i.brand ? <span className="text-[12px] font-semibold text-slate-700 dark:text-slate-200">{i.brand}</span> : <span className="text-slate-300 dark:text-slate-600">—</span>;
  const pnCell = (i: CatalogItem) =>
    i.part_number ? <span className="text-[12px] font-mono text-slate-700 dark:text-slate-200">{i.part_number}</span> : <span className="text-slate-300 dark:text-slate-600">—</span>;

  if (loading && models.length === 0) {
    return (
      <div className="flex items-center justify-center h-[60vh] gap-2 text-slate-500">
        <Loader2 className="size-6 animate-spin text-blue-600" /> {L("Yuklanmoqda...", "Загрузка...")}
      </div>
    );
  }

  return (
    <div className="w-full flex flex-col gap-3 text-[13px] min-h-[calc(100dvh-140px)] lg:h-[calc(100dvh-158px)] xl:h-[calc(100dvh-174px)] lg:min-h-[420px] lg:overflow-hidden">
      {/* ═══════ HEADER ═══════ */}
      <div className="shrink-0 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white dark:bg-slate-900 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-xs">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-blue-50 dark:bg-blue-950 flex items-center justify-center text-blue-600 dark:text-blue-400 border border-blue-100 dark:border-blue-800 shrink-0">
            <PackageIcon className="size-5" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-white leading-tight">
              {L("Ehtiyot qismlar va moylar", "Запчасти и смазочные материалы")}
            </h1>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
              {L(
                `Katalogda ${catalog.length} ta qism · har biri bir marta yoziladi va kerakli modellarga biriktiriladi`,
                `В каталоге ${catalog.length} позиций · каждая хранится один раз и привязывается к моделям`
              )}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <div className="flex bg-slate-100 dark:bg-slate-800 p-1 rounded-lg">
            {([
              ["models", L("Modellar bo'yicha", "По моделям"), TruckIcon],
              ["catalog", L("Umumiy katalog", "Общий каталог"), DatabaseIcon],
            ] as const).map(([val, label, Icon]) => (
              <button
                key={val}
                onClick={() => setTab(val)}
                className={cn(
                  "px-3 py-1.5 rounded-md text-xs flex items-center gap-1.5 transition-all",
                  tab === val ? "bg-white dark:bg-slate-900 text-blue-600 dark:text-blue-400 shadow-xs font-bold" : "text-slate-600 dark:text-slate-400 font-medium"
                )}
              >
                <Icon className="size-3.5" /> {label}
              </button>
            ))}
          </div>
          <Button
            onClick={() => setItemDialog({ presetModelKeys: tab === "models" && currentModel ? [currentModel.key] : [] })}
            className="bg-blue-600 hover:bg-blue-700 text-white h-9 text-xs font-semibold"
          >
            <PlusIcon className="size-3.5 mr-1.5" /> {L("Yangi qism", "Новая позиция")}
          </Button>
        </div>
      </div>

      {notice && (
        <div className={cn(
          "shrink-0 flex items-start gap-2 rounded-lg border px-3 py-2 text-[12px]",
          notice.kind === "error"
            ? "bg-rose-50 border-rose-200 text-rose-700 dark:bg-rose-500/10 dark:border-rose-500/30 dark:text-rose-300"
            : "bg-emerald-50 border-emerald-200 text-emerald-700 dark:bg-emerald-500/10 dark:border-emerald-500/30 dark:text-emerald-300"
        )}>
          {notice.kind === "error" ? <AlertCircleIcon className="size-4 shrink-0 mt-px" /> : <CheckCircle2Icon className="size-4 shrink-0 mt-px" />}
          <span className="flex-1">{notice.text}</span>
          <button onClick={() => setNotice(null)}><XIcon className="size-3.5" /></button>
        </div>
      )}

      <div className="flex-1 min-h-0 flex flex-col lg:flex-row gap-3">
        {/* ═══════ CHAP: modellar (faqat "Modellar bo'yicha" rejimida) ═══════ */}
        {tab === "models" && (
          <aside className="w-full lg:w-[300px] xl:w-[320px] shrink-0 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-xs flex flex-col h-[260px] lg:h-full min-h-0 overflow-hidden">
            <div className="p-3 border-b border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 space-y-2 shrink-0">
              <div className="flex items-center justify-between">
                <span className="font-bold text-[13px] text-slate-900 dark:text-slate-100 flex items-center gap-2">
                  <TruckIcon className="size-4 text-blue-600" /> {L("Texnika modellari", "Модели техники")}
                </span>
                <Badge variant="outline" className="text-[10px] font-mono">{models.length}</Badge>
              </div>
              <div className="relative">
                <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
                <Input value={modelSearch} onChange={(e) => setModelSearch(e.target.value)} placeholder={L("Marka, model, garaj №...", "Марка, модель, гараж №...")} className="pl-9 h-9 text-[12px]" />
              </div>
            </div>
            <div className="flex-1 min-h-0 overflow-y-auto [scrollbar-gutter:stable]">
              {brandGroups.map((g) => (
                <div key={g.brand}>
                  <div className="sticky top-0 z-10 px-3 py-1.5 bg-slate-50/95 dark:bg-slate-800/95 backdrop-blur border-y border-slate-100 dark:border-slate-800 flex justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">{g.brand}</span>
                    <span className="text-[10px] font-mono text-slate-400">{g.list.length}</span>
                  </div>
                  <div className="p-1.5 space-y-1">
                    {g.list.map((m) => {
                      const active = m.key === selectedKey;
                      const n = countByModel.get(m.key) || 0;
                      return (
                        <button
                          key={m.key}
                          onClick={() => setSelectedKey(m.key)}
                          className={cn(
                            "w-full text-left rounded-lg border px-2.5 py-2 flex items-center gap-2.5 transition-colors",
                            active ? "border-blue-300 bg-blue-50/70 dark:border-blue-500/50 dark:bg-blue-500/10" : "border-transparent hover:bg-slate-50 dark:hover:bg-slate-800/60"
                          )}
                        >
                          <div className="min-w-0 flex-1">
                            <div className={cn("font-semibold text-[12px] truncate", active ? "text-blue-900 dark:text-blue-200" : "text-slate-900 dark:text-slate-100")}>{m.model}</div>
                            <div className="text-[10px] text-slate-500 truncate">
                              {m.has_machines ? L(`${m.machines_count} ta texnika`, `${m.machines_count} ед.`) : L("Parkda yo'q", "Нет в парке")}
                            </div>
                          </div>
                          {n > 0 ? (
                            <Badge variant="outline" className="text-[10px] font-mono border-emerald-200 text-emerald-700 dark:border-emerald-500/30 dark:text-emerald-300">{n}</Badge>
                          ) : (
                            <Badge variant="outline" className="text-[9px] border-amber-200 text-amber-700 dark:border-amber-500/30 dark:text-amber-300">{L("Bo'sh", "Пусто")}</Badge>
                          )}
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          </aside>
        )}

        {/* ═══════ O'NG: jadval ═══════ */}
        <section className="flex-1 min-w-0 min-h-[360px] lg:min-h-0 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-xs flex flex-col overflow-hidden">
          <div className="shrink-0 p-3 border-b border-slate-100 dark:border-slate-800 flex flex-col md:flex-row md:items-center gap-2 justify-between">
            <div className="min-w-0">
              {tab === "models" ? (
                currentModel && (
                  <>
                    <div className="font-bold text-[14px] text-slate-900 dark:text-slate-100 truncate">{currentModel.manufacturer} {currentModel.model}</div>
                    <div className="text-[11px] text-slate-500 truncate">
                      {currentModel.garage_numbers.length
                        ? `${L("Garaj", "Гараж")}: ${currentModel.garage_numbers.join(", ")}`
                        : L("Parkda bu modeldagi texnika yo'q", "В парке нет техники этой модели")}
                    </div>
                  </>
                )
              ) : (
                <div className="font-bold text-[14px] text-slate-900 dark:text-slate-100">{L("Umumiy katalog", "Общий каталог")}</div>
              )}
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <div className="relative">
                <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
                <Input value={itemSearch} onChange={(e) => setItemSearch(e.target.value)} placeholder={L("Nomi, brend, katalog №...", "Название, бренд, кат. №...")} className="pl-9 h-9 w-[220px] text-[12px]" />
              </div>
              <Select value={typeFilter} onValueChange={(v) => setTypeFilter(v as ConsumableType | "all")}>
                <SelectTrigger className="h-9 w-[120px] text-[12px]"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">{L("Barcha turlar", "Все типы")}</SelectItem>
                  {(Object.keys(TYPES) as ConsumableType[]).map((k) => <SelectItem key={k} value={k}>{TYPES[k].label}</SelectItem>)}
                </SelectContent>
              </Select>
              {tab === "models" && currentModel && (
                <Button variant="outline" onClick={() => setLinkDialog({ presetModelKeys: [currentModel.key] })} className="h-9 text-xs font-semibold text-blue-600 border-blue-200 dark:border-blue-500/30">
                  <LinkIcon className="size-3.5 mr-1.5" /> {L("Katalogdan qo'shish", "Добавить из каталога")}
                </Button>
              )}
            </div>
          </div>

          <div className="flex-1 min-h-0 overflow-auto">
            {tab === "models" ? (
              modelRows.length === 0 ? (
                <div className="p-12 text-center text-slate-400 text-[12px] space-y-2">
                  <PackageIcon className="size-8 mx-auto text-slate-300" />
                  <div>{L("Bu modelga hali ehtiyot qism biriktirilmagan.", "К этой модели ещё не привязаны позиции.")}</div>
                </div>
              ) : (
                <table className="w-full text-left">
                  <thead className="sticky top-0 bg-slate-50 dark:bg-slate-800 text-[10px] uppercase tracking-wider text-slate-500 z-10">
                    <tr>
                      <th className="py-2.5 px-4">{L("Nomi", "Наименование")}</th>
                      <th className="py-2.5 px-4">{L("Brend", "Бренд")}</th>
                      <th className="py-2.5 px-4">{L("Katalog №", "Каталожный №")}</th>
                      <th className="py-2.5 px-4 text-center">{L("Miqdori", "Кол-во")}</th>
                      <th className="py-2.5 px-4 text-center">{L("Davriylik", "Интервал")}</th>
                      <th className="py-2.5 px-4 text-center">{L("Boshqa modellar", "Др. модели")}</th>
                      <th className="py-2.5 px-4" />
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {modelRows.map((row) => {
                      const otherModels = new Set(row.item.models.map((l) => l.model_key)).size - 1;
                      return (
                        <tr key={row.link.id} className="group hover:bg-slate-50/60 dark:hover:bg-slate-800/40">
                          <td className="py-2.5 px-4">
                            <div className="flex items-center gap-2">{typeBadge(row.item.consumable_type)}<span className="font-semibold text-slate-900 dark:text-slate-100">{row.item.name}</span></div>
                            {row.item.used_in_reglament_works > 0 && (
                              <div className="text-[10px] text-indigo-600 dark:text-indigo-300 mt-1 flex items-center gap-1"><BookOpenIcon className="size-3" /> {L("Reglamentda ishlatilgan", "Используется в регламенте")}</div>
                            )}
                          </td>
                          <td className="py-2.5 px-4">{brandCell(row.item)}</td>
                          <td className="py-2.5 px-4">{pnCell(row.item)}</td>
                          <td className="py-2.5 px-4 text-center font-mono font-bold text-slate-800 dark:text-slate-200">{row.link.quantity} <span className="font-normal text-[11px] text-slate-500">{row.item.unit}</span></td>
                          <td className="py-2.5 px-4 text-center"><Badge variant="outline" className="font-mono text-[11px]">{row.link.interval_hours} {L("soat", "ч")}</Badge></td>
                          <td className="py-2.5 px-4 text-center text-[11px] text-slate-500">{otherModels > 0 ? `+${otherModels}` : "—"}</td>
                          <td className="py-2.5 px-4">
                            <div className="flex justify-end gap-1 opacity-60 group-hover:opacity-100">
                              <Button size="icon" variant="ghost" className="h-8 w-8" title={L("Miqdor / davriylik", "Кол-во / интервал")} onClick={() => setEditLink(row)}><PencilIcon className="size-4" /></Button>
                              <Button size="icon" variant="ghost" className="h-8 w-8" title={L("Boshqa modellarga ham", "Привязать к др. моделям")} onClick={() => setLinkDialog({ item: row.item })}><LinkIcon className="size-4" /></Button>
                              <Button size="icon" variant="ghost" className="h-8 w-8 hover:text-rose-600" title={L("Modeldan uzish", "Отвязать")} onClick={() => unlink(row)}><UnlinkIcon className="size-4" /></Button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              )
            ) : (
              <table className="w-full text-left">
                <thead className="sticky top-0 bg-slate-50 dark:bg-slate-800 text-[10px] uppercase tracking-wider text-slate-500 z-10">
                  <tr>
                    <th className="py-2.5 px-4">{L("Nomi", "Наименование")}</th>
                    <th className="py-2.5 px-4">{L("Brend", "Бренд")}</th>
                      <th className="py-2.5 px-4">{L("Katalog №", "Каталожный №")}</th>
                    <th className="py-2.5 px-4 text-center">{L("Birlik", "Ед.")}</th>
                    <th className="py-2.5 px-4">{L("Modellar", "Модели")}</th>
                    <th className="py-2.5 px-4" />
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {catalogRows.map((item) => {
                    const names = [...new Map(item.models.map((l) => [l.model_key, `${l.manufacturer} ${l.model}`])).values()];
                    return (
                      <tr key={item.id} className="group hover:bg-slate-50/60 dark:hover:bg-slate-800/40 align-top">
                        <td className="py-2.5 px-4">
                          <div className="flex items-center gap-2">{typeBadge(item.consumable_type)}<span className="font-semibold text-slate-900 dark:text-slate-100">{item.name}</span></div>
                          {item.used_in_reglament_works > 0 && (
                            <div className="text-[10px] text-indigo-600 dark:text-indigo-300 mt-1">{L(`${item.used_in_reglament_works} ta reglament punktida`, `в ${item.used_in_reglament_works} пунктах регламента`)}</div>
                          )}
                        </td>
                        <td className="py-2.5 px-4">{brandCell(item)}</td>
                        <td className="py-2.5 px-4">{pnCell(item)}</td>
                        <td className="py-2.5 px-4 text-center text-[12px]">{item.unit}</td>
                        <td className="py-2.5 px-4">
                          {names.length === 0 ? (
                            <span className="text-[11px] italic text-amber-600">{L("Hech qaysi modelga biriktirilmagan", "Не привязан ни к одной модели")}</span>
                          ) : (
                            <div className="flex flex-wrap gap-1 max-w-[420px]">
                              {names.slice(0, 6).map((n) => <span key={n} className="text-[10px] bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 rounded border border-slate-200 dark:border-slate-700">{n}</span>)}
                              {names.length > 6 && <span className="text-[10px] text-slate-500 px-1">+{names.length - 6}</span>}
                            </div>
                          )}
                        </td>
                        <td className="py-2.5 px-4">
                          <div className="flex justify-end gap-1 opacity-60 group-hover:opacity-100">
                            <Button size="icon" variant="ghost" className="h-8 w-8" title={L("Modellarga biriktirish", "Привязать к моделям")} onClick={() => setLinkDialog({ item })}><LinkIcon className="size-4" /></Button>
                            <Button size="icon" variant="ghost" className="h-8 w-8" title={L("Tahrirlash", "Редактировать")} onClick={() => setItemDialog({ edit: item })}><PencilIcon className="size-4" /></Button>
                            <Button
                              size="icon" variant="ghost" className="h-8 w-8 hover:text-rose-600"
                              disabled={item.used_in_reglament_works > 0}
                              title={item.used_in_reglament_works > 0 ? L("Reglamentda ishlatilgan — o'chirib bo'lmaydi", "Используется в регламенте") : L("O'chirish", "Удалить")}
                              onClick={() => removeItem(item)}
                            ><Trash2Icon className="size-4" /></Button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        </section>
      </div>

      {/* ═══════ DIALOGLAR ═══════ */}
      {itemDialog && (
        <ItemDialog
          L={L} types={TYPES} models={models} edit={itemDialog.edit} presetModelKeys={itemDialog.presetModelKeys || []}
          onClose={() => setItemDialog(null)}
          onSaved={async (msg) => { setItemDialog(null); showOk(msg); await load(true); }}
          onError={showError}
        />
      )}
      {linkDialog && (
        <LinkDialog
          L={L} types={TYPES} models={models} catalog={catalog} item={linkDialog.item} presetModelKeys={linkDialog.presetModelKeys || []}
          onClose={() => setLinkDialog(null)}
          onSaved={async (msg) => { setLinkDialog(null); showOk(msg); await load(true); }}
          onError={showError}
        />
      )}
      {editLink && (
        <EditLinkDialog
          L={L} row={editLink}
          onClose={() => setEditLink(null)}
          onSaved={async () => { setEditLink(null); showOk(L("Saqlandi", "Сохранено")); await load(true); }}
          onError={showError}
        />
      )}
      {confirm && (
        <Dialog open onOpenChange={() => setConfirm(null)}>
          <DialogContent className="max-w-sm rounded-2xl p-6 text-center">
            <AlertCircleIcon className="size-10 mx-auto text-rose-500 mb-2" />
            <DialogTitle className="text-[15px] font-bold">{confirm.title}</DialogTitle>
            <DialogDescription className="text-[13px] mt-2">{confirm.text}</DialogDescription>
            <div className="flex gap-3 mt-5">
              <Button variant="outline" className="flex-1" onClick={() => setConfirm(null)}>{L("Bekor qilish", "Отмена")}</Button>
              <Button
                className="flex-1 bg-rose-600 hover:bg-rose-700 text-white"
                onClick={async () => {
                  try { await confirm.action(); setConfirm(null); await load(true); } catch (e) { setConfirm(null); showError(e); }
                }}
              >{L("Tasdiqlash", "Подтвердить")}</Button>
            </div>
          </DialogContent>
        </Dialog>
      )}
    </div>
  );
}

/* ═══════════════ MODELLARNI KO'P TANLASH ═══════════════ */
function ModelMultiSelect({
  L, models, value, onChange,
}: {
  L: (uz: string, ru: string) => string;
  models: ModelEntry[];
  value: string[];
  onChange: (keys: string[]) => void;
}) {
  const [q, setQ] = useState("");
  const selected = new Set(value);
  const list = models
    .filter((m) => !q.trim() || `${m.manufacturer} ${m.model}`.toLowerCase().includes(q.trim().toLowerCase()))
    .sort((a, b) => `${a.manufacturer} ${a.model}`.localeCompare(`${b.manufacturer} ${b.model}`, undefined, { numeric: true }));
  const toggle = (k: string) => {
    const next = new Set(selected);
    if (next.has(k)) next.delete(k); else next.add(k);
    onChange([...next]);
  };
  return (
    <div className="border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
      <div className="p-2 border-b border-slate-100 dark:border-slate-800 flex items-center gap-2">
        <SearchIcon className="size-3.5 text-slate-400" />
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={L("Modelni qidirish...", "Поиск модели...")} className="flex-1 bg-transparent outline-none text-[12px]" />
        <span className="text-[10px] font-mono text-blue-600">{value.length} {L("ta tanlandi", "выбрано")}</span>
      </div>
      <div className="max-h-48 overflow-y-auto p-1">
        {list.map((m) => (
          <label key={m.key} className="flex items-center gap-2 px-2 py-1.5 rounded hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer text-[12px]">
            <span className={cn("size-4 rounded border flex items-center justify-center shrink-0", selected.has(m.key) ? "bg-blue-600 border-blue-600 text-white" : "border-slate-300 dark:border-slate-600")}>
              {selected.has(m.key) && <CheckIcon className="size-3" />}
            </span>
            <input type="checkbox" className="hidden" checked={selected.has(m.key)} onChange={() => toggle(m.key)} />
            <span className="flex-1">{m.manufacturer} <strong>{m.model}</strong></span>
            {m.machines_count > 0 && <span className="text-[10px] text-slate-400">{m.machines_count} {L("ta", "ед.")}</span>}
          </label>
        ))}
      </div>
    </div>
  );
}

/** Davriylik reglament bo'limlari bilan bir xil ro'yxatdan bo'lishi kerak (backend ham tekshiradi). */
const intervalErr = (L: (uz: string, ru: string) => string, v: string) =>
  isValidInterval(Number(v)) ? "" : L(
    `Davriylik ruxsat etilganlardan biri bo'lishi kerak: ${ALLOWED_INTERVALS.join(", ")}`,
    `Интервал должен быть одним из: ${ALLOWED_INTERVALS.join(", ")}`
  );

function IntervalField({ L, value, onChange }: { L: (uz: string, ru: string) => string; value: string; onChange: (v: string) => void }) {
  const bad = value !== "" && !isValidInterval(Number(value));
  return (
    <div className="space-y-1.5">
      <Input type="number" min={1} value={value} onChange={(e) => onChange(e.target.value)} placeholder={L("Soat", "Часы")}
        className={cn("h-9", bad && "border-rose-400 focus-visible:ring-rose-400")} />
      {bad && <p className="text-[10px] text-rose-600 leading-tight">{L("Bunday davriylik reglamentda yo'q", "Такого интервала нет в регламенте")}</p>}
      <div className="flex flex-wrap gap-1">
        {QUICK_INTERVALS.map((h) => (
          <button key={h} type="button" onClick={() => onChange(String(h))}
            className={cn("px-1.5 py-0.5 rounded border text-[10px] font-mono", value === String(h) ? "bg-blue-600 text-white border-blue-600" : "border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300")}>
            {h}
          </button>
        ))}
      </div>
    </div>
  );
}

const toRefs = (models: ModelEntry[], keys: string[]) =>
  models.filter((m) => keys.includes(m.key)).map((m) => ({ manufacturer: m.manufacturer, model: m.model }));

/* ═══════════════ YANGI QISM / TAHRIRLASH ═══════════════ */
function ItemDialog({
  L, types, models, edit, presetModelKeys, onClose, onSaved, onError,
}: {
  L: (uz: string, ru: string) => string;
  types: Record<ConsumableType, { label: string; cls: string }>;
  models: ModelEntry[];
  edit?: CatalogItem;
  presetModelKeys: string[];
  onClose: () => void;
  onSaved: (msg: string) => Promise<void>;
  onError: (e: any) => void;
}) {
  const [name, setName] = useState(edit?.name || "");
  const [type, setType] = useState<ConsumableType>(edit?.consumable_type || "oil");
  const [brand, setBrand] = useState(edit?.brand || "");
  const [pn, setPn] = useState(edit?.part_number || "");
  const [unit, setUnit] = useState(edit?.unit || "litr");
  const [modelKeys, setModelKeys] = useState<string[]>(presetModelKeys);
  const [qty, setQty] = useState("1");
  const [intervalHours, setIntervalHours] = useState("250");
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (name.trim().length < 2) return setErr(L("Nomi kamida 2 ta belgi", "Название минимум 2 символа"));
    if (!edit && modelKeys.length && (!(Number(intervalHours) > 0) || !(Number(qty) > 0))) return setErr(L("Miqdor va davriylikni kiriting", "Укажите количество и интервал"));
    if (!edit && modelKeys.length && intervalErr(L, intervalHours)) return setErr(intervalErr(L, intervalHours));
    setSaving(true); setErr("");
    try {
      const base = { name: name.trim(), consumable_type: type, brand: brand.trim() || null, part_number: pn.trim() || null, unit };
      if (edit) {
        await api.patch(`/api/consumables/catalog/${edit.id}`, base);
        await onSaved(L("Qism yangilandi — barcha modellarda o'zgardi", "Позиция обновлена во всех моделях"));
      } else {
        await api.post("/api/consumables/catalog", {
          ...base,
          models: toRefs(models, modelKeys),
          quantity: Number(qty) || 1,
          interval_hours: modelKeys.length ? Number(intervalHours) : null,
        });
        await onSaved(L("Qism katalogga qo'shildi", "Позиция добавлена в каталог"));
      }
    } catch (e: any) {
      setErr(e?.message || "Xato");
      onError(e);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-lg rounded-2xl p-6 max-h-[90vh] overflow-y-auto">
        <form onSubmit={submit} className="space-y-4">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2 text-[16px]"><PackageIcon className="size-5 text-blue-600" />
              {edit ? L("Qismni tahrirlash", "Редактирование позиции") : L("Yangi ehtiyot qism", "Новая позиция")}
            </DialogTitle>
            {!edit && <DialogDescription className="text-[12px]">{L("Agar xuddi shunday qism katalogda bo'lsa, yangi nusxa yaratilmaydi — mavjudi tanlangan modellarga biriktiriladi.", "Если такая позиция уже есть, копия не создаётся — существующая привязывается к моделям.")}</DialogDescription>}
          </DialogHeader>
          <div className="grid grid-cols-2 gap-3">
            <div className="col-span-2"><Label className="text-[12px] mb-1 block">{L("Nomi", "Наименование")} *</Label><Input value={name} onChange={(e) => setName(e.target.value)} className="h-9" autoFocus /></div>
            <div>
              <Label className="text-[12px] mb-1 block">{L("Turi", "Тип")}</Label>
              <Select value={type} onValueChange={(v) => setType(v as ConsumableType)}>
                <SelectTrigger className="h-9"><SelectValue /></SelectTrigger>
                <SelectContent>{(Object.keys(types) as ConsumableType[]).map((k) => <SelectItem key={k} value={k}>{types[k].label}</SelectItem>)}</SelectContent>
              </Select>
            </div>
            <div>
              <Label className="text-[12px] mb-1 block">{L("O'lchov birligi", "Ед. изм.")}</Label>
              <Select value={unit} onValueChange={setUnit}>
                <SelectTrigger className="h-9"><SelectValue /></SelectTrigger>
                <SelectContent>{[...new Set([...UNITS, unit])].map((u) => <SelectItem key={u} value={u}>{u}</SelectItem>)}</SelectContent>
              </Select>
            </div>
            <div>
              <Label className="text-[12px] mb-1 block">{L("Qism brendi", "Бренд запчасти")}</Label>
              <Input value={brand} onChange={(e) => setBrand(e.target.value)} placeholder={L("Masalan: Fleetguard (ixtiyoriy)", "Напр.: Fleetguard (необяз.)")} className="h-9" />
            </div>
            <div>
              <Label className="text-[12px] mb-1 block">{L("Katalog raqami", "Каталожный №")}</Label>
              <Input value={pn} onChange={(e) => setPn(e.target.value)} placeholder={L("Ixtiyoriy", "Необязательно")} className="h-9 font-mono" />
            </div>
            <p className="col-span-2 text-[11px] text-slate-400 -mt-1">
              {L("Brend va katalog raqami — ehtiyot qismning o'ziniki (texnika markasi emas). Bo'sh qoldirib, keyin tahrirlashda kiritish mumkin.",
                 "Бренд и каталожный № — самой запчасти (не марка техники). Можно оставить пустыми и заполнить позже.")}
            </p>
          </div>

          {edit ? (
            <p className="text-[11px] text-slate-500 bg-slate-50 dark:bg-slate-800 rounded-lg p-2.5">
              {L(`O'zgarish shu qism biriktirilgan barcha ${new Set(edit.models.map((l) => l.model_key)).size} ta modelda va reglament punktlarida ko'rinadi.`, `Изменение отразится во всех моделях и пунктах регламента.`)}
            </p>
          ) : (
            <div className="space-y-2 border-t border-slate-100 dark:border-slate-800 pt-3">
              <Label className="text-[12px] block">{L("Qaysi modellarga biriktirilsin (bir nechtasini tanlash mumkin)", "Привязать к моделям (можно несколько)")}</Label>
              <ModelMultiSelect L={L} models={models} value={modelKeys} onChange={setModelKeys} />
              {modelKeys.length > 0 && (
                <div className="grid grid-cols-2 gap-3">
                  <div><Label className="text-[12px] mb-1 block">{L("Miqdori", "Количество")} ({unit})</Label><Input type="number" step="0.01" min="0" value={qty} onChange={(e) => setQty(e.target.value)} className="h-9" /></div>
                  <div><Label className="text-[12px] mb-1 block">{L("Davriylik (soat)", "Интервал (ч)")}</Label><IntervalField L={L} value={intervalHours} onChange={setIntervalHours} /></div>
                </div>
              )}
            </div>
          )}

          {err && <div className="text-[12px] text-rose-600 bg-rose-50 dark:bg-rose-500/10 rounded p-2">{err}</div>}
          <DialogFooter>
            <Button type="button" variant="outline" onClick={onClose}>{L("Bekor qilish", "Отмена")}</Button>
            <Button type="submit" disabled={saving} className="bg-blue-600 hover:bg-blue-700 text-white min-w-[120px]">
              {saving ? <Loader2 className="size-4 animate-spin mr-1.5" /> : <SaveIcon className="size-4 mr-1.5" />}{L("Saqlash", "Сохранить")}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

/* ═══════════════ MODELLARGA BIRIKTIRISH ═══════════════ */
function LinkDialog({
  L, types, models, catalog, item, presetModelKeys, onClose, onSaved, onError,
}: {
  L: (uz: string, ru: string) => string;
  types: Record<ConsumableType, { label: string; cls: string }>;
  models: ModelEntry[];
  catalog: CatalogItem[];
  item?: CatalogItem;
  presetModelKeys: string[];
  onClose: () => void;
  onSaved: (msg: string) => Promise<void>;
  onError: (e: any) => void;
}) {
  const [itemId, setItemId] = useState<number | null>(item?.id ?? null);
  const [q, setQ] = useState("");
  const [modelKeys, setModelKeys] = useState<string[]>(presetModelKeys);
  const [qty, setQty] = useState("1");
  const [intervalHours, setIntervalHours] = useState("250");
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState("");
  const chosen = catalog.find((c) => c.id === itemId) || null;
  const already = new Set(chosen?.models.map((l) => l.model_key) || []);

  const list = catalog
    .filter((c) => !q.trim() || `${c.name} ${c.brand || ""} ${c.part_number || ""}`.toLowerCase().includes(q.trim().toLowerCase()))
    .slice(0, 80);

  const submit = async () => {
    if (!chosen) return setErr(L("Katalogdan qismni tanlang", "Выберите позицию"));
    if (!modelKeys.length) return setErr(L("Kamida bitta modelni tanlang", "Выберите хотя бы одну модель"));
    if (!(Number(qty) > 0) || !(Number(intervalHours) > 0)) return setErr(L("Miqdor va davriylikni kiriting", "Укажите количество и интервал"));
    if (intervalErr(L, intervalHours)) return setErr(intervalErr(L, intervalHours));
    setSaving(true); setErr("");
    try {
      await api.post(`/api/consumables/catalog/${chosen.id}/links`, {
        models: toRefs(models, modelKeys), quantity: Number(qty), interval_hours: Number(intervalHours),
      });
      await onSaved(L(`"${chosen.name}" ${modelKeys.length} ta modelga biriktirildi`, `"${chosen.name}" привязан к ${modelKeys.length} моделям`));
    } catch (e: any) {
      setErr(e?.message || "Xato"); onError(e);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-lg rounded-2xl p-6 max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-[16px]"><LinkIcon className="size-5 text-blue-600" />{L("Modellarga biriktirish", "Привязка к моделям")}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          {item ? (
            <div className="rounded-lg border border-slate-200 dark:border-slate-700 p-2.5 text-[12px]">
              <div className="font-semibold">{item.name}</div>
              <div className="text-slate-500">{[item.brand, item.part_number].filter(Boolean).join(" · ") || "—"}</div>
            </div>
          ) : (
            <div className="space-y-1.5">
              <Label className="text-[12px] block">{L("Katalogdan qism", "Позиция из каталога")}</Label>
              <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder={L("Qidirish...", "Поиск...")} className="h-9" />
              <div className="max-h-44 overflow-y-auto border border-slate-200 dark:border-slate-700 rounded-lg divide-y divide-slate-100 dark:divide-slate-800">
                {list.map((c) => (
                  <button key={c.id} type="button" onClick={() => { setItemId(c.id); setQty("1"); }}
                    className={cn("w-full text-left px-2.5 py-1.5 text-[12px] flex items-center gap-2", c.id === itemId ? "bg-blue-50 dark:bg-blue-500/10" : "hover:bg-slate-50 dark:hover:bg-slate-800")}>
                    <Badge variant="outline" className={cn("text-[9px] px-1 py-0", types[c.consumable_type]?.cls)}>{types[c.consumable_type]?.label}</Badge>
                    <span className="flex-1 truncate">{c.name}</span>
                    <span className="text-[10px] text-slate-400 truncate max-w-[120px]">{[c.brand, c.part_number].filter(Boolean).join(" · ")}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="space-y-1.5">
            <Label className="text-[12px] block">{L("Modellar", "Модели")}</Label>
            <ModelMultiSelect L={L} models={models} value={modelKeys} onChange={setModelKeys} />
            {chosen && modelKeys.some((k) => already.has(k)) && (
              <p className="text-[11px] text-amber-600">{L("Ba'zi modellarda bu qism allaqachon bor — shu davriylikda bo'lsa, faqat miqdori yangilanadi.", "В некоторых моделях позиция уже есть — при том же интервале обновится только количество.")}</p>
            )}
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><Label className="text-[12px] mb-1 block">{L("Miqdori", "Количество")}{chosen ? ` (${chosen.unit})` : ""}</Label><Input type="number" step="0.01" min="0" value={qty} onChange={(e) => setQty(e.target.value)} className="h-9" /></div>
            <div><Label className="text-[12px] mb-1 block">{L("Davriylik (soat)", "Интервал (ч)")}</Label><IntervalField L={L} value={intervalHours} onChange={setIntervalHours} /></div>
          </div>
          {err && <div className="text-[12px] text-rose-600 bg-rose-50 dark:bg-rose-500/10 rounded p-2">{err}</div>}
        </div>
        <DialogFooter className="mt-4">
          <Button variant="outline" onClick={onClose}>{L("Bekor qilish", "Отмена")}</Button>
          <Button onClick={submit} disabled={saving} className="bg-blue-600 hover:bg-blue-700 text-white min-w-[120px]">
            {saving ? <Loader2 className="size-4 animate-spin mr-1.5" /> : <LinkIcon className="size-4 mr-1.5" />}{L("Biriktirish", "Привязать")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

/* ═══════════════ MODELDAGI MIQDOR / DAVRIYLIK ═══════════════ */
function EditLinkDialog({
  L, row, onClose, onSaved, onError,
}: {
  L: (uz: string, ru: string) => string;
  row: ModelRow;
  onClose: () => void;
  onSaved: () => Promise<void>;
  onError: (e: any) => void;
}) {
  const [qty, setQty] = useState(String(row.link.quantity));
  const [intervalHours, setIntervalHours] = useState(String(row.link.interval_hours));
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState("");
  const submit = async () => {
    if (!(Number(qty) > 0) || !(Number(intervalHours) > 0)) return setErr(L("Miqdor va davriylikni kiriting", "Укажите количество и интервал"));
    if (intervalErr(L, intervalHours)) return setErr(intervalErr(L, intervalHours));
    setSaving(true); setErr("");
    try {
      await api.patch(`/api/consumables/links/${row.link.id}`, { quantity: Number(qty), interval_hours: Number(intervalHours) });
      await onSaved();
    } catch (e: any) {
      setErr(e?.message || "Xato");
      onError(e);
    } finally {
      setSaving(false);
    }
  };
  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-sm rounded-2xl p-6">
        <DialogHeader>
          <DialogTitle className="text-[15px]">{row.item.name}</DialogTitle>
          <DialogDescription className="text-[12px]">{row.link.manufacturer} {row.link.model}</DialogDescription>
        </DialogHeader>
        <div className="grid grid-cols-2 gap-3 mt-2">
          <div><Label className="text-[12px] mb-1 block">{L("Miqdori", "Количество")} ({row.item.unit})</Label><Input type="number" step="0.01" min="0" value={qty} onChange={(e) => setQty(e.target.value)} className="h-9" /></div>
          <div><Label className="text-[12px] mb-1 block">{L("Davriylik (soat)", "Интервал (ч)")}</Label><IntervalField L={L} value={intervalHours} onChange={setIntervalHours} /></div>
        </div>
        {err && <div className="text-[12px] text-rose-600 bg-rose-50 dark:bg-rose-500/10 rounded p-2 mt-2">{err}</div>}
        <DialogFooter className="mt-4">
          <Button variant="outline" onClick={onClose}>{L("Bekor qilish", "Отмена")}</Button>
          <Button onClick={submit} disabled={saving} className="bg-blue-600 hover:bg-blue-700 text-white">
            {saving ? <Loader2 className="size-4 animate-spin mr-1.5" /> : <SaveIcon className="size-4 mr-1.5" />}{L("Saqlash", "Сохранить")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
