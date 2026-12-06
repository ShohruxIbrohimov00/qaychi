# app/core/model_key.py
"""
Texnika MARKA / MODEL nomlarini bir xil ko'rinishga keltirish (yagona qoida).

Muammo: bir xil model bazada turlicha yozilgan — "BelAZ" / "БелАЗ", "CAT" / "САТ" (kirill),
"-D10 T2" / "D10T2", "L-150" / "L150", "7555B" / "7555В" (kirill В). Natijada reglament,
moy-filtrlar va texnika bir-biriga bog'lanmay qolardi.

Ikki xil funksiya bor:
  * canonical_brand / canonical_model — bazaga YOZILADIGAN toza ko'rinish;
  * model_key — SOLISHTIRISH uchun kalit (bo'shliq, tire, registr, kirill/lotin farqi e'tiborga olinmaydi).
Reglament, texnika va moy-filtrlar har doim model_key orqali solishtiriladi.
"""
from __future__ import annotations

import re
import unicodedata

# Kirill harflari ichida lotinga o'xshashlari (klaviatura chalkashligi)
_CYR_TO_LAT = str.maketrans({
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X", "У": "Y",
    "а": "a", "е": "e", "к": "k", "м": "m", "о": "o", "р": "p", "с": "c", "т": "t",
    "х": "x", "у": "y",
})
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")

# Marka sinonimlari: KALIT (katta harf, bo'shliqsiz) -> bazadagi yagona yozilishi
BRAND_ALIASES: dict[str, str] = {
    "BELAZ": "BelAZ",
    "БЕЛАЗ": "BelAZ",
    "CAT": "CAT",
    "CATERPILLAR": "CAT",
    "KOMATSU": "KOMATSU",
    "DRESSTA": "DRESSTA",
    "VOLVO": "VOLVO",
    "JOBLION": "JOBLION",
    "LIUGONG": "LiuGong",
    "LUIGONG": "LiuGong",
    "XCMG": "XCMG",
    "UZXCMG": "UzXCMG",
    "MANITOU": "MANITOU",
    "BRENNER": "BRENNER",
    "HITACHI": "HITACHI",
    "LIEBHERR": "LIEBHERR",
}


def _clean(value: str | None) -> str:
    s = unicodedata.normalize("NFKC", value or "")
    s = s.replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def _latinize_if_mixed(s: str) -> str:
    """
    Kirill o'xshash harflarni lotinga almashtiradi — faqat natija TO'LIQ lotin bo'lsa
    ("7555В" -> "7555B", "САТ" -> "CAT"). "МА-12-ОП", "БКУ" kabi haqiqiy ruscha nomlar o'zgarmaydi.
    """
    if not _CYRILLIC.search(s):
        return s
    t = s.translate(_CYR_TO_LAT)
    return s if _CYRILLIC.search(t) else t


def _key_part(s: str) -> str:
    return re.sub(r"[\s\-_./]", "", _latinize_if_mixed(_clean(s)).upper())


def canonical_brand(value: str | None) -> str:
    s = _latinize_if_mixed(_clean(value)).lstrip("-").strip()
    return BRAND_ALIASES.get(_key_part(s), s)


def canonical_model(value: str | None) -> str:
    # Boshidagi tasodifiy "-" ("-D10 T2", "-992K") olib tashlanadi
    return _latinize_if_mixed(_clean(value)).lstrip("-").strip()


def model_key(manufacturer: str | None, model: str | None) -> str:
    """Solishtirish kaliti: 'BELAZ|7555B'. Bo'sh model uchun bo'sh satr."""
    m = _key_part(canonical_model(model))
    if not m:
        return ""
    b = _key_part(canonical_brand(manufacturer))
    return f"{b}|{m}"
