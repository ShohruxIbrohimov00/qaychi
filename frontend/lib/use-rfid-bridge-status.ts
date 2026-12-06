"use client";

import { useEffect, useState } from "react";

/*
 * C3-400 ko'prigi (backend/tools/c3_rfid_bridge.py) shu kompyuterda
 * http://127.0.0.1:17890/status manzilida ulanish holatini beradi.
 *
 * Bu kompyuterda ko'prik hech qachon javob bermagan bo'lsa (masalan, usta o'z
 * kompyuteridan ochgan), ogohlantirish ko'rsatilmaydi — "unknown" qaytadi.
 * Bir marta javob bergandan keyin brauzer buni eslab qoladi va ko'prik
 * o'chib qolsa ham ogohlantiradi.
 */

export type RfidBridgeState =
  | "unknown" // bu kompyuterda ko'prik yo'q (yoki hali tekshirilmagan)
  | "ok" // ko'prik ishlayapti, C3-400 ulangan
  | "device_offline" // ko'prik ishlayapti, lekin C3-400 bilan aloqa yo'q
  | "bridge_offline"; // ko'prik dasturi ishlamayapti

const STATUS_URL = "http://127.0.0.1:17890/status";
const SEEN_KEY = "rfidBridgeSeen";
const POLL_MS = 3000;
const TIMEOUT_MS = 2000;
// Bir martalik sekinlashuvda ogohlantirish "miltillamasin"
const FAILS_BEFORE_WARN = 2;

function readSeen(): boolean {
  try {
    return localStorage.getItem(SEEN_KEY) === "1";
  } catch {
    return false;
  }
}

export function useRfidBridgeStatus(): RfidBridgeState {
  const [state, setState] = useState<RfidBridgeState>("unknown");

  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let bridgeFails = 0;
    let deviceFails = 0;

    const poll = async () => {
      const ctrl = new AbortController();
      const abort = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
      try {
        const res = await fetch(STATUS_URL, { cache: "no-store", signal: ctrl.signal });
        if (!res.ok) throw new Error(String(res.status));
        const data = (await res.json()) as { connected?: boolean };
        bridgeFails = 0;
        try {
          localStorage.setItem(SEEN_KEY, "1");
        } catch {
          /* private rejim — e'tiborsiz */
        }
        if (data.connected) {
          deviceFails = 0;
          if (!cancelled) setState("ok");
        } else if (++deviceFails >= FAILS_BEFORE_WARN && !cancelled) {
          setState("device_offline");
        }
      } catch {
        deviceFails = 0;
        if (++bridgeFails >= FAILS_BEFORE_WARN && !cancelled) {
          setState(readSeen() ? "bridge_offline" : "unknown");
        }
      } finally {
        clearTimeout(abort);
        if (!cancelled) timer = setTimeout(poll, POLL_MS);
      }
    };

    poll();
    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
    };
  }, []);

  return state;
}

export function rfidBridgeWarning(
  state: RfidBridgeState,
  locale: string
): { title: string; text: string } | null {
  const ru = locale === "ru";
  if (state === "device_offline") {
    return {
      title: ru ? "RFID-считыватель не подключён" : "RFID qurilma ulanmagan",
      text: ru
        ? "Нет связи с контроллером C3-400 — приложенные сейчас карты не будут приняты. Дождитесь восстановления связи и приложите карту ещё раз."
        : "C3-400 bilan aloqa yo'q — hozir tekkizilgan karta qabul qilinmaydi. Aloqa tiklanguncha kuting, keyin kartani qayta tekkizing.",
    };
  }
  if (state === "bridge_offline") {
    return {
      title: ru ? "Программа RFID не запущена" : "RFID dasturi ishlamayapti",
      text: ru
        ? "На этом компьютере не запущен мост C3-400 (c3_rfid_bridge) — карты не будут приняты. Сообщите мастеру или администратору."
        : "Bu kompyuterda C3-400 ko'prigi (c3_rfid_bridge) ishga tushmagan — karta qabul qilinmaydi. Usta yoki administratorga xabar bering.",
    };
  }
  return null;
}
