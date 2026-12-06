"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  WifiOffIcon,
  RefreshCwIcon,
  ActivityIcon,
  SunIcon,
  MoonIcon,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { useI18nTheme } from "@/lib/i18n-theme";

export default function OfflinePage() {
  const router = useRouter();
  const { t, locale, setLocale, theme, toggleTheme } = useI18nTheme();
  const [online, setOnline] = useState(
    typeof navigator !== "undefined" ? navigator.onLine : true
  );
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    const handleOnline = () => {
      setOnline(true);
      router.replace("/");
    };
    const handleOffline = () => setOnline(false);

    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);

    return () => {
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, [router]);

  const handleRetry = () => {
    setChecking(true);
    setTimeout(() => {
      if (typeof navigator !== "undefined" && navigator.onLine) {
        window.location.href = "/";
      } else {
        setChecking(false);
      }
    }, 1200);
  };

  return (
    <div className="relative min-h-screen w-full flex items-center justify-center p-4 bg-slate-50 dark:bg-slate-950 font-sans transition-colors">
      {/* Til va tema */}
      <div className="absolute top-4 right-4 flex items-center gap-2">
        <div className="flex rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-0.5">
          <button
            type="button"
            onClick={() => setLocale("uz")}
            className={cn(
              "px-2.5 py-1 text-[11px] font-bold rounded-md transition-colors",
              locale === "uz"
                ? "bg-blue-600 text-white"
                : "text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            )}
          >
            {t("lang_uz")}
          </button>
          <button
            type="button"
            onClick={() => setLocale("ru")}
            className={cn(
              "px-2.5 py-1 text-[11px] font-bold rounded-md transition-colors",
              locale === "ru"
                ? "bg-blue-600 text-white"
                : "text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            )}
          >
            {t("lang_ru")}
          </button>
        </div>

        <button
          type="button"
          onClick={toggleTheme}
          title={theme === "light" ? t("night_mode") : t("day_mode")}
          className="size-8 flex items-center justify-center rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
        >
          {theme === "light" ? (
            <MoonIcon className="size-4" />
          ) : (
            <SunIcon className="size-4" />
          )}
        </button>
      </div>

      <Card className="p-8 sm:p-10 text-center max-w-md w-full bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-white shadow-2xl rounded-2xl space-y-6">
        {/* Ikonka */}
        <div className="relative mx-auto w-20 h-20 rounded-2xl bg-amber-500/10 border border-amber-500/20 flex items-center justify-center">
          <WifiOffIcon className="size-10 text-amber-500 animate-pulse" />
          <span className="absolute -top-1 -right-1 flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-rose-500"></span>
          </span>
        </div>

        {/* Matnlar */}
        <div className="space-y-2">
          <span className="text-[10px] font-bold uppercase tracking-wider text-amber-600 dark:text-amber-400 bg-amber-500/10 px-3 py-1 rounded-full border border-amber-500/20">
            {t("off_badge")}
          </span>
          <h1 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white pt-1">
            {t("off_title")}
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed max-w-xs mx-auto">
            {t("off_desc")}
          </p>
        </div>

        {/* Harakat tugmasi */}
        <div className="pt-2">
          <Button
            onClick={handleRetry}
            disabled={checking}
            className="w-full h-11 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-lg shadow-blue-600/30 transition-all active:scale-[0.99]"
          >
            <RefreshCwIcon
              className={cn("size-4 mr-2", checking && "animate-spin")}
            />
            {checking ? t("off_btn_checking") : t("off_btn_retry")}
          </Button>
        </div>

        {/* Footer */}
        <div className="pt-2 border-t border-slate-200 dark:border-slate-800/80 flex items-center justify-center gap-2 text-[11px] text-slate-500">
          <ActivityIcon className="size-3.5 text-blue-500" />
          <span>{t("off_footer")}</span>
        </div>
      </Card>
    </div>
  );
}