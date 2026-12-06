"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArchiveIcon, InfoIcon, ListChecksIcon, Loader2, PencilIcon, PlusIcon,
  RotateCcwIcon, SaveIcon, ShieldCheckIcon, UserCheckIcon, WrenchIcon,
  CheckCircle2Icon, XCircleIcon, AlertTriangleIcon,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import type { ReasonCategory, ReasonKind, WorkReason } from "@/components/reason-select";
import { useI18nTheme } from "@/lib/i18n-theme";

export function ReasonsSection() {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [items, setItems] = useState<WorkReason[]>([]);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState<ReasonCategory>("worker");

  const [modal, setModal] = useState<{ open: boolean; kind?: ReasonKind; edit?: WorkReason }>({ open: false });
  const [name, setName] = useState("");
  const [saving, setSaving] = useState(false);
  const [busyId, setBusyId] = useState<number | null>(null);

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

  const CATEGORIES = useMemo(() => [
    { key: "worker" as ReasonCategory, label: t("rs_cat_worker"), hint: t("rs_cat_worker_hint"), icon: WrenchIcon },
    { key: "master" as ReasonCategory, label: t("rs_cat_master"), hint: t("rs_cat_master_hint"), icon: UserCheckIcon },
    { key: "tn" as ReasonCategory, label: t("rs_cat_tn"), hint: t("rs_cat_tn_hint"), icon: ShieldCheckIcon },
  ], [t]);

  const KIND_META: Record<ReasonKind, { title: string; sub: string; badgeClass: string; badgeLabel: string }> = useMemo(() => ({
    not_done: {
      title: t("rs_kind_not_done_title"),
      sub: t("rs_kind_not_done_sub"),
      badgeClass: "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-800",
      badgeLabel: t("rs_kind_not_done_badge"),
    },
    rejected: {
      title: t("rs_kind_rejected_title"),
      sub: t("rs_kind_rejected_sub"),
      badgeClass: "bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 border-rose-200 dark:border-rose-800",
      badgeLabel: t("rs_kind_rejected_badge"),
    },
  }), [t]);

  const KINDS_BY_CATEGORY: Record<ReasonCategory, ReasonKind[]> = {
    worker: ["not_done"],
    master: ["not_done", "rejected"],
    tn: ["rejected"],
  };

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setItems((await api.get<WorkReason[]>("/api/reasons?active_only=false")) || []);
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message || tr("Sabablarni yuklab bo'lmadi", "Не удалось загрузить причины"));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const countByCategory = useMemo(() => {
    const m: Record<string, number> = {};
    items.forEach((r) => {
      if (r.is_active) m[r.category] = (m[r.category] || 0) + 1;
    });
    return m;
  }, [items]);

  const openAdd = (kind: ReasonKind) => {
    setName("");
    setModal({ open: true, kind });
  };

  const openEdit = (r: WorkReason) => {
    setName(r.name);
    setModal({ open: true, kind: r.kind, edit: r });
  };

  const closeModal = () => setModal({ open: false });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const clean = name.trim();
    if (clean.length < 2) {
      return showNotice("warning", tr("Diqqat", "Внимание"), t("rs_err_min_length"));
    }

    setSaving(true);
    try {
      if (modal.edit) {
        await api.patch(`/api/reasons/${modal.edit.id}`, { name: clean });
      } else {
        await api.post("/api/reasons", { category, kind: modal.kind, name: clean });
      }
      closeModal();
      await load();
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Sabab muvaffaqiyatli saqlandi.", "Причина успешно сохранена."));
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message || tr("Saqlab bo'lmadi", "Не удалось сохранить"));
    } finally {
      setSaving(false);
    }
  };

  const toggleActive = async (r: WorkReason) => {
    if (r.is_active && !confirm(`"${r.name}" ${t("rs_confirm_deactivate")}`)) return;
    setBusyId(r.id);
    try {
      await api.patch(`/api/reasons/${r.id}`, { is_active: !r.is_active });
      await load();
      showNotice("success", tr("Yangilandi", "Обновлено"), tr("Sabab holati o'zgartirildi.", "Статус причины успешно изменен."));
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка"));
    } finally {
      setBusyId(null);
    }
  };

  const currentCat = CATEGORIES.find((c) => c.key === category)!;

  return (
    <Card className="flex flex-col overflow-hidden rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm text-xs">
      
      {/* HEADER */}
      <div className="border-b border-slate-100 dark:border-slate-800 p-4">
        <div className="flex items-center gap-2">
          <ListChecksIcon className="size-5 text-blue-600 dark:text-blue-400" />
          <h2 className="text-[15px] font-bold text-slate-900 dark:text-white leading-tight">
            {t("rs_title")}
          </h2>
        </div>
        <p className="mt-0.5 text-[12px] text-slate-500 dark:text-slate-400">
          {t("rs_sub")}
        </p>
      </div>

      {/* KATEGORIYALAR (TABS) */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 p-3">
        {CATEGORIES.map((c) => (
          <button
            key={c.key}
            type="button"
            onClick={() => setCategory(c.key)}
            className={cn(
              "flex items-center gap-2 rounded-lg px-4 py-2 text-[12.5px] font-bold outline-none transition-all",
              category === c.key
                ? "bg-white dark:bg-slate-800 text-slate-900 dark:text-white shadow-xs ring-1 ring-slate-200 dark:ring-slate-700"
                : "text-slate-500 dark:text-slate-400 hover:bg-white/70 dark:hover:bg-slate-800/60 hover:text-slate-800 dark:hover:text-slate-200"
            )}
          >
            <c.icon className={cn("size-4", category === c.key ? "text-blue-600 dark:text-blue-400" : "text-slate-400")} />
            <span>{c.label}</span>
            <span
              className={cn(
                "rounded-full px-1.5 py-0.2 font-mono text-[10px]",
                category === c.key 
                  ? "bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-200" 
                  : "bg-slate-200/70 dark:bg-slate-700/60 text-slate-500 dark:text-slate-400"
              )}
            >
              {countByCategory[c.key] || 0}
            </span>
          </button>
        ))}
      </div>

      {/* ESLATMA BANNERI */}
      <div className="mx-4 mt-4 flex items-start gap-2.5 rounded-xl border border-blue-100 dark:border-blue-900/60 bg-blue-50/60 dark:bg-blue-950/40 p-3 text-[11.5px] text-blue-900 dark:text-blue-300 leading-relaxed">
        <InfoIcon className="mt-0.5 size-4 shrink-0 text-blue-600 dark:text-blue-400" />
        <span>
          <strong className="text-blue-950 dark:text-white">{currentCat.label}:</strong> {currentCat.hint}. {t("rs_info_note")}
        </span>
      </div>

      {/* RO'YXATLAR */}
      <div className="space-y-4 p-4">
        {loading ? (
          <div className="py-12 text-center text-slate-400">
            <Loader2 className="mx-auto size-6 animate-spin text-blue-600 mb-2" />
            <span>{t("loading")}</span>
          </div>
        ) : (
          KINDS_BY_CATEGORY[category].map((kind) => {
            const list = items.filter((r) => r.category === category && r.kind === kind);
            const meta = KIND_META[kind];

            return (
              <div key={kind} className="overflow-hidden rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xs">
                
                {/* Bo'lim boshligi */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/60 px-4 py-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <Badge variant="outline" className={cn("text-[10px] font-bold px-2 py-0.5", meta.badgeClass)}>
                        {meta.badgeLabel}
                      </Badge>
                      <h3 className="truncate text-xs sm:text-[13px] font-bold text-slate-900 dark:text-white">{meta.title}</h3>
                    </div>
                    <p className="mt-0.5 text-[11px] text-slate-500 dark:text-slate-400">{meta.sub}</p>
                  </div>

                  <Button 
                    onClick={() => openAdd(kind)} 
                    className="h-8.5 shrink-0 bg-blue-600 px-3.5 text-xs font-bold text-white hover:bg-blue-700 shadow-xs flex items-center gap-1.5 self-start sm:self-auto"
                  >
                    <PlusIcon className="size-3.5" /> {t("rs_btn_add_reason")}
                  </Button>
                </div>

                {/* Sabablar ro'yxati */}
                {list.length === 0 ? (
                  <div className="py-10 text-center text-slate-400 dark:text-slate-500 text-xs">
                    {t("rs_empty_list")}
                  </div>
                ) : (
                  <ul className="divide-y divide-slate-100 dark:divide-slate-800">
                    {list.map((r, i) => (
                      <li
                        key={r.id}
                        className={cn(
                          "group flex items-center gap-3 px-4 py-2.5 transition-colors hover:bg-slate-50/80 dark:hover:bg-slate-800/50",
                          !r.is_active && "bg-slate-50/60 dark:bg-slate-800/30 opacity-70"
                        )}
                      >
                        <span className="w-6 shrink-0 text-center font-mono text-[11px] font-bold text-slate-400">
                          {i + 1}
                        </span>

                        <span
                          className={cn(
                            "min-w-0 flex-1 truncate text-xs font-semibold",
                            r.is_active ? "text-slate-900 dark:text-slate-100" : "text-slate-400 dark:text-slate-500 line-through"
                          )}
                        >
                          {r.name}
                        </span>

                        {r.is_active ? (
                          <Badge variant="outline" className="border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/60 px-2 text-[10px] font-semibold text-emerald-700 dark:text-emerald-300">
                            {t("rs_st_active")}
                          </Badge>
                        ) : (
                          <Badge variant="outline" className="border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 px-2 text-[10px] font-semibold text-slate-500 dark:text-slate-400">
                            {t("rs_st_inactive")}
                          </Badge>
                        )}

                        <div className="flex items-center gap-1 opacity-60 transition-opacity group-hover:opacity-100">
                          <Button
                            variant="ghost"
                            size="icon"
                            className="h-7 w-7 text-slate-400 hover:bg-blue-50 dark:hover:bg-slate-800 hover:text-blue-600 dark:hover:text-blue-400"
                            onClick={() => openEdit(r)}
                            title={t("rs_tip_edit")}
                          >
                            <PencilIcon className="size-3.5" />
                          </Button>

                          <Button
                            variant="ghost"
                            size="icon"
                            disabled={busyId === r.id}
                            className={cn(
                              "h-7 w-7 text-slate-400",
                              r.is_active 
                                ? "hover:bg-rose-50 dark:hover:bg-rose-950 hover:text-rose-600 dark:hover:text-rose-400" 
                                : "hover:bg-emerald-50 dark:hover:bg-emerald-950 hover:text-emerald-600 dark:hover:text-emerald-400"
                            )}
                            onClick={() => toggleActive(r)}
                            title={r.is_active ? t("rs_tip_deactivate") : t("rs_tip_activate")}
                          >
                            {busyId === r.id ? (
                              <Loader2 className="size-3.5 animate-spin" />
                            ) : r.is_active ? (
                              <ArchiveIcon className="size-3.5" />
                            ) : (
                              <RotateCcwIcon className="size-3.5" />
                            )}
                          </Button>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* MODAL: QO'SHISH / TAHRIRLASH (DARK MODE GA MOSLANGAN) */}
      {modal.open && modal.kind && (
        <Dialog open onOpenChange={(o) => !o && closeModal()}>
          <DialogContent className="max-w-md rounded-2xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
            <form onSubmit={submit}>
              <DialogHeader className="mb-4">
                <DialogTitle className="flex items-center gap-2 text-[15px] font-bold text-slate-900 dark:text-white">
                  <ListChecksIcon className="size-5 text-blue-600 dark:text-blue-400" />
                  {modal.edit ? t("rs_modal_edit_title") : t("rs_modal_add_title")}
                </DialogTitle>
                <DialogDescription asChild>
                  <div className="text-xs text-slate-500 dark:text-slate-400 pt-0.5">
                    {currentCat.label} · {KIND_META[modal.kind].title}
                  </div>
                </DialogDescription>
              </DialogHeader>

              <div className="space-y-2 py-2">
                <Label className="mb-1.5 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  {t("rs_name_label")}
                </Label>
                <Input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder={t("rs_name_placeholder")}
                  minLength={2}
                  maxLength={200}
                  required
                  autoFocus
                  className="h-10 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                />
                {modal.edit && (
                  <p className="text-[11px] text-slate-400 dark:text-slate-500">
                    {t("rs_modal_edit_hint")}
                  </p>
                )}
              </div>

              <DialogFooter className="mt-5 border-t border-slate-100 dark:border-slate-800 pt-3 flex items-center justify-end gap-2">
                <Button type="button" variant="outline" onClick={closeModal} className="h-9 text-xs">
                  {t("btn_cancel")}
                </Button>
                <Button
                  type="submit"
                  disabled={saving || name.trim().length < 2}
                  className="h-9 min-w-[110px] bg-blue-600 font-bold text-white hover:bg-blue-700 text-xs"
                >
                  {saving ? <Loader2 className="mr-1.5 size-3.5 animate-spin" /> : <SaveIcon className="mr-1.5 size-3.5" />}
                  {t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {/* MARKAZIY XABARLAR MODALI (ALERT O'RNIGA) */}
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

    </Card>
  );
}