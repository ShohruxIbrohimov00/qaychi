"use client";

import { useEffect, useRef, useCallback } from "react";

/*
 * RFID karta o'qish. Karta raqami klaviaturadan yozilgandek keladi:
 * ZKTeco C3-400 ko'prigi (backend/tools/c3_rfid_bridge.py) raqamni bir zumda
 * yozib Enter bosadi — oddiy USB-skaner ham xuddi shunday ishlaydi.
 */

interface UseRFIDOptions {
  onScan: (cardUid: string) => void;
  /** Kiosk: kursor oddiy matn maydonida (qidiruv) turgan bo'lsa ham skaner kartasi qabul qilinadi */
  captureInInputs?: boolean;
}

function isValidRfidUid(uid: string): boolean {
  if (uid.length >= 4 && uid.length <= 14) {
    return /^[0-9A-F]+$/.test(uid);
  }
  return false;
}

function cleanRFIDString(raw: string): string {
  let text = raw.includes(":") ? (raw.split(":").pop() || "") : raw;
  text = text.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
  text = text.replace(/^(KARTAUID|CARDUID|KARTA|CARD|UID)/i, "");
  return text.trim();
}

export function useRFID({ onScan, captureInInputs = false }: UseRFIDOptions) {
  // ✅ Doim eng so'nggi onScan — eskirgan closure muammosini yo'qotadi
  const onScanRef = useRef(onScan);
  onScanRef.current = onScan;

  const lastScannedCardRef = useRef<{ uid: string; time: number }>({ uid: "", time: 0 });

  const emitScan = useCallback((uid: string) => {
    const now = Date.now();
    if (lastScannedCardRef.current.uid === uid && now - lastScannedCardRef.current.time < 1200) {
      return;
    }
    lastScannedCardRef.current = { uid, time: now };
    onScanRef.current(uid);
  }, []);

  const barcodeBufferRef = useRef<string>("");
  const lastKeyTimeRef = useRef<number>(0);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement;
      if (!captureInInputs && target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) {
        const ph = target.getAttribute("placeholder")?.toLowerCase() || "";
        if (!ph.includes("rfid") && !ph.includes("skaner")) return;
      }

      const currentTime = Date.now();
      const diff = currentTime - lastKeyTimeRef.current;
      lastKeyTimeRef.current = currentTime;

      if (e.key === "Enter") {
        if (barcodeBufferRef.current.length >= 4) {
          const cleanUid = cleanRFIDString(barcodeBufferRef.current);
          if (isValidRfidUid(cleanUid)) {
            // Skanerning Enter'i fokusdagi tugmani "bosib yubormasin"
            if (captureInInputs && diff <= 80) e.preventDefault();
            emitScan(cleanUid);
          }
        }
        barcodeBufferRef.current = "";
      } else if (e.key.length === 1) {
        if (diff > 80) barcodeBufferRef.current = "";
        barcodeBufferRef.current += e.key;
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [emitScan, captureInInputs]);
}
