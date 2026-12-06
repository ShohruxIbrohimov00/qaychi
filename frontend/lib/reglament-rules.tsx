// lib/reglament-rules.ts
// Backend bilan bir xil qoidalar: app/core/reglament_rules.py
// DIQQAT: ro'yxat tartibi muhim — yangi davriylikni faqat OXIRIGA qo'shing
// va backenddagi ro'yxat bilan bir xil saqlang.

export const ALLOWED_INTERVALS: number[] = [
  250, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000,
  // Ishlab chiqaruvchi qo'llanmalaridan import qilingan qo'shimcha davriyliklar (faqat oxiriga qo'shiladi)
  10, 50, 100, 600, 4500, 5000, 6000, 8000, 9000, 10000, 12000, 15000, 16000,
];
export const ITEMS_PER_INTERVAL = 100;

export const isValidInterval = (hour: number): boolean => ALLOWED_INTERVALS.includes(hour);

/** [lo, hi] — ikkala chegara kiradi. Ruxsat etilmagan davriylik uchun null. */
export function itemRange(hour: number): [number, number] | null {
  const idx = ALLOWED_INTERVALS.indexOf(hour);
  if (idx === -1) return null;
  const lo = idx === 0 ? 1 : idx * ITEMS_PER_INTERVAL;
  const hi = idx * ITEMS_PER_INTERVAL + ITEMS_PER_INTERVAL - 1;
  return [lo, hi];
}

/** Davriylik bo'limining maksimal sig'imi (250 soatda 99 ta: 1–99; qolganlarida 100 ta). */
export function capacityOf(hour: number): number {
  const range = itemRange(hour);
  if (!range) return 0;
  return range[1] - range[0] + 1;
}

/** Bo'limdagi 0-dan boshlanuvchi o'rin (index) bo'yicha punkt raqamini qaytaradi. */
export function numberForPosition(hour: number, position: number): number {
  const range = itemRange(hour);
  if (!range) return position + 1;
  return range[0] + position;
}

/** Xato bo'lsa matn, aks holda null. */
export function itemNumberError(hour: number, value: string, ru = false): string | null {
  const range = itemRange(hour);
  if (!range) {
    return ru ? `Интервал ${hour} не разрешён` : `${hour} soatlik davriylik ruxsat etilmagan`;
  }
  const raw = value.trim();
  if (!/^\d+$/.test(raw)) {
    return ru ? "Номер пункта — только целое число" : "Punkt raqami faqat butun son bo'lishi kerak";
  }
  const n = Number(raw);
  if (n < range[0] || n > range[1]) {
    return ru
      ? `Для интервала ${hour} номер должен быть от ${range[0]} до ${range[1]}`
      : `${hour} soatlik davriylik uchun punkt raqami ${range[0]} dan ${range[1]} gacha bo'lishi kerak`;
  }
  return null;
}

/** Diapazondagi birinchi band bo'lmagan raqam (to'lgan bo'lsa bo'sh satr). */
export function nextFreeItemNumber(hour: number, used: string[]): string {
  const range = itemRange(hour);
  if (!range) return "";
  const taken = new Set(used.map((u) => u.trim()));
  for (let n = range[0]; n <= range[1]; n++) {
    if (!taken.has(String(n))) return String(n);
  }
  return "";
}