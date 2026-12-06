"use client";

/**
 * Reglament hujjatini (PDF / rasm / Word / Excel) AI (Gemini) bilan tahlil qilib qo'shish.
 * 1) Fayl yuklanadi -> backend Gemini'dan QORALAMA oladi (bazaga hech narsa yozilmaydi)
 * 2) Muhandis qoralamani tekshiradi / tuzatadi, bazadagi bilan farqi ko'rinadi
 * 3) "Saqlash" — faqat shundan keyin reglamentga yoziladi
 */
import { useEffect, useMemo, useRef, useState } from "react";
import {
  SparklesIcon, UploadIcon, Loader2, AlertTriangleIcon, XCircleIcon, Trash2Icon,
  PlusIcon, FileTextIcon, CheckCircle2Icon, RefreshCwIcon,
} from "lucide-react";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useI18nTheme } from "@/lib/i18n-theme";

type WorkType = "check" | "lubricate" | "replace" | "clean" | "adjust";
type Unit = "dona" | "litr" | "kg";
type CType = "oil" | "filter" | "sapol" | "other";

interface DraftPart { name: string; quantity: number; unit: Unit; consumable_type: CType }
interface DraftWork {
  item_number: string | null;
  name: string;
  work_type: WorkType;
  norm_hours: number;
  description: string | null;
  parts: DraftPart[];
  include: boolean;
}
interface DraftSection { hour: number; section_type: "recurring" | "initial"; title: string; works: DraftWork[] }
interface Draft { cycle_hours: number | null; sections: DraftSection[]; warnings: string[] }

interface Preview {
  reglament_id: number | null;
  reglament_exists: boolean;
  sections: { section_exists: boolean; error: string | null; works: { status: "new" | "same" | "changed" | "skipped"; diffs: string[] }[] }[];
  totals: { new: number; same: number; changed: number; skipped: number };
  problems: string[];
}

interface AiStatus { enabled: boolean; model: string; daily_limit: number; used_today: number; max_mb: number; accepted: string[] }

const ANALYZE_TIMEOUT_MS = 5 * 60 * 1000;

export function AiReglamentImport({
  open, onClose, manufacturer, model, onSaved,
}: {
  open: boolean;
  onClose: () => void;
  manufacturer: string;
  model: string;
  onSaved: (reglamentId: number | null) => void;
}) {
  const { locale } = useI18nTheme();
  const L = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [status, setStatus] = useState<AiStatus | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [previewing, setPreviewing] = useState(false);
  const [updateExisting, setUpdateExisting] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const editTick = useRef(0);

  const WT_LABEL: Record<WorkType, string> = {
    check: L("Tekshirish", "Проверка"),
    lubricate: L("Moylash", "Смазка"),
    replace: L("Almashtirish", "Замена"),
    clean: L("Tozalash", "Очистка"),
    adjust: L("Sozlash", "Регулировка"),
  };
  const CT_LABEL: Record<CType, string> = {
    oil: L("Moy", "Масло"), filter: L("Filtr", "Фильтр"), sapol: L("Solidol", "Смазка"), other: L("Boshqa", "Другое"),
  };

  // Sozlamani olish (komponent har ochilishda yangidan yaratiladi — holat o'zi toza)
  useEffect(() => {
    if (!open) return;
    api.get<AiStatus>("/api/ai-import/status").then(setStatus).catch((e) => setError(e?.message || String(e)));
  }, [open]);

  // Tahlil vaqti hisoblagichi (analyze() boshida 0 ga qo'yiladi)
  useEffect(() => {
    if (!analyzing) return;
    const t = setInterval(() => setElapsed((x) => x + 1), 1000);
    return () => clearInterval(t);
  }, [analyzing]);

  // Tahrirdan keyin farqni avtomatik qayta hisoblash (0.8 s kutib)
  useEffect(() => {
    if (!draft) return;
    const my = ++editTick.current;
    const t = setTimeout(async () => {
      setPreviewing(true);
      try {
        const p = await api.post<Preview>("/api/ai-import/reglament/preview", { manufacturer, model, draft });
        if (my === editTick.current) setPreview(p);
      } catch (e: any) {
        if (my === editTick.current) setError(e?.message || String(e));
      } finally {
        if (my === editTick.current) setPreviewing(false);
      }
    }, 800);
    return () => clearTimeout(t);
  }, [draft, manufacturer, model]);

  const analyze = async () => {
    if (!file) return;
    setError(null); setElapsed(0); setAnalyzing(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("manufacturer", manufacturer);
      fd.append("model", model);
      const res = await api.postMultipart<{ draft: Draft; preview: Preview }>(
        "/api/ai-import/reglament/analyze", fd, ANALYZE_TIMEOUT_MS
      );
      editTick.current++;                 // boshlang'ich farq serverdan keldi — qayta so'ramaymiz
      setPreview(res.preview);
      setDraft(res.draft);
      setStatus((s) => (s ? { ...s, used_today: s.used_today + 1 } : s));
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setAnalyzing(false);
    }
  };

  const save = async () => {
    if (!draft) return;
    setSaving(true); setError(null);
    try {
      const res = await api.post<{ reglament_id: number | null; stats: Record<string, any> }>(
        "/api/ai-import/reglament/apply", { manufacturer, model, draft, update_existing: updateExisting }
      );
      const s = res.stats || {};
      setSaved(L(
        `Saqlandi: yangi bo'lim ${s.sections_new ?? 0}, yangi ish ${s.works_new ?? 0}, yangilangan ${s.works_updated ?? 0}, o'zgarmagan ${s.works_kept ?? 0}.`,
        `Сохранено: новых интервалов ${s.sections_new ?? 0}, новых работ ${s.works_new ?? 0}, обновлено ${s.works_updated ?? 0}, без изменений ${s.works_kept ?? 0}.`
      ));
      onSaved(res.reglament_id);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setSaving(false);
    }
  };

  // ── Qoralamani tahrirlash yordamchilari ──
  const upd = (fn: (d: Draft) => void) =>
    setDraft((d) => {
      if (!d) return d;
      const next: Draft = JSON.parse(JSON.stringify(d));
      fn(next);
      return next;
    });

  const counts = useMemo(() => {
    if (!draft) return { works: 0, included: 0 };
    const all = draft.sections.flatMap((s) => s.works);
    return { works: all.length, included: all.filter((w) => w.include).length };
  }, [draft]);

  const problems = preview?.problems || [];
  const canSave = !!draft && counts.included > 0 && problems.length === 0 && !saving && !previewing && !saved;

  const inputCls = "h-7 rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-1.5 text-[11.5px] text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500";

  return (
    <Dialog open={open} onOpenChange={(o) => !o && !analyzing && !saving && onClose()}>
      <DialogContent className="max-w-[min(1100px,96vw)] max-h-[92vh] overflow-hidden flex flex-col p-0 gap-0 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
        <DialogHeader className="px-5 pt-5 pb-3 border-b border-slate-100 dark:border-slate-800 text-left">
          <DialogTitle className="flex items-center gap-2 text-[15px]">
            <SparklesIcon className="size-4 text-violet-600" />
            {L("AI bilan reglament yuklash", "Загрузка регламента с помощью ИИ")} — {manufacturer} {model}
          </DialogTitle>
          <DialogDescription className="text-[12px]">
            {L(
              "Hujjat Gemini tomonidan tahlil qilinadi. Natija avval QORALAMA bo'lib chiqadi — tekshirib, tuzatib, keyin saqlaysiz.",
              "Документ анализируется Gemini. Результат сначала показывается как ЧЕРНОВИК — проверьте, исправьте и сохраните."
            )}
          </DialogDescription>
        </DialogHeader>

        <div className="flex-1 min-h-0 overflow-y-auto px-5 py-4 space-y-3">
          {error && (
            <div className="p-2.5 rounded-lg border border-rose-200 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/40 text-rose-800 dark:text-rose-300 text-[12px] flex gap-2">
              <XCircleIcon className="size-4 shrink-0 mt-0.5" /> <span className="break-words">{error}</span>
            </div>
          )}
          {saved && (
            <div className="p-2.5 rounded-lg border border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 text-[12px] flex gap-2">
              <CheckCircle2Icon className="size-4 shrink-0 mt-0.5" /> {saved}
            </div>
          )}

          {/* 1-QADAM: FAYL */}
          {!draft && (
            <div className="space-y-3">
              {status && !status.enabled && (
                <div className="p-3 rounded-lg border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/40 text-amber-900 dark:text-amber-200 text-[12px]">
                  {L(
                    "AI tahlil hali sozlanmagan: serverdagi backend .env fayliga GEMINI_API_KEY qo'shilishi kerak.",
                    "Анализ ИИ не настроен: в .env backend-сервера нужно добавить GEMINI_API_KEY."
                  )}
                </div>
              )}
              <label
                className={cn(
                  "flex flex-col items-center justify-center gap-2 p-8 rounded-xl border-2 border-dashed cursor-pointer transition-colors text-center",
                  file ? "border-violet-300 bg-violet-50/40 dark:border-violet-800 dark:bg-violet-950/20" : "border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800/40"
                )}
              >
                <input
                  type="file"
                  className="hidden"
                  accept={
                    status?.accepted && status.accepted.length > 0
                      ? Array.from(new Set([...status.accepted, ".doc", ".docx", "application/msword"])).join(",")
                      : ".pdf,.png,.jpg,.jpeg,.webp,.docx,.doc,.xlsx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                  }
                  onChange={(e) => { setFile(e.target.files?.[0] || null); setError(null); }}
                  disabled={analyzing}
                />
                {file ? <FileTextIcon className="size-8 text-violet-600" /> : <UploadIcon className="size-8 text-slate-400" />}
                <span className="text-[13px] font-semibold">
                  {file ? file.name : L("Faylni tanlang", "Выберите файл")}
                </span>
                <span className="text-[11px] text-slate-500 dark:text-slate-400">
                  PDF, JPG/PNG, Word (.docx, .doc), Excel (.xlsx) · {L("ko'pi bilan", "до")} {status?.max_mb ?? 15} MB
                  {status && ` · ${L("bugun", "сегодня")} ${status.used_today}/${status.daily_limit}`}
                </span>
              </label>
              <ul className="text-[11.5px] text-slate-500 dark:text-slate-400 list-disc pl-5 space-y-0.5">
                <li>{L("Aniq skaner yoki asl PDF eng yaxshi natija beradi; qiyshiq telefon rasmida xato ko'payadi.", "Лучше всего — чёткий скан или исходный PDF; на кривых фото с телефона ошибок больше.")}</li>
                <li>{L("Katta qo'llanmadan faqat TXK (ТО) bo'limini yuklang.", "Из большого руководства загружайте только раздел ТО.")}</li>
              </ul>
            </div>
          )}

          {/* 2-QADAM: QORALAMA */}
          {draft && (
            <div className="space-y-3">
              <div className="flex flex-wrap items-center gap-2 text-[11.5px]">
                <span className="font-semibold">{L("Natija", "Итог")}:</span>
                {preview && (
                  <>
                    <span className="px-2 py-0.5 rounded border bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300">{L("Yangi", "Новые")}: {preview.totals.new}</span>
                    <span className="px-2 py-0.5 rounded border bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800 text-amber-800 dark:text-amber-300">{L("O'zgargan", "Изменённые")}: {preview.totals.changed}</span>
                    <span className="px-2 py-0.5 rounded border bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300">{L("Bazada bor", "Уже есть")}: {preview.totals.same}</span>
                    {preview.totals.skipped > 0 && <span className="px-2 py-0.5 rounded border border-slate-200 dark:border-slate-700 text-slate-400">{L("Chiqarilgan", "Исключено")}: {preview.totals.skipped}</span>}
                    <span className="text-slate-500">{preview.reglament_exists ? L("· mavjud reglamentga qo'shiladi", "· добавится в существующий регламент") : L("· yangi reglament yaratiladi", "· будет создан новый регламент")}</span>
                  </>
                )}
                {previewing && <Loader2 className="size-3.5 animate-spin text-slate-400" />}
                <span className="ml-auto flex items-center gap-1.5">
                  {L("To'liq sikl", "Полный цикл")}:
                  <input
                    type="number" min={0} className={cn(inputCls, "w-20")}
                    value={draft.cycle_hours ?? ""}
                    onChange={(e) => upd((d) => { d.cycle_hours = e.target.value ? Number(e.target.value) : null; })}
                  />
                  {L("soat", "ч")}
                </span>
              </div>

              {draft.warnings.length > 0 && (
                <div className="p-2.5 rounded-lg border border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/40 text-amber-900 dark:text-amber-200 text-[11.5px]">
                  <div className="font-bold flex items-center gap-1 mb-1"><AlertTriangleIcon className="size-3.5" /> {L("AI izohlari — tekshiring", "Замечания ИИ — проверьте")}</div>
                  <ul className="list-disc pl-5 space-y-0.5">{draft.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul>
                </div>
              )}
              {problems.length > 0 && (
                <div className="p-2.5 rounded-lg border border-rose-200 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/40 text-rose-800 dark:text-rose-300 text-[11.5px]">
                  <div className="font-bold mb-1">{L("Saqlashdan oldin tuzating", "Исправьте перед сохранением")}:</div>
                  <ul className="list-disc pl-5 space-y-0.5">{problems.map((p, i) => <li key={i}>{p}</li>)}</ul>
                  <div className="mt-1 opacity-80">{L("Ruxsat etilmagan davriylikni o'zgartiring yoki bo'limdagi ishlarni belgisini olib tashlang.", "Измените недопустимый интервал или снимите отметки с работ раздела.")}</div>
                </div>
              )}

              {draft.sections.map((sec, si) => {
                const ps = preview?.sections[si];
                return (
                  <div key={si} className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden">
                    <div className={cn("px-3 py-2 flex flex-wrap items-center gap-2 text-[11.5px] bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800", ps?.error && "bg-rose-50 dark:bg-rose-950/40")}>
                      <input
                        type="number" min={1} className={cn(inputCls, "w-20 font-bold")}
                        value={sec.hour}
                        onChange={(e) => upd((d) => { d.sections[si].hour = Number(e.target.value) || 0; })}
                      />
                      <span className="text-slate-500">{L("soat", "ч")}</span>
                      <select
                        className={inputCls}
                        value={sec.section_type}
                        onChange={(e) => upd((d) => { d.sections[si].section_type = e.target.value as DraftSection["section_type"]; })}
                      >
                        <option value="recurring">{L("Takroriy", "Периодический")}</option>
                        <option value="initial">{L("Dastlabki (bir marta)", "Первичный (однократно)")}</option>
                      </select>
                      <input
                        className={cn(inputCls, "flex-1 min-w-[160px]")}
                        value={sec.title}
                        onChange={(e) => upd((d) => { d.sections[si].title = e.target.value; })}
                      />
                      <span className="text-slate-400">{sec.works.filter((w) => w.include).length}/{sec.works.length}</span>
                      {ps && !ps.section_exists && <span className="text-emerald-700 dark:text-emerald-400 font-semibold">{L("yangi bo'lim", "новый интервал")}</span>}
                      {ps?.error && <span className="w-full text-rose-700 dark:text-rose-300">{ps.error}</span>}
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full text-[11.5px]">
                        <thead className="text-[10px] uppercase text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900">
                          <tr className="border-b border-slate-100 dark:border-slate-800">
                            <th className="p-1.5 w-7"></th>
                            <th className="p-1.5 w-24 text-left">{L("Holat", "Статус")}</th>
                            <th className="p-1.5 text-left min-w-[220px]">{L("Ish", "Работа")}</th>
                            <th className="p-1.5 w-28 text-left">{L("Turi", "Тип")}</th>
                            <th className="p-1.5 w-16 text-left">{L("Me'yor, s", "Норма, ч")}</th>
                            <th className="p-1.5 text-left min-w-[300px]">{L("Materiallar", "Материалы")}</th>
                            <th className="p-1.5 w-7"></th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                          {sec.works.map((w, wi) => {
                            const pw = ps?.works[wi];
                            const st = pw?.status;
                            return (
                              <tr key={wi} className={cn(!w.include && "opacity-45")}>
                                <td className="p-1.5 text-center align-top">
                                  <input
                                    type="checkbox" className="size-4 mt-1 cursor-pointer"
                                    checked={w.include}
                                    onChange={(e) => upd((d) => { d.sections[si].works[wi].include = e.target.checked; })}
                                  />
                                </td>
                                <td className="p-1.5 align-top">
                                  {st && (
                                    <span
                                      className={cn(
                                        "inline-block px-1.5 py-0.5 rounded border text-[10px] font-bold",
                                        st === "new" && "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-300",
                                        st === "changed" && "bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800 text-amber-700 dark:text-amber-300",
                                        st === "same" && "bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-500",
                                        st === "skipped" && "border-slate-200 dark:border-slate-700 text-slate-400"
                                      )}
                                      title={pw?.diffs.join("; ")}
                                    >
                                      {st === "new" ? L("Yangi", "Новая") : st === "changed" ? L("O'zgargan", "Изменена") : st === "same" ? L("Bor", "Есть") : L("Chiqarilgan", "Исключена")}
                                    </span>
                                  )}
                                  {pw && pw.diffs.length > 0 && <div className="text-[10px] text-amber-700 dark:text-amber-400 mt-0.5">{pw.diffs.join("; ")}</div>}
                                </td>
                                <td className="p-1.5 align-top">
                                  <input
                                    className={cn(inputCls, "w-full")}
                                    value={w.name}
                                    onChange={(e) => upd((d) => { d.sections[si].works[wi].name = e.target.value; })}
                                  />
                                  {w.description && <div className="text-[10.5px] text-slate-500 mt-0.5 line-clamp-2" title={w.description}>{w.description}</div>}
                                </td>
                                <td className="p-1.5 align-top">
                                  <select
                                    className={cn(inputCls, "w-full")}
                                    value={w.work_type}
                                    onChange={(e) => upd((d) => { d.sections[si].works[wi].work_type = e.target.value as WorkType; })}
                                  >
                                    {(Object.keys(WT_LABEL) as WorkType[]).map((k) => <option key={k} value={k}>{WT_LABEL[k]}</option>)}
                                  </select>
                                </td>
                                <td className="p-1.5 align-top">
                                  <input
                                    type="number" min={0} step={0.1} className={cn(inputCls, "w-full")}
                                    value={w.norm_hours}
                                    onChange={(e) => upd((d) => { d.sections[si].works[wi].norm_hours = Number(e.target.value) || 0; })}
                                  />
                                </td>
                                <td className="p-1.5 align-top space-y-1">
                                  {w.parts.map((p, pi) => (
                                    <div key={pi} className="flex items-center gap-1">
                                      <input
                                        className={cn(inputCls, "flex-1 min-w-[120px]")}
                                        value={p.name}
                                        onChange={(e) => upd((d) => { d.sections[si].works[wi].parts[pi].name = e.target.value; })}
                                      />
                                      <input
                                        type="number" min={0} step={0.1} className={cn(inputCls, "w-16")}
                                        value={p.quantity}
                                        onChange={(e) => upd((d) => { d.sections[si].works[wi].parts[pi].quantity = Number(e.target.value) || 0; })}
                                      />
                                      <select className={cn(inputCls, "w-16")} value={p.unit}
                                        onChange={(e) => upd((d) => { d.sections[si].works[wi].parts[pi].unit = e.target.value as Unit; })}>
                                        <option value="dona">dona</option><option value="litr">litr</option><option value="kg">kg</option>
                                      </select>
                                      <select className={cn(inputCls, "w-20")} value={p.consumable_type}
                                        onChange={(e) => upd((d) => { d.sections[si].works[wi].parts[pi].consumable_type = e.target.value as CType; })}>
                                        {(Object.keys(CT_LABEL) as CType[]).map((k) => <option key={k} value={k}>{CT_LABEL[k]}</option>)}
                                      </select>
                                      <button type="button" className="text-slate-400 hover:text-rose-600 p-0.5"
                                        onClick={() => upd((d) => { d.sections[si].works[wi].parts.splice(pi, 1); })}
                                        title={L("Materialni olib tashlash", "Удалить материал")}>
                                        <XCircleIcon className="size-3.5" />
                                      </button>
                                    </div>
                                  ))}
                                  <button type="button" className="text-[10.5px] text-blue-600 dark:text-blue-400 hover:underline inline-flex items-center gap-0.5"
                                    onClick={() => upd((d) => { d.sections[si].works[wi].parts.push({ name: "", quantity: 1, unit: "dona", consumable_type: "other" }); })}>
                                    <PlusIcon className="size-3" /> {L("material", "материал")}
                                  </button>
                                </td>
                                <td className="p-1.5 align-top">
                                  <button type="button" className="text-slate-400 hover:text-rose-600 p-0.5 mt-1"
                                    onClick={() => upd((d) => { d.sections[si].works.splice(wi, 1); })}
                                    title={L("Qatorni o'chirish", "Удалить строку")}>
                                    <Trash2Icon className="size-3.5" />
                                  </button>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* PASTKI PANEL */}
        <div className="px-5 py-3 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center gap-2 bg-slate-50/60 dark:bg-slate-900">
          {draft ? (
            <>
              <label className="flex items-center gap-1.5 text-[11.5px] text-slate-700 dark:text-slate-300 cursor-pointer mr-auto"
                title={L("Belgilansa: bazada bor ishlarning turi, me'yori va materiallari hujjatdagidek qilinadi (har bir o'zgarish tarixga yoziladi)",
                         "Если отмечено: тип, норма и материалы существующих работ станут как в документе (каждое изменение пишется в историю)")}>
                <input type="checkbox" className="size-4" checked={updateExisting} onChange={(e) => setUpdateExisting(e.target.checked)} />
                {L("Bazadagi mavjud ishlarni ham hujjatdagidek yangilash", "Обновить и существующие работы по документу")}
              </label>
              <Button variant="outline" size="sm" className="h-9 text-xs" disabled={saving}
                onClick={() => { setDraft(null); setPreview(null); setSaved(null); }}>
                <RefreshCwIcon className="size-3.5 mr-1" /> {L("Boshqa fayl", "Другой файл")}
              </Button>
              <Button variant="outline" size="sm" className="h-9 text-xs" onClick={onClose} disabled={saving}>
                {saved ? L("Yopish", "Закрыть") : L("Bekor qilish", "Отмена")}
              </Button>
              <Button size="sm" className="h-9 text-xs bg-violet-600 hover:bg-violet-700 text-white font-bold" disabled={!canSave} onClick={save}>
                {saving ? <Loader2 className="size-3.5 mr-1 animate-spin" /> : <CheckCircle2Icon className="size-3.5 mr-1" />}
                {L(`Saqlash (${counts.included} ta ish)`, `Сохранить (${counts.included})`)}
              </Button>
            </>
          ) : (
            <>
              {analyzing && (
                <span className="text-[11.5px] text-slate-500 mr-auto flex items-center gap-1.5">
                  <Loader2 className="size-3.5 animate-spin" />
                  {L(`Tahlil qilinmoqda… ${elapsed} s (odatda 30–120 soniya)`, `Идёт анализ… ${elapsed} с (обычно 30–120 секунд)`)}
                </span>
              )}
              <Button variant="outline" size="sm" className="h-9 text-xs ml-auto" onClick={onClose} disabled={analyzing}>
                {L("Bekor qilish", "Отмена")}
              </Button>
              <Button size="sm" className="h-9 text-xs bg-violet-600 hover:bg-violet-700 text-white font-bold"
                disabled={!file || analyzing || (status ? !status.enabled : true)} onClick={analyze}>
                {analyzing ? <Loader2 className="size-3.5 mr-1 animate-spin" /> : <SparklesIcon className="size-3.5 mr-1" />}
                {L("Tahlil qilish", "Анализировать")}
              </Button>
            </>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
