"use client";

/**
 * components/reason-select.tsx
 * Sabab tanlash (majburiy tanlov) komponenti.
 * Sabablar Sozlamalar → Sabablar bo'limidan keladi.
 * Faqat FAOL sabablar ko'rsatiladi. Tungi/kunduzgi rejim va UZ/RU tillariga to'liq moslangan.
 */
import { useEffect, useState } from "react";
import { AlertTriangleIcon, Loader2 } from "lucide-react";

import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES (Boshqa sahifalar buzilmasligi uchun saqlab qolindi) ═══════════════ */
export type ReasonCategory = "worker" | "master" | "tn";
export type ReasonKind = "not_done" | "rejected";

export interface WorkReason {
  id: number;
  category: ReasonCategory;
  kind: ReasonKind;
  name: string;
  sort_order: number;
  is_active: boolean;
}

interface Props {
  category: ReasonCategory;
  kind: ReasonKind;
  value: number | null;
  onChange: (id: number | null) => void;
  locale?: string;
  /** true bo'lsa (masalan, tasdiqlashni bosganda tanlanmagan) qizil ramka chiqadi */
  invalid?: boolean;
  className?: string;
}

export function ReasonSelect({
  category,
  kind,
  value,
  onChange,
  locale: propLocale,
  invalid,
  className,
}: Props) {
  const { locale: ctxLocale } = useI18nTheme();
  // Agar tashqaridan locale uzatilmasa, tizim kontekstidan oladi
  const currentLocale = propLocale || ctxLocale || "uz";
  const ru = currentLocale === "ru";

  const [items, setItems] = useState<WorkReason[]>([]);
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setFailed(false);

    api
      .get<WorkReason[]>(`/api/reasons?category=${category}&kind=${kind}&active_only=true`)
      .then((data) => {
        if (!cancelled) setItems(data || []);
      })
      .catch(() => {
        if (!cancelled) setFailed(true);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [category, kind]);

  // 1. Yuklanish holati
  if (loading) {
    return (
      <div className="flex h-9 items-center gap-2 text-xs text-slate-400 dark:text-slate-500 font-medium">
        <Loader2 className="size-3.5 animate-spin text-blue-600 dark:text-blue-400" />
        <span>{ru ? "Загрузка причин…" : "Sabablar yuklanmoqda…"}</span>
      </div>
    );
  }

  // 2. Xatolik yoki bo'sh ro'yxat holati
  if (failed || items.length === 0) {
    return (
      <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50/80 p-2.5 text-[11px] font-medium leading-snug text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-200 shadow-2xs">
        <AlertTriangleIcon className="mt-0.5 size-3.5 shrink-0 text-amber-600 dark:text-amber-400" />
        <span>
          {failed
            ? ru
              ? "Не удалось загрузить список причин."
              : "Sabablar ro'yxatini yuklab bo'lmadi."
            : ru
              ? "Список причин пуст. Добавьте причины в Настройки → Причины."
              : "Sabablar ro'yxati bo'sh. Sozlamalar → Sabablar bo'limidan qo'shing."}
        </span>
      </div>
    );
  }

  // 3. Asosiy tanlov menyusi
  return (
    <Select
      value={value ? String(value) : ""}
      onValueChange={(v) => onChange(v ? Number(v) : null)}
    >
      <SelectTrigger
        className={cn(
          "h-9 bg-white text-xs font-semibold text-slate-900 border-slate-200 dark:bg-slate-900 dark:border-slate-800 dark:text-slate-100 transition-all",
          invalid && !value && "border-rose-400 ring-2 ring-rose-200 dark:border-rose-600 dark:ring-rose-950/60",
          className
        )}
      >
        <SelectValue placeholder={ru ? "Выберите причину…" : "Sababni tanlang…"} />
      </SelectTrigger>

      <SelectContent className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 max-h-60 shadow-lg">
        {items.map((r) => (
          <SelectItem
            key={r.id}
            value={String(r.id)}
            className="text-xs font-medium cursor-pointer focus:bg-slate-100 dark:focus:bg-slate-800"
          >
            {r.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}