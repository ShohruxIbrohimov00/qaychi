"""
scripts/export_catalog.py yaratgan JSON dan reglamentlar, ehtiyot qismlar katalogi, xavfsizlik qoidalari va
sabablarni SHU bazaga qo'shish (masalan serverga).

Xavfsizlik qoidalari:
  * Hech narsa O'CHIRILMAYDI. Bazada bor (shu jumladan topshiriqlarga bog'langan) reglament ishlariga TEGILMAYDI —
    ularning ID lari, nomlari, me'yorlari o'z holicha qoladi.
  * Faqat YO'Q narsalar qo'shiladi: yangi reglament / bo'lim / ish / katalog qismi / model bog'lanishi / sabab.
  * Reglament marka/model bo'yicha topiladi (BelAZ/БелАЗ kabi yozilish farqi hisobga olinadi).
  * Ish shu bo'limda NOMI bo'yicha topiladi. --update berilsa, bazada bor ishlarning turi, me'yori, tavsifi
    va materiallari fayldagidek qilinadi (har bir o'zgarish tarixga yoziladi).
  * Katalogdagi qismning brendi/katalog raqami bo'sh bo'lsa, fayldan to'ldiriladi (bor qiymat o'zgarmaydi).
  * Xavfsizlik qoidasi KODI (yoki nomi) bo'yicha topiladi; bor qoida o'zgarmaydi (--update-safety bilan yangilanadi).

Ishlatish (backend papkasidan, avval: alembic upgrade head):
    myenv\\Scripts\\python.exe scripts\\import_catalog.py catalog_export.json            # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\import_catalog.py catalog_export.json --apply    # bazaga yozadi
⚠️ --apply dan oldin app.db (va -wal, -shm) zaxira nusxasini oling.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.model_key import model_key  # noqa: E402
from app.core.utils import now_tashkent  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    Consumable, ConsumableModel, Machine, PartItem, ReasonCategory, ReasonKind, ReglamentSection,
    ReglamentWork, ReglamentWorkHistory, SafetyMeasure, SectionType, WorkReason, WorkType,
)
from app.services.consumables import clean_text, find_by_name, find_catalog_item, make_dedupe_key  # noqa: E402
from app.services.reglament_link import ensure_reglament, link_machines_of  # noqa: E402

ACTOR = "Ko'chirish (katalog importi)"


def n(s) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(s or "")).lower()).strip()


def enum_of(cls, v):
    """Enum qiymati yoki nomi (masalan 'worker' yoki 'WORKER') bo'yicha."""
    for m in cls:
        if v in (m.value, m.name):
            return m
    raise ValueError(f"{cls.__name__}: noma'lum qiymat {v!r}")


class Stats(dict):
    def inc(self, k, by=1):
        self[k] = self.get(k, 0) + by


def import_safety(db, data, st: Stats, update: bool) -> dict:
    by_code = {n(s.code): s for s in db.query(SafetyMeasure).all() if s.code}
    by_title = {n(s.title): s for s in db.query(SafetyMeasure).all()}
    mapping = {}
    for s in data:
        ex = by_code.get(n(s["code"])) if s.get("code") else None
        ex = ex or by_title.get(n(s["title"]))
        if ex is None:
            ex = SafetyMeasure(code=s.get("code"), title=s["title"], description=s.get("description"),
                               content=s.get("content") or "", hazard_group=s.get("hazard_group") or 2,
                               is_active=s.get("is_active", True))
            db.add(ex)
            db.flush()
            st.inc("xavfsizlik qoidasi: yangi")
        else:
            differs = (ex.title, ex.content or "", ex.hazard_group) != (s["title"], s.get("content") or "", s.get("hazard_group") or 2)
            if differs and update:
                ex.title, ex.description = s["title"], s.get("description")
                ex.content, ex.hazard_group = s.get("content") or "", s.get("hazard_group") or 2
                st.inc("xavfsizlik qoidasi: yangilandi")
            elif differs:
                st.inc("xavfsizlik qoidasi: bor, matni farq qiladi (o'zgartirilmadi)")
                print(f"   ⚠️ Xavfsizlik qoidasi #{ex.id} (kod {ex.code}): bazada «{ex.title[:40]}», faylda «{s['title'][:40]}»"
                      f" — o'zgartirish uchun --update-safety")
            else:
                st.inc("xavfsizlik qoidasi: bor")
        mapping[s["key"]] = ex.id
    return mapping


def import_reasons(db, data, st: Stats) -> None:
    existing = {(r.category, r.kind, n(r.name)) for r in db.query(WorkReason).all()}
    for r in data:
        cat, kind = enum_of(ReasonCategory, r["category"]), enum_of(ReasonKind, r["kind"])
        if (cat, kind, n(r["name"])) in existing:
            st.inc("sabab: bor")
            continue
        db.add(WorkReason(category=cat, kind=kind, name=r["name"].strip(), sort_order=r.get("sort_order") or 0,
                          is_active=r.get("is_active", True)))
        existing.add((cat, kind, n(r["name"])))
        st.inc("sabab: yangi")
    db.flush()


def import_consumables(db, data, st: Stats) -> dict:
    mapping = {}
    for c in data:
        item = find_catalog_item(db, c["name"], c["consumable_type"], c.get("brand"), c.get("part_number"))
        item = item or find_by_name(db, c["name"], c["consumable_type"])
        if item is None:
            item = Consumable(
                name=clean_text(c["name"]), consumable_type=c["consumable_type"], brand=clean_text(c.get("brand")),
                part_number=clean_text(c.get("part_number")), unit=clean_text(c.get("unit")) or "dona",
                dedupe_key=make_dedupe_key(c["name"], c["consumable_type"], c.get("brand"), c.get("part_number")),
                is_active=c.get("is_active", True),
            )
            db.add(item)
            db.flush()
            st.inc("ehtiyot qism: yangi")
        else:
            filled = False
            brand = item.brand or clean_text(c.get("brand"))
            pn = item.part_number or clean_text(c.get("part_number"))
            if (brand, pn) != (item.brand, item.part_number):
                key = make_dedupe_key(item.name, item.consumable_type, brand, pn)
                clash = db.query(Consumable).filter(Consumable.dedupe_key == key, Consumable.id != item.id).first()
                if not clash:
                    item.brand, item.part_number, item.dedupe_key = brand, pn, key
                    filled = True
            st.inc("ehtiyot qism: bor, brend/raqam to'ldirildi" if filled else "ehtiyot qism: bor")
        mapping[c["key"]] = item
    return mapping


def import_links(db, data, cmap: dict, st: Stats) -> None:
    existing = {(m.consumable_id, m.model_key, m.interval_hours) for m in db.query(ConsumableModel).all()}
    for m in data:
        item = cmap.get(m["consumable_key"])
        if item is None:
            continue
        mk = m.get("model_key") or model_key(m.get("manufacturer"), m.get("model"))
        key = (item.id, mk, m["interval_hours"])
        if key in existing:
            st.inc("model bog'lanishi: bor")
            continue
        db.add(ConsumableModel(consumable_id=item.id, manufacturer=m.get("manufacturer"), model=m.get("model"),
                               model_key=mk, quantity=m.get("quantity") or 1, interval_hours=m["interval_hours"]))
        existing.add(key)
        st.inc("model bog'lanishi: yangi")
    db.flush()


def _free_number(taken: set, wanted) -> str:
    if wanted and str(wanted) not in taken:
        return str(wanted)
    nums = [int(x) for x in taken if str(x).isdigit()]
    k = (max(nums) if nums else 0) + 1
    while str(k) in taken:
        k += 1
    return str(k)


def _set_parts(db, work: ReglamentWork, parts: list, cmap: dict) -> int:
    for old in list(work.parts):
        db.delete(old)
    db.flush()
    for p in parts:
        item = cmap.get(p.get("consumable_key"))
        db.add(PartItem(work_id=work.id, consumable_id=item.id if item else None,
                        name=item.name if item else p["name"], part_number=(item.part_number if item else p.get("part_number")),
                        quantity=p.get("quantity") or 1, unit=(item.unit if item else p.get("unit")) or "dona"))
    return len(parts)


def import_reglaments(db, data, cmap: dict, smap: dict, st: Stats, update: bool) -> None:
    now = now_tashkent()
    for r in data:
        reg, created = ensure_reglament(db, r["manufacturer"], r["model"])
        st.inc("reglament: yangi" if created else "reglament: bor")
        if created or not reg.cycle_hours:
            reg.cycle_hours = r.get("cycle_hours") or reg.cycle_hours or 0
        for sd in r["sections"]:
            stype = enum_of(SectionType, sd["section_type"])
            sec = db.query(ReglamentSection).filter(
                ReglamentSection.reglament_id == reg.id, ReglamentSection.section_type == stype,
                ReglamentSection.hour == sd["hour"]).first()
            if sec is None:
                sec = ReglamentSection(reglament_id=reg.id, txk_type=sd["txk_type"], hour=sd["hour"],
                                       title=sd["title"], section_type=stype, sort_order=sd.get("sort_order") or 0)
                db.add(sec)
                db.flush()
                st.inc("bo'lim: yangi")
            taken = {str(w.item_number) for w in sec.works}
            by_name = {n(w.name): w for w in sec.works if w.is_active}
            for wd in sd["works"]:
                ex = by_name.get(n(wd["name"]))
                if ex is None:
                    num = _free_number(taken, wd.get("item_number"))
                    taken.add(num)
                    w = ReglamentWork(
                        section_id=sec.id, item_number=num, name=wd["name"].strip(),
                        work_type=enum_of(WorkType, wd["work_type"]), unit=wd.get("unit") or "soat",
                        norm_hours=float(wd.get("norm_hours") or 0), description=wd.get("description"),
                        reference_page=wd.get("reference_page"), sort_order=wd.get("sort_order") or 0,
                        safety_measure_id=smap.get(wd.get("safety_key")), is_active=True,
                    )
                    db.add(w)
                    db.flush()
                    sec.works.append(w)
                    by_name[n(w.name)] = w
                    db.add(ReglamentWorkHistory(work_id=w.id, action="created", changed_by_name=ACTOR,
                                                reason="Katalog importi (boshqa bazadan)", changed_at=now))
                    st.inc("material qatori", _set_parts(db, w, wd.get("parts") or [], cmap))
                    st.inc("ish: yangi")
                    continue
                if not update:
                    st.inc("ish: bor (o'zgartirilmadi)")
                    continue
                changed = False
                for f, new in (("work_type", enum_of(WorkType, wd["work_type"])),
                               ("norm_hours", float(wd.get("norm_hours") or 0)),
                               ("description", wd.get("description"))):
                    old = getattr(ex, f)
                    if new is not None and old != new:
                        db.add(ReglamentWorkHistory(
                            work_id=ex.id, action="updated", field_name=f,
                            old_value=None if old is None else str(getattr(old, "value", old)),
                            new_value=str(getattr(new, "value", new)), changed_by_name=ACTOR,
                            reason="Katalog importi (--update)", changed_at=now))
                        setattr(ex, f, new)
                        changed = True
                _set_parts(db, ex, wd.get("parts") or [], cmap)
                st.inc("ish: yangilandi" if changed else "ish: bor (o'zgarmagan)")
        link_machines_of(db, reg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--apply", action="store_true", help="bazaga yozish (aks holda faqat ko'rsatadi)")
    ap.add_argument("--update", action="store_true", help="bazada bor reglament ishlarini ham fayldagidek qilish")
    ap.add_argument("--update-safety", action="store_true", help="bor xavfsizlik qoidalari matnini fayldagidek qilish")
    args = ap.parse_args()

    with open(args.file, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("format") != "jurnal-catalog/1":
        print("❌ Fayl formati noto'g'ri (export_catalog.py yaratgan JSON kerak)")
        return 2

    db = SessionLocal()
    st = Stats()
    try:
        print(f"📦 Fayl: {args.file} (eksport vaqti {data.get('exported_at')})")
        linked_before = db.query(Machine).filter(Machine.reglament_id.isnot(None)).count()
        smap = import_safety(db, data["safety_measures"], st, args.update_safety)
        import_reasons(db, data["work_reasons"], st)
        cmap = import_consumables(db, data["consumables"], st)
        import_links(db, data["consumable_models"], cmap, st)
        import_reglaments(db, data["reglaments"], cmap, smap, st, args.update)
        db.flush()
        linked_after = db.query(Machine).filter(Machine.reglament_id.isnot(None)).count()
        total_m = db.query(Machine).filter(Machine.is_active == True).count()  # noqa: E712
        st["texnika: reglamentga bog'langan (oldin -> keyin)"] = f"{linked_before} -> {linked_after} (faol {total_m})"
        print("\nNatija:")
        for k in sorted(st):
            print(f"   {k:55} {st[k]}")
        if args.apply:
            db.commit()
            print("\n✅ Bazaga yozildi.")
        else:
            db.rollback()
            print("\nℹ️ Dry-run: bazaga hech narsa yozilmadi. Yozish uchun --apply qo'shing.")
        return 0
    except Exception:
        db.rollback()
        print("\n❌ Xato — bazaga hech narsa yozilmadi.")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
