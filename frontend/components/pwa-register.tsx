"use client";

/**
 * PWA: service worker ro'yxatdan o'tkazish, "Ilovani o'rnatish" tugmasi va "Yangi versiya" xabari.
 * - Faqat production build da va xavfsiz manzilda (https yoki localhost) ishlaydi — brauzer talabi.
 * - Kiosk akkauntida yangi versiya so'ramasdan qo'llanadi (24/7 ekranda hech kim tugma bosmaydi).
 */
import { useEffect, useRef, useState } from "react";
import { DownloadIcon, RefreshCwIcon, XIcon } from "lucide-react";
import { getSession } from "@/services/auth";
import { useI18nTheme } from "@/lib/i18n-theme";

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: "accepted" | "dismissed" }>;
}

const DISMISS_KEY = "txk_pwa_install_dismissed";

function isStandalone(): boolean {
  if (typeof window === "undefined") return false;
  return window.matchMedia("(display-mode: standalone)").matches ||
    // iOS Safari
    (navigator as unknown as { standalone?: boolean }).standalone === true;
}

export function PwaRegister() {
  const { locale } = useI18nTheme();
  const L = (uz: string, ru: string) => (locale === "ru" ? ru : uz);
  const [installEvt, setInstallEvt] = useState<BeforeInstallPromptEvent | null>(null);
  const [waiting, setWaiting] = useState<ServiceWorker | null>(null);
  const updateRequested = useRef(false);

  // Service worker
  useEffect(() => {
    if (process.env.NODE_ENV !== "production") return;
    if (!("serviceWorker" in navigator) || !window.isSecureContext) return;

    // Faqat yangilanishni O'ZIMIZ so'raganda qayta yuklaymiz (birinchi o'rnatishda sahifa yangilanmasin)
    let reloading = false;
    const onControllerChange = () => {
      if (reloading || !updateRequested.current) return;
      reloading = true;
      window.location.reload();
    };
    navigator.serviceWorker.addEventListener("controllerchange", onControllerChange);

    const isKiosk = (getSession()?.user?.role || "").toLowerCase() === "kiosk";
    const offer = (sw: ServiceWorker) => {
      if (isKiosk) {
        updateRequested.current = true;
        sw.postMessage("SKIP_WAITING");
      } else setWaiting(sw);
    };

    let timer: ReturnType<typeof setInterval> | undefined;
    navigator.serviceWorker.register("/sw.js", { scope: "/" }).then((reg) => {
      if (reg.waiting && navigator.serviceWorker.controller) offer(reg.waiting);
      reg.addEventListener("updatefound", () => {
        const sw = reg.installing;
        if (!sw) return;
        sw.addEventListener("statechange", () => {
          // controller bor bo'lsa — bu birinchi o'rnatish emas, YANGI versiya
          if (sw.state === "installed" && navigator.serviceWorker.controller) offer(sw);
        });
      });
      // Uzoq ochiq turadigan ekranlar (kiosk) ham yangilanishni bilsin: har 30 daqiqada tekshiradi
      timer = setInterval(() => reg.update().catch(() => {}), 30 * 60 * 1000);
    }).catch(() => { /* SW ishlamasa ham sayt odatdagidek ishlayveradi */ });

    return () => {
      navigator.serviceWorker.removeEventListener("controllerchange", onControllerChange);
      if (timer) clearInterval(timer);
    };
  }, []);

  // "O'rnatish" taklifi (Chrome / Edge)
  useEffect(() => {
    const onPrompt = (e: Event) => {
      e.preventDefault();
      let dismissed = false;
      try { dismissed = localStorage.getItem(DISMISS_KEY) === "1"; } catch { /* storage yo'q */ }
      if (!dismissed && !isStandalone()) setInstallEvt(e as BeforeInstallPromptEvent);
    };
    const onInstalled = () => setInstallEvt(null);
    window.addEventListener("beforeinstallprompt", onPrompt);
    window.addEventListener("appinstalled", onInstalled);
    return () => {
      window.removeEventListener("beforeinstallprompt", onPrompt);
      window.removeEventListener("appinstalled", onInstalled);
    };
  }, []);

  const install = async () => {
    if (!installEvt) return;
    await installEvt.prompt();
    await installEvt.userChoice.catch(() => null);
    setInstallEvt(null);
  };

  const dismiss = () => {
    try { localStorage.setItem(DISMISS_KEY, "1"); } catch { /* storage yo'q */ }
    setInstallEvt(null);
  };

  if (!waiting && !installEvt) return null;

  return (
    <div className="fixed bottom-4 right-4 z-[60] flex flex-col gap-2 max-w-[calc(100vw-2rem)] print:hidden">
      {waiting && (
        <div className="flex items-center gap-2.5 rounded-xl border border-blue-200 dark:border-blue-800 bg-white dark:bg-slate-900 px-3.5 py-2.5 shadow-xl text-[12px] text-slate-800 dark:text-slate-100">
          <RefreshCwIcon className="size-4 text-blue-600 shrink-0" />
          <span className="font-semibold">{L("Dasturning yangi versiyasi tayyor", "Доступна новая версия")}</span>
          <button
            type="button"
            onClick={() => { updateRequested.current = true; waiting.postMessage("SKIP_WAITING"); }}
            className="ml-1 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-bold px-3 py-1.5"
          >
            {L("Yangilash", "Обновить")}
          </button>
        </div>
      )}
      {installEvt && (
        <div className="flex items-center gap-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3.5 py-2.5 shadow-xl text-[12px] text-slate-800 dark:text-slate-100">
          <img src="/icons/icon-192.png" alt="" className="size-7 shrink-0" />
          <span className="font-semibold">{L("Jurnalni kompyuterga ilova sifatida o'rnatish", "Установить журнал как приложение")}</span>
          <button
            type="button"
            onClick={install}
            className="ml-1 inline-flex items-center gap-1 rounded-lg bg-slate-900 dark:bg-blue-600 hover:opacity-90 text-white font-bold px-3 py-1.5"
          >
            <DownloadIcon className="size-3.5" /> {L("O'rnatish", "Установить")}
          </button>
          <button type="button" onClick={dismiss} className="text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 p-0.5" title={L("Kerak emas", "Не нужно")}>
            <XIcon className="size-4" />
          </button>
        </div>
      )}
    </div>
  );
}
