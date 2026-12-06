"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { login, getSession, getDefaultRoute } from "@/services/auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Loader2, ShieldCheckIcon, WifiOffIcon, UserIcon,
  LockIcon, EyeIcon, EyeOffIcon, ArrowRightIcon,
  ActivityIcon, TruckIcon, CheckCircle2Icon, ClockIcon,
  SunIcon, MoonIcon
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useI18nTheme } from "@/lib/i18n-theme";

export default function LoginPage() {
  const router = useRouter();
  const { locale, setLocale, theme, toggleTheme, t } = useI18nTheme();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [online, setOnline] = useState(typeof navigator !== "undefined" ? navigator.onLine : true);

  useEffect(() => {
    const s = getSession();
    if (s?.user) {
      router.replace(getDefaultRoute(s.user.role));
    }

    const on = () => setOnline(true);
    const off = () => setOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, [router]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!online) {
      setError(t("lgn_no_net"));
      return;
    }
    setError("");
    setLoading(true);

    try {
      const session = await login(username.trim(), password);
      router.replace(getDefaultRoute(session.user.role));
    } catch (err: any) {
      setError(err?.message || t("lgn_err_invalid"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen w-full flex bg-slate-950 font-sans selection:bg-blue-600 selection:text-white">
      
      {/* ═══════════════ CHAP TOMON: LOGIN FORMASI (DARK & LIGHT REJIMGA MOS) ═══════════════ */}
      <div className="w-full lg:w-[48%] xl:w-[42%] min-h-screen flex flex-col justify-between p-6 sm:p-10 lg:p-14 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 z-10 shadow-2xl border-r border-slate-200 dark:border-slate-800 transition-colors">
        
        {/* Yuqori qism: Logotip + Til (UZ/RU) + Mavzu (Kunduzgi/Tungi) */}
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <img src="/txn.png" alt="TXN" className="size-9 shrink-0 rounded-lg object-contain" />
            <div>
              <span className="text-base font-black text-slate-900 dark:text-white tracking-tight block">
                {t("system_name")}
              </span>
              <span className="text-[10.5px] font-semibold text-slate-400 block -mt-0.5 uppercase tracking-wider">
                {t("system_sub")}
              </span>
            </div>
          </div>

          {/* Til va Mavzu boshqaruvi */}
          <div className="flex items-center gap-2">
            {/* UZ / RU tanlash */}
            <div className="flex items-center rounded-lg bg-slate-100 dark:bg-slate-800 p-0.5 border border-slate-200 dark:border-slate-700">
              <button
                type="button"
                onClick={() => setLocale("uz")}
                className={cn(
                  "px-2.5 py-1 text-xs font-bold rounded-md transition-all",
                  locale === "uz"
                    ? "bg-white dark:bg-slate-900 text-blue-700 dark:text-blue-400 shadow-xs"
                    : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
                )}
              >
                UZ
              </button>
              <button
                type="button"
                onClick={() => setLocale("ru")}
                className={cn(
                  "px-2.5 py-1 text-xs font-bold rounded-md transition-all",
                  locale === "ru"
                    ? "bg-white dark:bg-slate-900 text-blue-700 dark:text-blue-400 shadow-xs"
                    : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"
                )}
              >
                RU
              </button>
            </div>

            {/* Kunduzgi / Tungi rejim tugmasi */}
            <button
              type="button"
              onClick={toggleTheme}
              title={theme === "light" ? t("night_mode") : t("day_mode")}
              className="flex size-9 items-center justify-center rounded-lg border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              {theme === "light" ? (
                <MoonIcon className="size-4" />
              ) : (
                <SunIcon className="size-4 text-amber-400" />
              )}
            </button>
          </div>
        </div>

        {/* Asosiy forma qismi */}
        <div className="my-auto py-8 max-w-sm w-full mx-auto space-y-6">
          <div className="space-y-1.5 text-center">
            <h1 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white tracking-tight">
              {t("lgn_title")}
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {t("lgn_sub")}
            </p>
          </div>

          {/* Tarmoq yo'qligi haqida ogohlantirish */}
          {!online && (
            <div className="flex items-center gap-2.5 p-3 rounded-xl bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-800 text-xs text-rose-700 dark:text-rose-300 font-medium animate-pulse">
              <WifiOffIcon className="size-4 shrink-0" />
              <span>{t("lgn_no_net")}</span>
            </div>
          )}

          <form onSubmit={submit} className="space-y-4">
            {/* Login kiritish */}
            <div className="space-y-1.5">
              <Label className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                <UserIcon className="size-3.5 text-slate-400" /> {t("lgn_username_lbl")}
              </Label>
              <Input
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder={t("lgn_username_ph")}
                autoFocus
                autoComplete="username"
                className="h-11 text-xs bg-slate-50/70 dark:bg-slate-800 border-slate-200 dark:border-slate-700 focus:bg-white dark:focus:bg-slate-900 text-slate-900 dark:text-white rounded-xl transition-all"
                required
              />
            </div>

            {/* Parol kiritish */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                  <LockIcon className="size-3.5 text-slate-400" /> {t("lgn_password_lbl")}
                </Label>
              </div>
              <div className="relative">
                <Input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  autoComplete="current-password"
                  className="h-11 text-xs bg-slate-50/70 dark:bg-slate-800 border-slate-200 dark:border-slate-700 focus:bg-white dark:focus:bg-slate-900 text-slate-900 dark:text-white pr-10 rounded-xl transition-all font-mono"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors p-1"
                >
                  {showPassword ? (
                    <EyeOffIcon className="size-4" />
                  ) : (
                    <EyeIcon className="size-4" />
                  )}
                </button>
              </div>
            </div>

            {/* Xatolik xabari */}
            {error && (
              <div className="text-xs text-rose-700 dark:text-rose-300 bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-800 rounded-xl p-3 flex items-start gap-2.5 shadow-sm">
                <span className="text-sm shrink-0">⚠️</span>
                <span className="font-medium leading-relaxed">{error}</span>
              </div>
            )}

            {/* Kirish tugmasi */}
            <Button
              type="submit"
              disabled={loading || !online || !username.trim() || !password}
              className="w-full h-11 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-lg shadow-blue-500/25 transition-all active:scale-[0.99] flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <Loader2 className="size-4 animate-spin" />
                  <span>{t("lgn_btn_checking")}</span>
                </>
              ) : (
                <>
                  <span>{t("lgn_btn_submit")}</span>
                  <ArrowRightIcon className="size-4" />
                </>
              )}
            </Button>
          </form>

          {/* Pastki eslatma */}
          <div className="pt-2 text-center">
            <p className="text-[11px] text-slate-400">
              {t("lgn_footer_hint")}
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-[11px] text-slate-400">
          <span>© {new Date().getFullYear()} NKMK AJ</span>
          <span className="font-mono">v3.0.0</span>
        </div>
      </div>

      {/* ═══════════════ O'NG TOMON: KREATIV RASM VA BRAND ═══════════════ */}
      <div className="hidden lg:flex flex-1 relative overflow-hidden bg-slate-900 flex-col justify-between p-12 text-white">
        <div className="absolute inset-0 z-0">
          <Image
            src="/images/asosiy.png"
            alt="TXK Texnika va Konchilik"
            fill
            priority
            className="object-cover object-center scale-105 filter brightness-75 contrast-110"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/60 to-slate-900/30 backdrop-blur-[1px]" />
          <div className="absolute inset-0 bg-blue-950/20 mix-blend-multiply" />
        </div>

        <div className="relative z-10 flex justify-end">
          <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-md px-3.5 py-1.5 rounded-full border border-white/15 text-xs">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
            <span className="font-medium text-slate-200">{t("lgn_active_badge")}</span>
          </div>
        </div>

        <div className="relative z-10 max-w-xl space-y-6">
          <div className="space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-blue-600/80 border border-blue-400/30 text-xs font-bold text-white shadow-lg">
              <TruckIcon className="size-4" />
              <span>{t("lgn_dept_badge")}</span>
            </div>
            <h2 className="text-3xl xl:text-4xl font-black leading-tight text-white tracking-tight">
              {t("lgn_hero_title")}
            </h2>
            <p className="text-xs xl:text-sm text-slate-300 leading-relaxed font-normal">
              {t("lgn_hero_desc")}
            </p>
          </div>

          <div className="grid grid-cols-3 gap-3 pt-2">
            <div className="p-3.5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/10 space-y-1">
              <div className="flex items-center gap-1.5 text-blue-400 text-xs font-bold">
                <CheckCircle2Icon className="size-4" /> {t("lgn_feat1_title")}
              </div>
              <div className="text-[11px] text-slate-300">
                {t("lgn_feat1_desc")}
              </div>
            </div>

            <div className="p-3.5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/10 space-y-1">
              <div className="flex items-center gap-1.5 text-emerald-400 text-xs font-bold">
                <ClockIcon className="size-4" /> {t("lgn_feat2_title")}
              </div>
              <div className="text-[11px] text-slate-300">
                {t("lgn_feat2_desc")}
              </div>
            </div>

            <div className="p-3.5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/10 space-y-1">
              <div className="flex items-center gap-1.5 text-purple-400 text-xs font-bold">
                <ShieldCheckIcon className="size-4" /> {t("lgn_feat3_title")}
              </div>
              <div className="text-[11px] text-slate-300">
                {t("lgn_feat3_desc")}
              </div>
            </div>
          </div>
        </div>

        <div className="relative z-10 pt-4 border-t border-white/10 flex items-center justify-between text-xs text-slate-400">
          <span>{t("lgn_nkmk_name")}</span>
          <span>{t("lgn_nkmk_motto")}</span>
        </div>
      </div>

    </div>
  );
}