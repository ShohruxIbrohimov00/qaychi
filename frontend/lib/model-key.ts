// lib/model-key.ts
// Texnika MARKA/MODEL solishtirish kaliti — backenddagi app/core/model_key.py bilan BIR XIL.
// "BelAZ"/"БелАЗ", "CAT"/"САТ", "-D10 T2"/"D10T2", "L-150"/"L150" bir xil kalit beradi.

const CYR_TO_LAT: Record<string, string> = {
  А: "A", В: "B", Е: "E", К: "K", М: "M", Н: "H", О: "O", Р: "P", С: "C", Т: "T", Х: "X", У: "Y",
  а: "a", е: "e", к: "k", м: "m", о: "o", р: "p", с: "c", т: "t", х: "x", у: "y",
};
const CYRILLIC = /[Ѐ-ӿ]/;

const BRAND_ALIASES: Record<string, string> = {
  BELAZ: "BelAZ", "БЕЛАЗ": "BelAZ", CAT: "CAT", CATERPILLAR: "CAT", KOMATSU: "KOMATSU",
  DRESSTA: "DRESSTA", VOLVO: "VOLVO", JOBLION: "JOBLION", LIUGONG: "LiuGong", LUIGONG: "LiuGong",
  XCMG: "XCMG", UZXCMG: "UzXCMG", MANITOU: "MANITOU", BRENNER: "BRENNER", HITACHI: "HITACHI",
  LIEBHERR: "LIEBHERR",
};

const clean = (v?: string | null) => (v || "").normalize("NFKC").replace(/ /g, " ").replace(/\s+/g, " ").trim();

function latinizeIfMixed(s: string): string {
  if (!CYRILLIC.test(s)) return s;
  const t = s.replace(/[Ѐ-ӿ]/g, (ch) => CYR_TO_LAT[ch] ?? ch);
  return CYRILLIC.test(t) ? s : t;
}

const keyPart = (s: string) => latinizeIfMixed(clean(s)).toUpperCase().replace(/[\s\-_./]/g, "");

export function canonicalBrand(v?: string | null): string {
  const s = latinizeIfMixed(clean(v)).replace(/^-+/, "").trim();
  return BRAND_ALIASES[keyPart(s)] ?? s;
}

export function canonicalModel(v?: string | null): string {
  return latinizeIfMixed(clean(v)).replace(/^-+/, "").trim();
}

/** Solishtirish kaliti: "BELAZ|7555B". Bo'sh model uchun "". */
export function modelKey(manufacturer?: string | null, model?: string | null): string {
  const m = keyPart(canonicalModel(model));
  if (!m) return "";
  return `${keyPart(canonicalBrand(manufacturer))}|${m}`;
}
