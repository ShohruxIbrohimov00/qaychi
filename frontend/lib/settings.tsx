"use client";

import * as React from "react";
import {
  CheckCircle2Icon, DropletIcon, RefreshCwIcon, SparklesIcon, SettingsIcon,
  WrenchIcon, TimerIcon, GaugeIcon, PackageIcon, FlameIcon,
} from "lucide-react";
import { api } from "@/lib/api"; // ✅ API ni ulaymiz

/* ═══════════════ TYPES ═══════════════ */
export interface WorkType {
  key: string;
  label: string;
  color: string;
  bg: string;
  dot: string;
  icon: string;
}

export interface AppSettings {
  workTypes: WorkType[];
  nearLimit: number;
  toInterval: number;
}

/* ═══════════════ PRESETS (Faqat boshlang'ich/default qiymatlar uchun) ═══════════════ */
export const COLOR_PRESETS = [
  { color: "text-emerald-700", bg: "bg-emerald-50", dot: "bg-emerald-500" },
  { color: "text-amber-700", bg: "bg-amber-50", dot: "bg-amber-500" },
  { color: "text-red-700", bg: "bg-red-50", dot: "bg-red-500" },
  { color: "text-sky-700", bg: "bg-sky-50", dot: "bg-sky-500" },
  { color: "text-violet-700", bg: "bg-violet-50", dot: "bg-violet-500" },
  { color: "text-blue-700", bg: "bg-blue-50", dot: "bg-blue-500" },
  { color: "text-pink-700", bg: "bg-pink-50", dot: "bg-pink-500" },
  { color: "text-slate-700", bg: "bg-slate-100", dot: "bg-slate-500" },
];

export const ICON_KEYS = ["check", "droplet", "refresh", "sparkles", "settings", "wrench", "timer", "gauge", "package", "flame"];

const DEFAULT_SETTINGS: AppSettings = {
  workTypes: [
    { key: "check", label: "Tekshirish", ...COLOR_PRESETS[0], icon: "check" },
    { key: "lubricate", label: "Moylash", ...COLOR_PRESETS[1], icon: "droplet" },
    { key: "replace", label: "Almashtirish", ...COLOR_PRESETS[2], icon: "refresh" },
    { key: "clean", label: "Tozalash", ...COLOR_PRESETS[3], icon: "sparkles" },
    { key: "adjust", label: "Sozlash", ...COLOR_PRESETS[4], icon: "settings" },
  ],
  nearLimit: 30,
  toInterval: 250,
};

const KEY = "uat-app-settings";

/* ═══════════════ CONTEXT ═══════════════ */
interface Ctx {
  settings: AppSettings;
  metaMap: Record<string, WorkType>;
  saveWorkType: (t: WorkType) => Promise<void>;
  deleteWorkType: (key: string) => Promise<void>;
  updateLimits: (nearLimit: number, toInterval: number) => Promise<void>;
  isLoading: boolean;
  /** Oxirgi backendga saqlash xatosi (null — muvaffaqiyatli). O'zgarish faqat shu brauzerda qolgan. */
  saveError: string | null;
  clearSaveError: () => void;
}

const SettingsContext = React.createContext<Ctx | null>(null);

export function SettingsProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettings] = React.useState<AppSettings>(DEFAULT_SETTINGS);
  const [isLoading, setIsLoading] = React.useState(true);
  const [saveError, setSaveError] = React.useState<string | null>(null);
  const clearSaveError = React.useCallback(() => setSaveError(null), []);

  // 1. Yuklanishda backenddan o'qish (yoki localStorage dan fallback)
  React.useEffect(() => {
    const loadSettings = async () => {
      try {
        // Avval backenddan so'raymiz
        const data = await api.get<AppSettings>("/api/settings");
        setSettings(data);
        localStorage.setItem(KEY, JSON.stringify(data)); // Cache uchun
      } catch (error) {
        // Agar backend ishlamasa yoki endpoint yo'q bo'lsa, localStorage dan olamiz
        try {
          const raw = localStorage.getItem(KEY);
          if (raw) setSettings(JSON.parse(raw));
        } catch {
          /* ignore */
        }
      } finally {
        setIsLoading(false);
      }
    };
    loadSettings();
  }, []);

  // 2. Saqlash funksiyalari (Backend + LocalStorage)
  const saveToBackendAndLocal = async (next: AppSettings) => {
    setSettings(next);
    try { localStorage.setItem(KEY, JSON.stringify(next)); } catch {}
    
    try {
      await api.post("/api/settings", next);
      setSaveError(null);
    } catch (error: any) {
      // UI dagi o'zgarish shu brauzerda qoladi, lekin bazaga yozilmadi — foydalanuvchiga ko'rsatiladi
      console.error("Sozlamalarni backendga saqlab bo'lmadi:", error);
      setSaveError(error?.response?.data?.detail || error?.message || "Server bilan bog'lanib bo'lmadi");
    }
  };

  const saveWorkType = React.useCallback(async (t: WorkType) => {
    setSettings(prev => {
      const exists = prev.workTypes.some(x => x.key === t.key);
      const next: AppSettings = {
        ...prev,
        workTypes: exists
          ? prev.workTypes.map(x => (x.key === t.key ? t : x))
          : [...prev.workTypes, t],
      };
      saveToBackendAndLocal(next);
      return next;
    });
  }, []);

  const deleteWorkType = React.useCallback(async (key: string) => {
    setSettings(prev => {
      const next: AppSettings = {
        ...prev,
        workTypes: prev.workTypes.filter(x => x.key !== key),
      };
      saveToBackendAndLocal(next);
      return next;
    });
  }, []);

  const updateLimits = React.useCallback(async (nearLimit: number, toInterval: number) => {
    setSettings(prev => {
      const next: AppSettings = { ...prev, nearLimit, toInterval };
      saveToBackendAndLocal(next);
      return next;
    });
  }, []);

  const metaMap = React.useMemo(
    () => Object.fromEntries(settings.workTypes.map(t => [t.key, t])),
    [settings.workTypes]
  );

  const value = React.useMemo<Ctx>(
    () => ({ settings, metaMap, saveWorkType, deleteWorkType, updateLimits, isLoading, saveError, clearSaveError }),
    [settings, metaMap, saveWorkType, deleteWorkType, updateLimits, isLoading, saveError, clearSaveError]
  );

  if (isLoading) {
    return <div className="h-screen w-full flex items-center justify-center bg-slate-50">Yuklanmoqda...</div>;
  }

  return (
    <SettingsContext.Provider value={value}>
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  const ctx = React.useContext(SettingsContext);
  if (!ctx) throw new Error("useSettings must be used within SettingsProvider");
  return ctx;
}

/* ═══════════════ ICON HELPER ═══════════════ */
export function TypeIcon({ icon, className }: { icon: string; className?: string }) {
  const map: Record<string, React.ComponentType<{ className?: string }>> = {
    check: CheckCircle2Icon,
    droplet: DropletIcon,
    refresh: RefreshCwIcon,
    sparkles: SparklesIcon,
    settings: SettingsIcon,
    wrench: WrenchIcon,
    timer: TimerIcon,
    gauge: GaugeIcon,
    package: PackageIcon,
    flame: FlameIcon,
  };
  const I = map[icon] || WrenchIcon;
  return <I className={className} />;
}