"use client";

import { useRef } from "react";
import { RadioIcon, WifiOffIcon, X } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";

export type ScanState = "waiting" | "processing" | "success" | "error";

export const SUCCESS_CLOSE_MS = 1800;
export const ERROR_RESET_MS = 3500;

export interface RfidOrderInfo {
  garageNumber: string;
  workName: string;
  workerName?: string | null;
}

interface Props {
  open: boolean;
  action: "start" | "finish" | "decline" | null;
  order: RfidOrderInfo | null;
  title: string;
  state: ScanState;
  scannedName?: string | null;
  scannedUid?: string | null;
  errorMessage?: string | null;
  locale: string;
  /** RFID qurilma/ko'prik ulanmagan bo'lsa — karta kutilayotganda ko'rsatiladi */
  deviceWarning?: { title: string; text: string } | null;
  labels: {
    tech: string;
    task: string;
    worker: string;
    cancel?: string;
  };
  onCancel: () => void;
}

const THEME: Record<ScanState, { main: string; dark: string }> = {
  waiting: { main: "#2563eb", dark: "#1e40af" },
  processing: { main: "#4f46e5", dark: "#3730a3" },
  success: { main: "#059669", dark: "#047857" },
  error: { main: "#e11d48", dark: "#be123c" },
};

const STATES: ScanState[] = [
  "waiting",
  "processing",
  "success",
  "error",
];

function texts(locale: string, action: "start" | "finish" | "decline") {
  const ru = locale === "ru";

  return {
    header: ru ? "RFID-сканирование" : "RFID skanerlash",
    waitingH: ru
      ? "Kartani skanerga tekkizing"
      : "Kartani skanerga tekkizing",
    waitingP: ru
      ? "Считыватель прочитает карту автоматически"
      : "Skaner kartani avtomatik o'qiydi",
    processingH: ru
      ? "Проверка карты…"
      : "Karta tekshirilmoqda…",
    successH: ru ? "Подтверждено" : "Tasdiqlandi",
    successP:
      action === "start"
        ? ru
          ? "Работа начата"
          : "Ish boshlandi"
        : action === "decline"
          ? ru
            ? "Возвращено мастеру"
            : "Ustaga qaytarildi"
          : ru
            ? "Работа завершена"
            : "Ish yakunlandi",
    errorH: ru ? "Отказано" : "Rad etildi",
    errorFallback: ru
      ? "Карта не подходит"
      : "Karta mos kelmadi",
  };
}

/* =========================================================
   RFID ANIMATION STYLES
========================================================= */

const CSS = `
.rfid-stage{
  position:relative;
  margin:0 auto;
  height:240px;
  width:100%;
  max-width:340px;
  overflow:hidden;
  border-radius:24px;
  isolation:isolate;
}

.rfid-stage[data-state=error]{
  animation:rfid-shake .6s ease-in-out;
}

@keyframes rfid-shake{
  0%,100%{transform:translateX(0)}
  15%{transform:translateX(-5px)}
  30%{transform:translateX(5px)}
  45%{transform:translateX(-4px)}
  60%{transform:translateX(4px)}
  75%{transform:translateX(-2px)}
  90%{transform:translateX(2px)}
}

.rfid-bg{
  position:absolute;
  inset:0;
  opacity:0;
  transition:opacity .8s ease;
}

.rfid-stage[data-state=waiting] .rfid-bg-waiting,
.rfid-stage[data-state=processing] .rfid-bg-processing,
.rfid-stage[data-state=success] .rfid-bg-success,
.rfid-stage[data-state=error] .rfid-bg-error{
  opacity:1;
}

.rfid-fade{
  opacity:0;
  transition:opacity .5s ease;
}

.rfid-stage[data-state=waiting] .rfid-on-waiting,
.rfid-stage[data-state=processing] .rfid-on-processing,
.rfid-stage[data-state=error] .rfid-on-error{
  opacity:1;
}

.rfid-anchor{
  position:absolute;
  left:50%;
  width:0;
  height:0;
}

.rfid-ring{
  position:absolute;
  left:-65px;
  top:-65px;
  width:130px;
  height:130px;
  border-radius:9999px;
  border:1.5px solid var(--rc);
  opacity:0;
  animation:rfid-ring 2.8s ease-out infinite;
}

.rfid-ring-slow{
  animation-duration:2s;
}

@keyframes rfid-ring{
  0%{
    transform:scale(.4);
    opacity:.55;
  }
  100%{
    transform:scale(2);
    opacity:0;
  }
}

.rfid-reader{
  position:absolute;
  left:50%;
  top:0;
  width:280px;
  height:240px;
  margin-left:-140px;
  opacity:0;
  transform:scale(.92) translateY(8px);
  filter:blur(2px);
  transition:
    opacity .6s ease,
    transform .8s cubic-bezier(.22,1,.36,1),
    filter .6s ease;
}

.rfid-stage[data-state=waiting] .rfid-reader,
.rfid-stage[data-state=processing] .rfid-reader{
  opacity:1;
  transform:none;
  filter:none;
}

.rfid-led{
  animation:rfid-led 2s ease-in-out infinite;
}

@keyframes rfid-led{
  0%,100%{opacity:.35}
  50%{opacity:1}
}

.rfid-reader-glow{
  animation:rfid-reader-glow 2.5s ease-in-out infinite;
}

@keyframes rfid-reader-glow{
  0%,100%{opacity:.35}
  50%{opacity:.8}
}

.rfid-card-hint{
  opacity:0;
  transition:opacity .5s ease;
}

.rfid-stage[data-state=waiting] .rfid-card-hint{
  opacity:1;
}

.rfid-card-set{
  opacity:0;
  transition:opacity .55s ease;
}

.rfid-stage[data-state=processing] .rfid-card-set,
.rfid-stage[data-state=success] .rfid-card-set,
.rfid-stage[data-state=error] .rfid-card-set{
  opacity:1;
}

.rfid-card-fly{
  transform-origin:140px 75px;
  animation:rfid-fly 3.8s cubic-bezier(.45,0,.25,1) infinite;
}

@keyframes rfid-fly{
  0%{
    transform:translate(45px,145px) rotate(13deg) scale(1.05);
    opacity:0;
  }
  14%{
    transform:translate(45px,145px) rotate(13deg) scale(1.05);
    opacity:1;
  }
  44%{
    transform:translate(0,0) rotate(0) scale(1);
    opacity:1;
  }
  51%{
    transform:translate(0,0) rotate(0) scale(.97);
    opacity:1;
  }
  58%{
    transform:translate(0,0) rotate(0) scale(1);
    opacity:1;
  }
  74%{
    transform:translate(0,0) rotate(0) scale(1);
    opacity:1;
  }
  100%{
    transform:translate(45px,145px) rotate(13deg) scale(1.05);
    opacity:0;
  }
}

.rfid-sweep-in{
  animation:rfid-sweep 1.7s ease-in-out infinite alternate;
}

@keyframes rfid-sweep{
  from{transform:translateY(0)}
  to{transform:translateY(52px)}
}

.rfid-spin{
  transform-origin:140px 75px;
  animation:rfid-spin 1.6s linear infinite;
}

@keyframes rfid-spin{
  to{transform:rotate(360deg)}
}

.rfid-signal{
  transform-origin:140px 100px;
  animation:rfid-signal 1.8s ease-in-out infinite;
}

@keyframes rfid-signal{
  0%,100%{opacity:.3;transform:scale(.92)}
  50%{opacity:1;transform:scale(1.06)}
}

.rfid-badge{
  position:absolute;
  left:50%;
  top:105px;
  width:100px;
  height:100px;
  margin:-50px 0 0 -50px;
  border-radius:9999px;
  display:flex;
  align-items:center;
  justify-content:center;
  opacity:0;
  transform:scale(.6);
  transition:
    opacity .5s ease,
    transform .8s cubic-bezier(.34,1.45,.64,1);
}

.rfid-stage[data-state=success] .rfid-badge-success,
.rfid-stage[data-state=error] .rfid-badge-error{
  opacity:1;
  transform:scale(1);
}

.rfid-stroke{
  stroke-dasharray:1;
  stroke-dashoffset:1;
  transition:stroke-dashoffset 0s linear .8s;
}

.rfid-stage[data-state=success] .rfid-badge-success .rfid-stroke,
.rfid-stage[data-state=error] .rfid-badge-error .rfid-stroke{
  stroke-dashoffset:0;
  transition:stroke-dashoffset .6s ease-in-out .3s;
}

.rfid-stage[data-state=error] .rfid-badge-error .rfid-stroke-2{
  transition-delay:.6s;
}

.rfid-burst{
  position:absolute;
  left:-60px;
  top:-60px;
  width:120px;
  height:120px;
  border-radius:9999px;
  border:3px solid #059669;
  opacity:0;
}

.rfid-stage[data-state=success] .rfid-burst{
  animation:rfid-burst 1.2s ease-out .1s forwards;
}

@keyframes rfid-burst{
  0%{transform:scale(.7);opacity:.5}
  100%{transform:scale(2.3);opacity:0}
}

.rfid-spark{
  position:absolute;
  left:-4px;
  top:-4px;
  width:8px;
  height:8px;
  border-radius:9999px;
  opacity:0;
}

.rfid-stage[data-state=success] .rfid-spark{
  animation:rfid-spark 1.1s ease-out .2s forwards;
}

@keyframes rfid-spark{
  0%{
    transform:rotate(var(--a)) translateY(-46px) scale(1);
    opacity:1;
  }
  100%{
    transform:rotate(var(--a)) translateY(-96px) scale(.3);
    opacity:0;
  }
}

.rfid-bar{
  width:100%;
  animation-name:rfid-bar;
  animation-timing-function:linear;
  animation-fill-mode:forwards;
}

@keyframes rfid-bar{
  from{width:100%}
  to{width:0}
}

@media (prefers-reduced-motion:reduce){
  .rfid-ring,
  .rfid-spin,
  .rfid-sweep-in,
  .rfid-led,
  .rfid-burst,
  .rfid-spark,
  .rfid-reader-glow,
  .rfid-signal{
    animation:none!important;
  }

  .rfid-stage[data-state=error]{
    animation:none;
  }

  .rfid-card-fly{
    animation:none;
    opacity:1;
    transform:none;
  }
}
`;

/* =========================================================
   MAIN COMPONENT
========================================================= */

export function RfidScanDialog({
  open,
  action,
  order,
  title,
  state,
  scannedName,
  scannedUid,
  errorMessage,
  locale,
  deviceWarning,
  labels,
  onCancel,
}: Props) {
  const lastRef = useRef<{
    order: RfidOrderInfo;
    action: "start" | "finish" | "decline";
    title: string;
  } | null>(null);

  if (order && action) {
    lastRef.current = { order, action, title };
  }

  const cur = lastRef.current;
  if (!cur) return null;

  const tx = texts(locale, cur.action);
  const th = THEME[state];
  const person = scannedName || cur.order.workerName || "";

  const renderText = (s: ScanState) => {
    const color = THEME[s].main;

    switch (s) {
      case "waiting":
        return (
          <>
            <h3 className="text-base font-black" style={{ color }}>
              {tx.waitingH}
            </h3>
            <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
              {tx.waitingP}
            </p>
          </>
        );

      case "processing":
        return (
          <>
            <h3 className="text-base font-black" style={{ color }}>
              {tx.processingH}
            </h3>
            {scannedUid && (
              <p className="font-mono text-[11px] text-slate-400">
                UID: {scannedUid}
              </p>
            )}
          </>
        );

      case "success":
        return (
          <>
            <h3 className="text-lg font-black" style={{ color }}>
              {tx.successH}
            </h3>
            {person && (
              <p className="text-sm font-extrabold text-slate-900 dark:text-white">
                {person}
              </p>
            )}
            <p className="text-xs font-semibold text-slate-500 dark:text-slate-400">
              {tx.successP}
            </p>
          </>
        );

      case "error":
        return (
          <>
            <h3 className="text-lg font-black" style={{ color }}>
              {tx.errorH}
            </h3>
            <p className="mx-auto max-w-[300px] rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs font-semibold leading-snug text-rose-800 dark:border-rose-800 dark:bg-rose-950/60 dark:text-rose-300">
              {errorMessage || tx.errorFallback}
            </p>
            {scannedUid && (
              <p className="font-mono text-[10px] text-rose-500">
                UID: {scannedUid}
              </p>
            )}
          </>
        );
    }
  };

  return (
    <Dialog
      open={open}
      onOpenChange={(o) => {
        if (!o && state !== "processing") onCancel();
      }}
    >
      {/* 
        ⚠️ DIQQAT: [&>button]:hidden qo'yildi!
        Bu Shadcn'ning burchakda havoda osilib turadigan alohida suzuvchi 
        <DialogPrimitive.Close> tugmasini BUTUNLAY o'chiradi.
      */}
      <DialogContent 
        className="max-w-md rounded-3xl border-slate-200 bg-white p-5 text-center text-slate-900 shadow-2xl dark:border-slate-800 dark:bg-slate-900 dark:text-slate-100 [&>button]:hidden"
      >
        <style>{CSS}</style>

        <DialogTitle className="sr-only">{cur.title}</DialogTitle>
        <DialogDescription className="sr-only">
          {tx.header}
        </DialogDescription>

        <div className="space-y-3.5">

          {/* HEADER: Yagona, toza X tugmasi shu qator ichiga chiroyli qo'yildi */}
          <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-slate-800">
            <div className="flex items-center gap-2">
              <div
                className="flex size-8 items-center justify-center rounded-xl"
                style={{
                  background: `${th.main}1a`,
                  color: th.main,
                  transition: "background-color .5s ease, color .5s ease",
                }}
              >
                <RadioIcon className="size-4" />
              </div>

              <span className="text-xs font-extrabold uppercase tracking-wide text-slate-700 dark:text-slate-300">
                {tx.header}
              </span>
            </div>

            <div className="flex items-center gap-2">
              {/* Tartibli, bir tekis turuvchi yopish tugmasi */}
              <button
                type="button"
                onClick={onCancel}
                disabled={state === "processing"}
                aria-label="Yopish"
                className="flex size-7 items-center justify-center rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 dark:hover:text-slate-200 transition-colors"
              >
                <X className="size-4" />
              </button>
            </div>
          </div>

          {/* AMAL NOMI */}
          <div
            className="inline-block rounded-full px-3.5 py-1 text-[11px] font-black uppercase tracking-wide text-white"
            style={{
              background: th.main,
              transition: "background-color .5s ease",
            }}
          >
            {cur.title}
          </div>

          {/* QURILMA ULANMAGAN — ishchi "ishlamayapti" deb qayta-qayta urmasin */}
          {deviceWarning && state === "waiting" && (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-2xl border border-amber-300 bg-amber-50 px-3 py-2.5 text-left dark:border-amber-800 dark:bg-amber-950/60"
            >
              <WifiOffIcon className="mt-0.5 size-5 shrink-0 text-amber-600 dark:text-amber-400" />
              <div className="space-y-0.5">
                <p className="text-sm font-black text-amber-800 dark:text-amber-300">
                  {deviceWarning.title}
                </p>
                <p className="text-xs font-semibold leading-snug text-amber-800/90 dark:text-amber-300/90">
                  {deviceWarning.text}
                </p>
              </div>
            </div>
          )}

          {/* RFID SAHNA */}
          <div className="rfid-stage" data-state={state}>
            {STATES.map((s) => (
              <div
                key={s}
                className={`rfid-bg rfid-bg-${s}`}
                style={{
                  background: `radial-gradient(circle at 50% 42%, ${THEME[s].main}26 0%, transparent 68%)`,
                }}
              />
            ))}

            <div
              className="rfid-anchor rfid-fade rfid-on-waiting"
              style={{
                top: 75,
                ["--rc" as any]: THEME.waiting.main,
              }}
            >
              {[0, 1.05, 2.1].map((d) => (
                <span
                  key={d}
                  className="rfid-ring"
                  style={{ animationDelay: `${d}s` }}
                />
              ))}
            </div>

            <div
              className="rfid-anchor rfid-fade rfid-on-error"
              style={{
                top: 105,
                ["--rc" as any]: THEME.error.main,
              }}
            >
              {[0, 0.65].map((d) => (
                <span
                  key={d}
                  className="rfid-ring rfid-ring-slow"
                  style={{ animationDelay: `${d}s` }}
                />
              ))}
            </div>

            <svg
              className="rfid-reader"
              viewBox="0 0 280 240"
              aria-hidden="true"
            >
              <defs>
                <linearGradient id="rfid-device-body" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#263b59" />
                  <stop offset="50%" stopColor="#172b46" />
                  <stop offset="100%" stopColor="#0b172b" />
                </linearGradient>

                <linearGradient id="rfid-device-front" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#304766" />
                  <stop offset="100%" stopColor="#152942" />
                </linearGradient>

                <linearGradient id="rfid-card-g" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#ffffff" />
                  <stop offset="100%" stopColor="#edf2f8" />
                </linearGradient>

                <linearGradient id="rfid-contactless" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#60a5fa" />
                  <stop offset="100%" stopColor="#2563eb" />
                </linearGradient>

                <filter id="rfid-device-shadow" x="-40%" y="-40%" width="180%" height="180%">
                  <feGaussianBlur stdDeviation="7" />
                </filter>
              </defs>

              <ellipse
                cx="140"
                cy="193"
                rx="82"
                ry="12"
                fill="#0f172a"
                opacity=".14"
                filter="url(#rfid-device-shadow)"
              />

              <rect
                x="58"
                y="22"
                width="164"
                height="166"
                rx="25"
                fill="url(#rfid-device-body)"
                stroke="#526985"
                strokeWidth="1.2"
              />

              <rect
                x="62"
                y="26"
                width="156"
                height="158"
                rx="22"
                fill="none"
                stroke="#ffffff"
                strokeOpacity=".12"
              />

              <rect
                x="68"
                y="32"
                width="144"
                height="146"
                rx="19"
                fill="url(#rfid-device-front)"
              />

              <circle
                cx="140"
                cy="45"
                r="3.5"
                fill="#4ade80"
                className="rfid-led"
              />

              <circle
                cx="140"
                cy="45"
                r="7"
                fill="#4ade80"
                opacity=".13"
                className="rfid-reader-glow"
              />

              <circle
                cx="140"
                cy="103"
                r="43"
                fill="#0c1d34"
                stroke="#647b99"
                strokeOpacity=".35"
                strokeWidth="1"
              />

              <circle
                cx="140"
                cy="103"
                r="35"
                fill="none"
                stroke="#60a5fa"
                strokeOpacity=".15"
                strokeWidth="1"
              />

              <g
                fill="none"
                stroke="url(#rfid-contactless)"
                strokeWidth="5"
                strokeLinecap="round"
                className="rfid-signal"
              >
                <path d="M123 90 Q146 103 123 116" />
                <path d="M135 82 Q168 103 135 124" />
                <path d="M147 74 Q190 103 147 132" />
              </g>

              <circle cx="112" cy="103" r="3.5" fill="#60a5fa" />

              <text
                x="140"
                y="163"
                textAnchor="middle"
                fontSize="8"
                fontWeight="700"
                letterSpacing="2"
                fill="#b9cbe2"
                opacity=".8"
              >
                RFID READER
              </text>

              <rect
                x="116"
                y="170"
                width="48"
                height="2"
                rx="1"
                fill="#60a5fa"
                opacity=".45"
              />

              <g
                className="rfid-card-set"
                style={{ filter: "drop-shadow(0 6px 8px rgba(15,23,42,.3))" }}
              >
                <WhiteCard />
              </g>

              <g
                className="rfid-card-hint"
                style={{ filter: "drop-shadow(0 6px 8px rgba(15,23,42,.3))" }}
              >
                <g className="rfid-card-fly">
                  <WhiteCard />
                </g>
              </g>

              <g className="rfid-fade rfid-on-processing">
                <rect
                  className="rfid-sweep-in"
                  x="72"
                  y="47"
                  width="136"
                  height="3"
                  rx="1.5"
                  fill="#818cf8"
                  opacity=".9"
                />
              </g>

              <g className="rfid-fade rfid-on-processing">
                <circle
                  className="rfid-spin"
                  cx="140"
                  cy="103"
                  r="47"
                  fill="none"
                  stroke="#818cf8"
                  strokeWidth="3"
                  strokeLinecap="round"
                  strokeDasharray="65 230"
                />
              </g>
            </svg>

            <div className="rfid-anchor" style={{ top: 105 }}>
              <span className="rfid-burst" />

              {Array.from({ length: 10 }).map((_, i) => (
                <span
                  key={i}
                  className="rfid-spark"
                  style={{
                    background: i % 2 ? "#34d399" : "#fbbf24",
                    ["--a" as any]: `${i * 36}deg`,
                  }}
                />
              ))}
            </div>

            <div
              className="rfid-badge rfid-badge-success"
              style={{
                background: `linear-gradient(135deg, ${THEME.success.main}, ${THEME.success.dark})`,
                boxShadow: `0 12px 32px ${THEME.success.main}66`,
              }}
            >
              <svg
                viewBox="0 0 48 48"
                className="size-14"
                fill="none"
                stroke="#fff"
                strokeWidth={5}
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path
                  className="rfid-stroke"
                  pathLength={1}
                  d="M12 25 L21 34 L37 15"
                />
              </svg>
            </div>

            <div
              className="rfid-badge rfid-badge-error"
              style={{
                background: `linear-gradient(135deg, ${THEME.error.main}, ${THEME.error.dark})`,
                boxShadow: `0 12px 32px ${THEME.error.main}66`,
              }}
            >
              <svg
                viewBox="0 0 48 48"
                className="size-14"
                fill="none"
                stroke="#fff"
                strokeWidth={5}
                strokeLinecap="round"
              >
                <path
                  className="rfid-stroke"
                  pathLength={1}
                  d="M14 14 L34 34"
                />
                <path
                  className="rfid-stroke rfid-stroke-2"
                  pathLength={1}
                  d="M34 14 L14 34"
                />
              </svg>
            </div>
          </div>

          {/* STATUS TEXT */}
          <div
            className="grid min-h-[90px] place-items-center"
            role="status"
            aria-live="polite"
          >
            {STATES.map((s) => (
              <div
                key={s}
                aria-hidden={state !== s}
                className={cn(
                  "col-start-1 row-start-1 w-full space-y-1 transition-all duration-500 ease-out",
                  state === s
                    ? "translate-y-0 opacity-100"
                    : "pointer-events-none translate-y-2 opacity-0"
                )}
              >
                {renderText(s)}
              </div>
            ))}
          </div>

          {/* AUTO CLOSE PROGRESS */}
          <div className="h-1 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
            {(state === "success" || state === "error") && (
              <div
                key={state}
                className="rfid-bar h-full rounded-full"
                style={{
                  background: th.main,
                  animationDuration: `${
                    state === "success"
                      ? SUCCESS_CLOSE_MS
                      : ERROR_RESET_MS
                  }ms`,
                }}
              />
            )}
          </div>

          {/* TOPSHIRIQ MA'LUMOTLARI */}
          <div className="space-y-1.5 rounded-2xl border border-slate-200 bg-slate-50 p-3 text-left text-xs dark:border-slate-800 dark:bg-slate-800/60">
            <div className="flex justify-between items-center">
              <span className="text-slate-500 dark:text-slate-400">
                {labels.tech}:
              </span>
              <strong className="font-mono text-slate-900 dark:text-white">
                #{cur.order.garageNumber}
              </strong>
            </div>

            <div className="flex justify-between items-center gap-3">
              <span className="shrink-0 text-slate-500 dark:text-slate-400">
                {labels.task}:
              </span>
              <strong className="max-w-[220px] truncate text-slate-900 dark:text-white">
                {cur.order.workName}
              </strong>
            </div>

            <div className="flex justify-between items-center border-t border-slate-200 pt-1.5 dark:border-slate-700">
              <span className="text-slate-500 dark:text-slate-400">
                {labels.worker}:
              </span>
              <strong className="font-bold text-blue-700 dark:text-blue-400">
                {cur.order.workerName}
              </strong>
            </div>
          </div>

        </div>
      </DialogContent>
    </Dialog>
  );
}

/* =========================================================
   WHITE RFID CARD
========================================================= */

function WhiteCard() {
  return (
    <g>
      <rect
        x={92}
        y={45}
        width={96}
        height={60}
        rx={7}
        fill="url(#rfid-card-g)"
        stroke="#cbd5e1"
        strokeWidth={0.9}
      />

      <rect
        x={99}
        y={52}
        width={82}
        height={46}
        rx={4.5}
        fill="none"
        stroke="#dbe3ee"
        strokeWidth={1}
      />

      <rect
        x={105}
        y={58}
        width={70}
        height={34}
        rx={3}
        fill="none"
        stroke="#e3e9f2"
        strokeWidth={1}
      />

      <rect
        x={111}
        y={64}
        width={58}
        height={22}
        rx={2}
        fill="none"
        stroke="#eaeff6"
        strokeWidth={1}
      />

      <path
        d="M 96 48 Q 140 43 184 48"
        fill="none"
        stroke="#ffffff"
        strokeWidth={1.4}
        strokeLinecap="round"
        opacity={0.9}
      />
    </g>
  );
}