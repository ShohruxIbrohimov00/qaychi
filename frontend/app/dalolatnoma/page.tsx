"use client";

import { useEffect, useState, useMemo, useCallback } from "react";
import {
  Loader2, SearchIcon, RefreshCwIcon, PrinterIcon, FileCheck, SparklesIcon,
  CheckCircle2Icon, XCircleIcon, AlertTriangleIcon,
  EyeIcon, SendIcon
} from "lucide-react";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { DatePicker } from "@/components/ui/date-picker";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { getSession } from "@/services/auth";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
export type ActStatus = 
  | "draft" 
  | "pending_master" 
  | "pending_chief" 
  | "pending_manager" 
  | "approved" 
  | "rejected";

export interface Approver {
  step: string;
  user_id: number;
  user_name?: string | null;
  at?: string | null;
}

export interface ActItemDetail {
  id: number;
  item_number: string;
  work_name: string;
  unit: string;
  norm_hours: number;
  result: "performed" | "not_performed" | "carried_over";
  worker_name?: string | null;
  worker_tabel_number?: string | null;
  is_carryover?: boolean;
  txk_type?: string;
}

export interface Act {
  id: number;
  act_number: string;
  act_date: string;
  shift_type: "day" | "night";
  machine_id: number;
  garage_number: string;
  machine_model?: string | null;
  txk_type: string;
  moto_hours: number;
  status: ActStatus;
  total_norm_hours: number;
  workers_count: number;
  unperformed_summary?: string | null;
  tn_vehicle_inspection?: string | null;
  is_final: boolean;
  revision_no: number;
  creator_name?: string | null;
  brigade_name?: string | null;
  approvals?: Approver[];
  items?: ActItemDetail[];
  tn_inspector_name?: string | null;
}

export interface ShiftWorker {
  id: number;
  full_name: string;
  tabel_number: string;
  profession: string;
}

export default function DalolatnomaPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uzText: string, ruText: string) => (locale === "ru" ? ruText : uzText);

  // ✅ 4 BOSQICHLI TOZA ZANJIR (UZ / RU)
  const STATUS_CONFIG: Record<ActStatus, { label: string; color: string }> = useMemo(() => ({
    draft: { 
      label: tr("1. Dastlabki holat", "1. Черновик (Draft)"), 
      color: "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-300 dark:border-slate-700",
    },
    pending_master: { 
      label: tr("2. TNB ustasi tekshiruvida", "2. На проверке мастера ОТК"), 
      color: "bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border-blue-300 dark:border-blue-800",
    },
    pending_chief: { 
      label: tr("3. Smena boshlig'ida", "3. У начальника смены"), 
      color: "bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border-amber-300 dark:border-amber-800",
    },
    pending_manager: { 
      label: tr("4. Bosh muhandis tasdig'ida", "4. На утверждении главного инженера"), 
      color: "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border-indigo-300 dark:border-indigo-800",
    },
    approved: { 
      label: tr("Rasman tasdiqlangan", "Официально утверждено"), 
      color: "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border-emerald-300 dark:border-emerald-800 font-bold",
    },
    rejected: { 
      label: tr("Qaytarilgan", "Возвращено"), 
      color: "bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border-rose-300 dark:border-rose-800",
    },
  }), [locale]);

  const [acts, setActs] = useState<Act[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [userRole, setUserRole] = useState<string>("master");
  const [currentUser, setCurrentUser] = useState<any>(null);

  const [selectedDate, setSelectedDate] = useState<Date | undefined>(new Date());
  const [selectedShift, setSelectedShift] = useState<"day" | "night">("day");
  const [search, setSearch] = useState("");

  const dateStr = useMemo(() => {
    const d = selectedDate || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }, [selectedDate]);

  const [selectedAct, setSelectedAct] = useState<Act | null>(null);
  const [actDetailLoading, setActDetailLoading] = useState(false);
  const [actionReason, setActionReason] = useState("");
  const [actionSubmitting, setActionSubmitting] = useState(false);

  const [blankModalOpen, setBlankModalOpen] = useState(false);
  const [blankActsDetailed, setBlankActsDetailed] = useState<Act[]>([]);
  const [blankLoading, setBlankLoading] = useState(false);
  const [shiftWorkers, setShiftWorkers] = useState<ShiftWorker[]>([]);

  // ═══════════════ MARKAZIY XABARNOMA STATE (ALERT O'RNIGA) ═══════════════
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
      setCurrentUser(s.user);
      setUserRole((s.user.role || "").toLowerCase());
    }
  }, []);

  const loadActs = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.get<Act[]>(`/api/acts?act_date=${dateStr}&shift_type=${selectedShift}`);
      setActs(data || []);
    } catch {
      setActs([]);
    } finally {
      setLoading(false);
    }
  }, [dateStr, selectedShift]);

  useEffect(() => {
    const initSync = async () => {
      try {
        const active = await api.get<any>("/api/shifts/current/active");
        if (active && active.status === "open") {
          const [y, m, d] = active.shift_date.split("-").map(Number);
          setSelectedDate(new Date(y, m - 1, d));
          setSelectedShift(active.shift_type);
        }
      } catch {}
    };
    initSync();
  }, []);

  useEffect(() => {
    loadActs();
  }, [loadActs]);

  // ✅ FAQAT USTA VA ADMIN SHAKLLANTIRA OLADI
  const handleForceGenerateActs = async () => {
    setGenerating(true);
    try {
      const res = await api.post<Act[]>(`/api/acts/generate-shift?act_date=${dateStr}&shift_type=${selectedShift}`, {});
      showNotice(
        "success",
        tr("Muvaffaqiyatli bajarildi!", "Успешно сформировано!"),
        tr(`${res?.length || 0} ta texnika uchun dalolatnomalar to'liq shakllantirildi.`, `Сформированы акты приёмки для ${res?.length || 0} ед. техники.`)
      );
      await loadActs();
    } catch (err: any) {
      showNotice(
        "error",
        tr("Shakllantirib bo'lmadi", "Не удалось сформировать"),
        err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка")
      );
    } finally {
      setGenerating(false);
    }
  };

  const openActDetail = async (act: Act) => {
    setActDetailLoading(true);
    setSelectedAct(act);
    setActionReason("");
    try {
      const detail = await api.get<Act>(`/api/acts/${act.id}`);
      setSelectedAct(detail);
    } catch (err) {
      console.error(err);
    } finally {
      setActDetailLoading(false);
    }
  };

  // ✅ TASDIQLASH VA QAYTARISH AMALLARI
  const handleActAction = async (action: "submit" | "approve" | "reject" | "reopen") => {
    if (!selectedAct) return;

    if (action === "reject" && (!actionReason.trim() || actionReason.trim().length < 3)) {
      return showNotice(
        "warning",
        tr("Diqqat!", "Внимание!"),
        tr("Qaytarish sababini batafsil kiritishingiz shart (kamida 3 ta belgi).", "Укажите причину возврата (не менее 3 символов).")
      );
    }

    setActionSubmitting(true);
    try {
      const payload: any = { action };
      
      if (action === "reject") {
        payload.reason = actionReason.trim();
      } else if (action === "reopen") {
        payload.reason = actionReason.trim() || tr("Bosh muhandis tomonidan qayta ko'rib chiqish uchun ochildi", "Открыто главным инженером для повторного рассмотрения");
      }

      await api.post(`/api/acts/${selectedAct.id}/action`, payload);
      
      showNotice(
        "success",
        tr("Tasdiqlandi!", "Согласовано!"),
        tr("Dalolatnoma keyingi bosqichga muvaffaqiyatli o'tkazildi.", "Акт успешно переведён на следующий этап.")
      );

      setSelectedAct(null);
      await loadActs();
    } catch (err: any) {
      showNotice(
        "error",
        tr("Amal bajarilmadi", "Действие не выполнено"),
        err?.response?.data?.detail || err?.message || tr("Xatolik yuz berdi", "Произошла ошибка")
      );
    } finally {
      setActionSubmitting(false);
    }
  };

  const openCombinedBlank = async () => {
    setBlankLoading(true);
    setBlankModalOpen(true);
    try {
      const shiftsRes = await api.get<any[]>(`/api/shifts?shift_date=${dateStr}&shift_type=${selectedShift}`).catch(() => []);
      const shiftObj = shiftsRes?.[0];
      if (shiftObj && shiftObj.id) {
        const roster = await api.get<any[]>(`/api/shift-rosters/by-shift/${shiftObj.id}`).catch(() => []);
        setShiftWorkers(
          (roster || []).filter((r) => r.is_present).map((r) => ({
            id: r.worker_id,
            full_name: r.worker_name || tr("Noma'lum", "Неизвестно"),
            tabel_number: r.tabel_number,
            profession: r.worker_profession || tr("Chilangar", "Слесарь"),
          }))
        );
      }

      const detailed = await Promise.all(
        filteredActs.map(async (a) => {
          try {
            return await api.get<Act>(`/api/acts/${a.id}`);
          } catch {
            return a;
          }
        })
      );
      setBlankActsDetailed(detailed);
    } catch {
      setBlankActsDetailed(filteredActs);
    } finally {
      setBlankLoading(false);
    }
  };

  const filteredActs = useMemo(() => {
    return acts.filter((a) => {
      const actShift = (a.shift_type || "").toLowerCase();
      if (actShift !== selectedShift) return false;
      if (!search.trim()) return true;
      const q = search.toLowerCase();
      return (
        a.act_number.toLowerCase().includes(q) ||
        a.garage_number.toLowerCase().includes(q) ||
        (a.machine_model && a.machine_model.toLowerCase().includes(q))
      );
    });
  }, [acts, selectedShift, search]);

  // ✅ KIM TASDIQLAY OLISHINI ANIQ BELGILASH
  const canApproveCurrentStep = useMemo(() => {
    if (!selectedAct) return false;
    if (userRole === "admin") return true;

    switch (selectedAct.status) {
      case "draft":
        return userRole === "master"; // Faqat TXKU ustasi
      case "pending_master":
        return userRole === "inspector" || userRole === "master"; // 1-bosqich: TNB ustasi
      case "pending_chief":
        return userRole === "chief"; // 2-bosqich: Smena boshlig'i
      case "pending_manager":
        return userRole === "manager"; // 3-bosqich: Bosh muhandis
      default:
        return false;
    }
  }, [selectedAct, userRole]);

  return (
    <div className="max-w-[1700px] mx-auto space-y-3.5 pb-16 text-xs p-2 sm:p-4">
      
      {/* 1. HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-900 dark:bg-blue-600 text-white flex items-center justify-center shadow-md shrink-0">
            <FileCheck className="size-5" />
          </div>
          <div>
            <h1 className="text-base font-bold text-slate-900 dark:text-white leading-tight">
              {t("act_page_title")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {t("act_page_sub")}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          {/* ⚠️ FAQAT TXKU USTASI YOKI ADMIN SHAKLLANTIRA OLADI */}
          {(userRole === "master" || userRole === "admin") && (
            <Button 
              onClick={handleForceGenerateActs} 
              disabled={generating}
              className="bg-blue-600 hover:bg-blue-700 text-white font-bold h-9 text-xs shadow-sm flex items-center gap-1.5"
            >
              {generating ? <Loader2 className="size-3.5 animate-spin" /> : <SparklesIcon className="size-3.5" />}
              {t("btn_generate_acts")}
            </Button>
          )}

          <Button 
            onClick={openCombinedBlank}
            disabled={filteredActs.length === 0}
            className="bg-slate-900 hover:bg-slate-800 dark:bg-slate-800 dark:hover:bg-slate-700 text-white font-bold h-9 text-xs shadow-sm flex items-center gap-1.5"
          >
            <PrinterIcon className="size-3.5" /> {t("btn_official_blank")}
          </Button>

          <Button 
            variant="outline" 
            size="sm" 
            onClick={loadActs} 
            className="h-9 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 font-bold"
          >
            <RefreshCwIcon className="size-3.5 mr-1" /> {t("btn_refresh")}
          </Button>
        </div>
      </div>

      {/* 2. SANA VA SMENA TOOLBARI */}
      <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="flex items-center gap-2 flex-wrap">
          <div className="w-36">
            <DatePicker date={selectedDate} setDate={setSelectedDate} className="h-8.5 text-xs font-bold" />
          </div>

          <div className="flex items-center gap-1 bg-slate-100 dark:bg-slate-800 p-0.5 rounded-lg border border-slate-200 dark:border-slate-700">
            <button
              onClick={() => setSelectedShift("day")}
              className={cn("px-3 py-1.5 rounded-md font-bold text-xs transition-all",
                selectedShift === "day" 
                  ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm" 
                  : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
              )}
            >
              {t("day_shift")}
            </button>
            <button
              onClick={() => setSelectedShift("night")}
              className={cn("px-3 py-1.5 rounded-md font-bold text-xs transition-all",
                selectedShift === "night" 
                  ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm" 
                  : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
              )}
            >
              {t("night_shift")}
            </button>
          </div>
        </div>

        <div className="relative w-full sm:w-72">
          <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-slate-400" />
          <Input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder={t("search_act_placeholder")}
            className="pl-8 h-8.5 text-xs bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
          />
        </div>
      </div>

      {/* 3. ASOSIY JADVAL */}
      <Card className="border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs whitespace-nowrap">
            <thead className="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 text-[10.5px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold sticky top-0">
              <tr>
                <th className="py-2.5 px-3 w-12 text-center">{t("col_act_num")}</th>
                <th className="py-2.5 px-3 w-28">{t("col_garage_num")}</th>
                <th className="py-2.5 px-3 min-w-[150px]">{t("col_machine_model")}</th>
                <th className="py-2.5 px-3 w-28 text-center">{t("col_txk_type")}</th>
                <th className="py-2.5 px-3 min-w-[200px]">{t("col_reglament_status")}</th>
                <th className="py-2.5 px-3 w-24 text-center">{t("col_norm_hours")}</th>
                <th className="py-2.5 px-3 w-44 text-center">{t("col_stage")}</th>
                <th className="py-2.5 px-3 w-32 text-right">{t("col_actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {loading ? (
                <tr>
                  <td colSpan={8} className="py-16 text-center text-slate-400">
                    <Loader2 className="size-6 animate-spin mx-auto text-blue-600 mb-1" />
                    {tr("Dalolatnomalar yuklanmoqda...", "Загрузка актов...")}
                  </td>
                </tr>
              ) : filteredActs.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-16 text-center text-slate-400 space-y-2">
                    <p>{t("no_acts_yet")}</p>
                    <p className="text-[11px] text-blue-600 dark:text-blue-400 font-medium">
                      {t("generate_acts_hint")}
                    </p>
                  </td>
                </tr>
              ) : (
                filteredActs.map((act, idx) => {
                  const conf = STATUS_CONFIG[act.status] || STATUS_CONFIG.draft;

                  return (
                    <tr key={act.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors">
                      <td className="py-3 px-3 text-center text-slate-400 font-mono text-[11px]">{idx + 1}</td>
                      <td className="py-3 px-3">
                        <Badge className="font-mono bg-slate-900 text-white text-xs px-2.5 py-0.5">#{act.garage_number}</Badge>
                      </td>
                      <td className="py-3 px-3 font-bold text-slate-800 dark:text-slate-200">{act.machine_model}</td>
                      <td className="py-3 px-3 text-center font-mono">
                        <Badge variant="outline" className="text-[10px] bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800 font-bold">
                          {act.txk_type} ({act.moto_hours} m/ch)
                        </Badge>
                      </td>
                      
                      <td className="py-3 px-3">
                        {act.unperformed_summary ? (
                          <span className="text-rose-700 dark:text-rose-400 font-bold text-[11px] bg-rose-50 dark:bg-rose-950/60 px-2 py-0.5 rounded border border-rose-200 dark:border-rose-800">
                            {t("skipped_items_prefix")}: {act.unperformed_summary}
                          </span>
                        ) : (
                          <span className="text-emerald-700 dark:text-emerald-400 font-bold text-[11px] bg-emerald-50 dark:bg-emerald-950/60 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                            {t("fully_completed")}
                          </span>
                        )}
                      </td>

                      <td className="py-3 px-3 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">+{act.total_norm_hours}h</td>
                      
                      <td className="py-3 px-3 text-center">
                        <Badge variant="outline" className={cn("text-[10px] font-bold border px-2 py-0.5", conf.color)}>
                          {conf.label}
                        </Badge>
                      </td>

                      <td className="py-3 px-3 text-right">
                        <Button
                          size="sm"
                          onClick={() => openActDetail(act)}
                          className="h-7 px-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-[11px] shadow-xs"
                        >
                          <EyeIcon className="size-3.5 mr-1" /> {t("btn_view_approve")}
                        </Button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* ═══════════════ 4. AKTNI KO'RISH VA TASDIQLASH MODALI ═══════════════ */}
      {selectedAct && (
        <Dialog open onOpenChange={() => setSelectedAct(null)}>
          <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto p-6 rounded-2xl text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 [&>button]:hidden shadow-2xl">
            <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-3">
              <div className="flex items-center justify-between">
                <Badge className="bg-slate-900 text-white font-mono text-xs px-2.5 py-0.5">
                  #{selectedAct.garage_number} — {selectedAct.machine_model}
                </Badge>
                <Badge variant="outline" className={cn("text-[10.5px] font-bold", STATUS_CONFIG[selectedAct.status]?.color)}>
                  {STATUS_CONFIG[selectedAct.status]?.label}
                </Badge>
              </div>
              <DialogTitle className="text-base font-bold text-slate-900 dark:text-white pt-2">
                {t("modal_act_title")}: {selectedAct.act_number}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-500 dark:text-slate-400">
                {selectedAct.act_date} ({selectedAct.shift_type === "day" ? t("day_shift") : t("night_shift")}) · {selectedAct.txk_type} · <strong>+{selectedAct.total_norm_hours} h</strong>
              </DialogDescription>
            </DialogHeader>

            {actDetailLoading ? (
              <div className="py-16 text-center text-slate-400">
                <Loader2 className="size-6 animate-spin mx-auto text-blue-600 mb-1" />
                {tr("Ma'lumotlar yuklanmoqda...", "Загрузка данных...")}
              </div>
            ) : (
              <div className="space-y-4 py-2">
                
                {/* 1. BAJARILGAN ISHLAR RO'YXATI */}
                <div className="space-y-2">
                  <span className="font-bold text-slate-800 dark:text-slate-200 text-xs block">
                    {t("modal_attached_works")} ({selectedAct.items?.length || 0}):
                  </span>
                  
                  <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden max-h-56 overflow-y-auto">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead className="bg-slate-50 dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 font-bold text-slate-600 dark:text-slate-300 sticky top-0">
                        <tr>
                          <th className="py-2 px-3 w-12 text-center">{t("col_act_num")}</th>
                          <th className="py-2 px-3">{t("col_work")}</th>
                          <th className="py-2 px-3 w-36">{t("col_worker")}</th>
                          <th className="py-2 px-3 w-20 text-center">{t("col_norm")}</th>
                          <th className="py-2 px-3 w-24 text-center">{t("col_result")}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                        {(selectedAct.items || []).map((it, i) => (
                          <tr key={it.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                            <td className="py-2 px-3 text-center font-mono text-slate-400">{i + 1}</td>
                            <td className="py-2 px-3 font-medium text-slate-900 dark:text-slate-100">
                              <span className="font-bold text-blue-700 dark:text-blue-400 font-mono mr-1">[{it.item_number}]</span>
                              {it.work_name}
                              {it.is_carryover && (
                                <span className="inline-block ml-1 text-[9px] font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/60 border border-amber-300 px-1 py-0.2 rounded">
                                  {tr("Oldingi TXK qarzi", "Долг с пред. ТО")}
                                </span>
                              )}
                            </td>
                            <td className="py-2 px-3 text-slate-600 dark:text-slate-400">{it.worker_name || "—"}</td>
                            <td className="py-2 px-3 text-center font-mono font-bold text-emerald-700 dark:text-emerald-400">+{it.norm_hours}h</td>
                            <td className="py-2 px-3 text-center">
                              {it.result === "performed" ? (
                                <span className="text-emerald-700 dark:text-emerald-400 font-bold text-[10.5px]">✓ {tr("Bajarildi", "Выполнено")}</span>
                              ) : (
                                <span className="text-rose-700 dark:text-rose-400 font-bold text-[10.5px]">✗ {tr("Qoldirildi", "Пропущено")}</span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* 2. RAD ETISH / QAYTARISH SABABI */}
                {selectedAct.status !== "approved" && (
                  <div className="space-y-1">
                    <Label className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">
                      {t("reject_reason_label")}
                    </Label>
                    <Textarea
                      value={actionReason}
                      onChange={e => setActionReason(e.target.value)}
                      placeholder={t("reject_reason_placeholder")}
                      rows={2}
                      className="text-xs bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-slate-100"
                    />
                  </div>
                )}

                {!canApproveCurrentStep && selectedAct.status !== "approved" && (
                  <div className="p-2.5 bg-amber-50 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800 rounded-lg text-amber-800 dark:text-amber-300 text-[11px] flex items-center gap-2">
                    <AlertTriangleIcon className="size-4 shrink-0" />
                    <span>{tr("Ushbu bosqichni tasdiqlash uchun tegishli mas'ul xodim huquqi talab etiladi.", "Для согласования данного этапа требуются права ответственного сотрудника.")}</span>
                  </div>
                )}
              </div>
            )}

            <DialogFooter className="border-t border-slate-100 dark:border-slate-800 pt-3 flex items-center justify-between gap-2 flex-wrap">
              <Button 
                variant="outline" 
                size="sm" 
                onClick={() => setSelectedAct(null)} 
                className="border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300"
              >
                {t("btn_close")}
              </Button>

              <div className="flex items-center gap-2">
                {/* 1. DRAFT -> Yuborish (TXKU ustasi) */}
                {selectedAct.status === "draft" && (
                  <Button
                    size="sm"
                    onClick={() => handleActAction("submit")}
                    disabled={actionSubmitting || (!canApproveCurrentStep && userRole !== "admin")}
                    className="bg-blue-600 hover:bg-blue-700 text-white font-bold"
                  >
                    <SendIcon className="size-3.5 mr-1" /> {tr("TNB ustasi tekshiruviga yuborish", "Отправить мастеру ОТК")}
                  </Button>
                )}

                {/* 2. Oraliq tasdiqlash bosqichlari */}
                {selectedAct.status !== "draft" && selectedAct.status !== "approved" && (
                  <>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleActAction("reject")}
                      disabled={actionSubmitting || (!canApproveCurrentStep && userRole !== "admin")}
                      className="text-rose-600 border-rose-200 dark:border-rose-800 hover:bg-rose-50 dark:hover:bg-rose-950/60 font-bold"
                    >
                      <XCircleIcon className="size-3.5 mr-1" /> {t("btn_reject")}
                    </Button>

                    <Button
                      size="sm"
                      onClick={() => handleActAction("approve")}
                      disabled={actionSubmitting || (!canApproveCurrentStep && userRole !== "admin")}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold"
                    >
                      {actionSubmitting ? <Loader2 className="size-3.5 animate-spin mr-1" /> : <CheckCircle2Icon className="size-3.5 mr-1" />}
                      {selectedAct.status === "pending_master" && tr("TNB ustasi tasdiqlashi", "Утверждение мастера ОТК")}
                      {selectedAct.status === "pending_chief" && tr("Smena boshlig'i tasdiqlashi", "Утверждение начальника смены")}
                      {selectedAct.status === "pending_manager" && tr("Bosh muhandis yakuniy tasdig'i", "Утверждение главного инженера")}
                    </Button>
                  </>
                )}

                {/* 3. Qayta ochish */}
                {selectedAct.status === "approved" && (currentUser?.can_revise_approved_acts || userRole === "admin") && (
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleActAction("reopen")}
                    disabled={actionSubmitting}
                    className="text-amber-700 border-amber-300 dark:border-amber-800 hover:bg-amber-50 dark:hover:bg-amber-950 font-bold"
                  >
                    {t("btn_reopen")}
                  </Button>
                )}
              </div>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ 5. RASMIY DALOLATNOMA BLANKI (A4 CHOP ETISH) ═══════════════ */}
      {blankModalOpen && (
        <Dialog open onOpenChange={setBlankModalOpen}>
          <DialogContent className="max-w-4xl max-h-[94vh] overflow-y-auto p-8 bg-white text-black font-serif print:p-0 print:border-none print:shadow-none [&>button]:hidden shadow-2xl">
            
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 print:hidden font-sans">
              <span className="text-xs font-bold text-slate-800">
                {t("btn_official_blank")}
              </span>
              <div className="flex items-center gap-2">
                <Button 
                  size="sm" 
                  onClick={() => window.print()} 
                  className="bg-slate-900 text-white font-bold text-xs h-8 flex items-center gap-1.5"
                >
                  <PrinterIcon className="size-3.5" /> {t("print_btn")}
                </Button>
                <Button variant="outline" size="sm" onClick={() => setBlankModalOpen(false)} className="h-8 text-xs font-bold">
                  {t("btn_close")}
                </Button>
              </div>
            </div>

            {blankLoading ? (
              <div className="py-24 text-center text-slate-500 font-sans">
                <Loader2 className="size-8 animate-spin mx-auto text-blue-600 mb-2" />
                {tr("Blank ma'lumotlari shakllantirilmoqda...", "Формирование данных бланка...")}
              </div>
            ) : (
              <div className="space-y-4 pt-4 text-xs leading-normal">
                {/* Sarlavha */}
                <div className="flex justify-between items-start">
                  <div className="text-[10.5px] font-bold text-slate-900 uppercase space-y-0.5 max-w-sm">
                    <div>{t("nkmk_title_1")}</div>
                    <div>{t("nkmk_title_2")}</div>
                    <div>{t("nkmk_title_3")}</div>
                  </div>

                  <div className="text-right text-[11px] space-y-1">
                    <div className="font-bold uppercase tracking-wider">{t("approved_by_label")}</div>
                    <div className="font-semibold">{t("chief_engineer_title")}</div>
                    <div className="pt-2 font-mono font-bold">
                      ____________ {
                        blankActsDetailed.find(a => a.status === "approved")?.approvals?.find(ap => ap.step === "manager")?.user_name || tr("(Tasdiqlanmagan)", "(Не утверждено)")
                      }
                    </div>
                    <div className="text-slate-500 font-mono text-[10px]">
                      "{dateStr.split("-")[2]}" {dateStr.split("-")[1]} 2026 y.
                    </div>
                  </div>
                </div>

                <div className="text-center space-y-1 pt-2">
                  <div className="text-sm font-bold tracking-widest uppercase">
                    {t("act_doc_title")}
                  </div>
                  <div className="font-mono font-bold text-xs">
                    № {blankActsDetailed[0]?.act_number || "AKTI-TXK"} · Zarafshon sh.
                  </div>
                  <div className="font-semibold text-xs pt-0.5">
                    {t("act_doc_sub")}
                  </div>
                </div>

                {/* 2 TA USTUN: BAJARILGAN VA BAJARILMAGAN BANDLAR */}
                <div className="pt-2">
                  <table className="w-full border-collapse border border-black text-[10.5px]">
                    <thead>
                      <tr>
                        <th rowSpan={2} className="border border-black p-1 text-center font-bold w-8">{t("col_num")}</th>
                        <th rowSpan={2} className="border border-black p-1.5 text-center font-bold">{t("col_machine_model")}</th>
                        <th rowSpan={2} className="border border-black p-1.5 text-center font-bold w-14">m/s</th>
                        <th rowSpan={2} className="border border-black p-1.5 text-center font-bold w-16">{t("col_garage_num")}</th>
                        <th rowSpan={2} className="border border-black p-1.5 text-center font-bold w-20">{t("col_txk_type")}</th>
                        <th colSpan={2} className="border border-black p-1 text-center font-bold">
                          {tr("TXK reglamenti bo'yicha ishlarning bajarilishi", "Выполнение работ по регламенту ТО")}
                        </th>
                      </tr>
                      <tr>
                        <th className="border border-black p-1 text-center font-bold bg-slate-100 w-44">
                          {tr("Bajarilgan bandlar (№)", "Выполненные пункты (№)")}
                        </th>
                        <th className="border border-black p-1 text-center font-bold bg-slate-100 w-44">
                          {tr("Bajarilmagan bandlar (№)", "Невыполненные пункты (№)")}
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {blankActsDetailed.length === 0 ? (
                        <tr>
                          <td colSpan={7} className="border border-black p-4 text-center italic text-slate-500">
                            {tr("Ushbu smenada texnikalar mavjud emas", "В эту смену техника отсутствует")}
                          </td>
                        </tr>
                      ) : (
                        blankActsDetailed.map((a, i) => {
                          const performedItems = (a.items || [])
                            .filter(it => it.result === "performed")
                            .map(it => it.item_number);

                          const notPerformedItems = (a.items || [])
                            .filter(it => it.result !== "performed")
                            .map(it => it.item_number);

                          return (
                            <tr key={a.id}>
                              <td className="border border-black p-1 text-center font-mono">{i + 1}</td>
                              <td className="border border-black p-1.5 font-bold">{a.machine_model}</td>
                              <td className="border border-black p-1.5 text-center font-mono">{a.moto_hours}</td>
                              <td className="border border-black p-1.5 text-center font-mono font-bold">#{a.garage_number}</td>
                              <td className="border border-black p-1.5 text-center font-mono font-semibold">{a.txk_type}</td>

                              <td className="border border-black p-1 text-center font-mono">
                                {performedItems.length > 0 ? (
                                  <span className="font-semibold text-emerald-950">
                                    {performedItems.join(", ")}
                                  </span>
                                ) : "—"}
                              </td>

                              <td className="border border-black p-1 text-center font-mono">
                                {notPerformedItems.length > 0 ? (
                                  <span className="font-bold text-red-700">
                                    {notPerformedItems.join(", ")}
                                  </span>
                                ) : (
                                  <span className="text-slate-500 font-sans text-[10px]">—</span>
                                )}
                              </td>
                            </tr>
                          );
                        })
                      )}
                    </tbody>
                  </table>
                </div>

                {/* KOMISSIYA A'ZOLARI (HAQIQIY DINAMIK ISMLAR BILAN) */}
                <div className="pt-3 space-y-1 text-[11px]">
                  <div className="font-bold underline pb-0.5">{t("commission_members")}</div>
                  <div className="grid grid-cols-2 gap-x-10 gap-y-1.5 pt-1">
                    
                    {/* 1. ITChOB smena boshlig'i */}
                    <div className="flex justify-between border-b border-black pb-0.5">
                      <span className="font-medium">{tr("ITChOB bo'limi smena boshlig'i:", "Начальник смены УАТ:")}</span>
                      <span className="font-bold font-mono">
                        {blankActsDetailed[0]?.approvals?.find(ap => ap.step === "chief")?.user_name || tr("Tasdiqlanmagan", "Не утверждено")}
                      </span>
                    </div>

                    {/* 2. TXKU ustasi */}
                    <div className="flex justify-between border-b border-black pb-0.5">
                      <span className="font-medium">{tr("TXKU ustasi:", "Мастер участка ТО:")}</span>
                      <span className="font-bold font-mono">
                        {blankActsDetailed[0]?.creator_name || tr("Tasdiqlanmagan", "Не утверждено")}
                      </span>
                    </div>

                    {/* 3. Texnik holat nazoratchisi (TN) -> Avtomatik jurnalda qabul qilgan odam */}
                    <div className="flex justify-between border-b border-black pb-0.5">
                      <span className="font-medium">{tr("Texnik holat nazoratchisi (TN):", "Контролер тех. состояния (ТН):")}</span>
                      <span className="font-bold font-mono">
                        {blankActsDetailed[0]?.approvals?.find(ap => ap.step === "tn")?.user_name || 
                         blankActsDetailed[0]?.tn_inspector_name || 
                         tr("Jurnaldan qabul qilingan", "Принято в журнале")}
                      </span>
                    </div>

                    {/* 4. TNB ustasi */}
                    <div className="flex justify-between border-b border-black pb-0.5">
                      <span className="font-medium">{tr("TNB ustasi:", "Мастер ОТК:")}</span>
                      <span className="font-bold font-mono">
                        {blankActsDetailed[0]?.approvals?.find(ap => ap.step === "master")?.user_name || tr("Tasdiqlanmagan", "Не утверждено")}
                      </span>
                    </div>

                  </div>
                </div>

                {/* Smena ishchilari */}
                <div className="pt-2 space-y-1 text-[11px]">
                  <div className="font-bold">{t("shift_workers_title")}</div>
                  <div className="grid grid-cols-2 gap-x-8 gap-y-1 pt-0.5 font-mono text-[10px]">
                    {shiftWorkers.length > 0 ? (
                      shiftWorkers.map((w, i) => (
                        <div key={w.id} className="flex justify-between border-b border-slate-300 pb-0.5">
                          <span>{i + 1}. {w.full_name} ({w.profession})</span>
                          <span>#{w.tabel_number}</span>
                        </div>
                      ))
                    ) : (
                      <div className="text-slate-400 italic">{tr("Smena ro'yxatida xodimlar topilmadi", "Сотрудники в смене не найдены")}</div>
                    )}
                  </div>
                </div>

              </div>
            )}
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