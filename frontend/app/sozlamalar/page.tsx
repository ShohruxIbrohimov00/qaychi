"use client";

import { useEffect, useRef, useState, useMemo } from "react";
import {
  Settings2Icon, WrenchIcon, TruckIcon, SlidersHorizontalIcon,
  SaveIcon, Loader2, SearchIcon, FileTextIcon, ListChecksIcon,
  UsersIcon, UserPlusIcon, PlusIcon, PencilIcon, Trash2Icon,
  BriefcaseIcon, UserCheckIcon, ArchiveIcon, CheckCircle2Icon, 
  LockIcon, ShieldAlertIcon, TimerIcon, ShieldCheckIcon, 
  XCircleIcon, AlertTriangleIcon
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter, DialogDescription,
} from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import { sanitizeHtml } from "@/lib/sanitize-html";
import { useSettings, COLOR_PRESETS, ICON_KEYS, TypeIcon, type WorkType } from "@/lib/settings";
import { ReasonsSection } from "@/components/reasons-section";
import { useI18nTheme } from "@/lib/i18n-theme";

/* ═══════════════ TYPES ═══════════════ */
export type TabKey = "machines" | "workers" | "brigades" | "professions" | "roles" | "types" | "measures" | "reasons" | "limits";

interface Machine {
  id: number;
  garage_number: string;
  manufacturer: string;
  model: string;
  location?: string | null;
  moto_hours: number;
  status: "operation" | "waiting_txk" | "in_txk" | "repair" | "inactive";
  is_active: boolean;
}

interface Brigade {
  id: number;
  name: string;
  leader_id?: number | null;
  leader_name?: string | null;
  workers_count?: number;  
  is_active: boolean;
}

interface Worker {
  id: number;
  tabel_number: string;
  full_name: string;
  profession: string;
  position?: string | null;
  department?: string | null;
  rank: number;
  shift_pattern: "five_day" | "rotating" | "custom";
  brigade_id?: number | null;
  brigade_name?: string | null;
  is_active: boolean;
  is_field_worker: boolean;
  username?: string | null;
  system_role?: string | null;
  rfid_card?: string | null;
}

interface ProfessionItem {
  id: number;
  name: string;
  is_active: boolean;
}

interface RoleMetadata {
  code: string;
  name: string;
  description: string;
}

interface SafetyMeasure {
  id: number;
  code?: string | null;
  title: string;
  description?: string | null;
  content: string;
  hazard_group: 1 | 2 | 3;
  is_active: boolean;
  created_at: string;

}

const TableEmptyState = ({ colSpan, icon: Icon, message }: { colSpan: number, icon: any, message: string }) => (
  <tr>
    <td colSpan={colSpan} className="py-16 text-center">
      <div className="w-16 h-16 mx-auto bg-slate-50 dark:bg-slate-800 rounded-full flex items-center justify-center mb-3 border border-slate-100 dark:border-slate-700">
        <Icon className="size-8 text-slate-300 dark:text-slate-600" />
      </div>
      <p className="text-[13px] font-medium text-slate-500 dark:text-slate-400">{message}</p>
    </td>
  </tr>
);

/* ═══════════════ ASOSIY SAHIFA ═══════════════ */
export default function SettingsPage() {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const { settings, metaMap, saveWorkType, deleteWorkType, updateLimits, saveError, clearSaveError } = useSettings();
  const [tab, setTab] = useState<TabKey>("machines");

  // Markaziy chiroyli xabarnoma (Alert o'rniga)
  const [notice, setNotice] = useState<{
    open: boolean;
    type: "success" | "error" | "warning";
    title: string;
    message: string;
  }>({
    open: false,
    type: "success",
    title: "",
    message: "",
  });

  const showNotice = (type: "success" | "error" | "warning", title: string, message: string) => {
    setNotice({ open: true, type, title, message });
  };

  // Ish turlari / limitlar bazaga saqlanmasa — ko'rsatamiz (aks holda faqat shu brauzerda qolardi)
  useEffect(() => {
    if (!saveError) return;
    showNotice(
      "error",
      tr("Sozlamalar bazaga saqlanmadi", "Настройки не сохранены в базе"),
      `${saveError}. ${tr("O'zgarish faqat shu brauzerda ko'rinadi.", "Изменение видно только в этом браузере.")}`
    );
    clearSaveError();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [saveError]);

  const [roleModal, setRoleModal] = useState(false);
  const [editingRole, setEditingRole] = useState<RoleMetadata | null>(null);
  const [roleName, setRoleName] = useState("");
  const [roleDescription, setRoleDescription] = useState("");
  const [roles, setRoles] = useState<RoleMetadata[]>([]);
  const [loadingRoles, setLoadingRoles] = useState(false);
  const [savingRole, setSavingRole] = useState<string | null>(null);

  const loadRoles = async () => {
    setLoadingRoles(true);
    try {
      const data = await api.get<RoleMetadata[]>("/api/roles");
      setRoles(data || []);
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message || tr("Rollarni yuklab bo'lmadi", "Не удалось загрузить роли"));
    } finally {
      setLoadingRoles(false);
    }
  };

  useEffect(() => {
    loadRoles();
  }, []);

  const openEditRole = (role: RoleMetadata) => {
    setEditingRole(role);
    setRoleName(role.name);
    setRoleDescription(role.description || "");
    setRoleModal(true);
  };

  const submitRole = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingRole) return;

    if (roleName.trim().length < 2) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Rol nomi kamida 2 ta belgidan iborat bo'lishi kerak.", "Название роли должно содержать не менее 2 символов."));
    }

    setSavingRole(editingRole.code);
    try {
      const updated = await api.patch<RoleMetadata>(
        `/api/roles/${editingRole.code}`,
        {
          name: roleName.trim(),
          description: roleDescription.trim(),
        }
      );

      setRoles((current) =>
        current.map((role) =>
          role.code === updated.code ? updated : role
        )
      );

      setRoleModal(false);
      setEditingRole(null);
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Rol ma'lumotlari muvaffaqiyatli yangilandi.", "Данные роли успешно обновлены."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message || tr("Saqlab bo'lmadi", "Не удалось сохранить"));
    } finally {
      setSavingRole(null);
    }
  };

  const [professions, setProfessions] = useState<ProfessionItem[]>([]);
  const [loadingProfessions, setLoadingProfessions] = useState(false);

  const loadProfessions = async () => {
    setLoadingProfessions(true);
    try {
      // Nofaol kasblar ham kerak: ularni qayta faollashtirish uchun (xodim formasi faqat faollarni ko'rsatadi)
      const data = await api.get<ProfessionItem[]>("/api/professions?active_only=false");
      setProfessions(data || []);
    } catch (e: any) {
      console.error(e);
    } finally {
      setLoadingProfessions(false);
    }
  };

  useEffect(() => {
    loadProfessions();
  }, []);

  /* ═══════════════ MASHINALAR STATE ═══════════════ */
  const [machines, setMachines] = useState<Machine[]>([]);
  const [loadingMachines, setLoadingMachines] = useState(false);
  const [mSearch, setMSearch] = useState("");
  const [machineModal, setMachineModal] = useState<{ open: boolean; edit?: Machine }>({ open: false });
  const [mForm, setMForm] = useState<Partial<Machine>>({});

  const loadMachines = async () => {
    setLoadingMachines(true);
    try {
      setMachines(await api.get<Machine[]>("/api/machines?active_only=true") || []);
    } catch (e) {
    } finally {
      setLoadingMachines(false);
    }
  };

  useEffect(() => {
    loadMachines();
  }, []);

  const filteredMachines = machines.filter(m => 
    m.garage_number.toLowerCase().includes(mSearch.toLowerCase()) || 
    m.model.toLowerCase().includes(mSearch.toLowerCase())
  );

  const openAddMachine = () => {
    setMForm({ garage_number: "", manufacturer: "BelAZ", model: "", location: tr("TXK uchastkasi", "Участок ТО"), moto_hours: "" as any, is_active: true });
    setMachineModal({ open: true });
  };

  const openEditMachine = (m: Machine) => {
    setMForm({ ...m });
    setMachineModal({ open: true, edit: m });
  };

  const submitMachine = async () => {
    if (!mForm.garage_number?.trim() || !mForm.manufacturer?.trim() || !mForm.model?.trim()) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Garaj raqami, markasi va modeli kiritilishi shart!", "Гаражный номер, марка и модель обязательны!"));
    }
    const motoRaw = mForm.moto_hours as unknown;
    const moto = motoRaw === "" || motoRaw === undefined || motoRaw === null ? 0 : Number(motoRaw);
    if (!machineModal.edit && (!Number.isFinite(moto) || moto < 0)) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Moto-soat manfiy bo'lmagan son bo'lishi kerak!", "Моточасы должны быть неотрицательным числом!"));
    }
    // Faqat formadagi maydonlar yuboriladi; tahrirda moto-soat yuborilmaydi (Motochas nazorati orqali)
    const base = {
      garage_number: (mForm.garage_number ?? "").trim(),
      manufacturer: (mForm.manufacturer ?? "").trim(),
      model: (mForm.model ?? "").trim(),
      location: mForm.location?.trim() || undefined,
      is_active: mForm.is_active ?? true,
    };
    try {
      if (machineModal.edit) await api.patch(`/api/machines/${machineModal.edit.id}`, base);
      else await api.post("/api/machines", { ...base, moto_hours: moto });
      await loadMachines();
      setMachineModal({ open: false });
      showNotice("success", tr("Muvaffaqiyatli", "Успешно"), tr("Texnika ma'lumotlari saqlandi.", "Данные техники сохранены."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    }
  };

  const toggleMachineActive = async (m: Machine) => {
    if (!confirm(tr(`Haqiqatan ham #${m.garage_number} texnikani arxivga olmoqchimisiz?`, `Вы действительно хотите архивировать технику #${m.garage_number}?`))) return;
    try {
      await api.delete(`/api/machines/${m.id}`);
      await loadMachines();
      showNotice("success", tr("Arxivlandi", "Архивировано"), tr("Texnika arxivga o'tkazildi.", "Техника перемещена в архив."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e.message);
    }
  };

  /* ═══════════════ ISH TURLARI STATE ═══════════════ */
  const [typeModal, setTypeModal] = useState<{ open: boolean; edit?: WorkType }>({ open: false });
  const [tLabel, setTLabel] = useState("");
  const [tColor, setTColor] = useState(0);
  const [tIcon, setTIcon] = useState("wrench");

  const openAddType = () => { setTLabel(""); setTColor(0); setTIcon("wrench"); setTypeModal({ open: true }); };
  const openEditType = (t: WorkType) => {
    setTLabel(t.label); setTColor(Math.max(0, COLOR_PRESETS.findIndex(c => c.color === t.color))); setTIcon(t.icon); setTypeModal({ open: true, edit: t });
  };
  const submitType = () => {
    if (!tLabel.trim()) return;
    const key = typeModal.edit?.key || tLabel.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_");
    if (metaMap[key] && !typeModal.edit) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Bunday kalitli ish turi mavjud!", "Такой ключ вида работ уже существует!"));
    }
    saveWorkType({ key, label: tLabel.trim(), ...COLOR_PRESETS[tColor], icon: tIcon });
    setTypeModal({ open: false });
  };

  /* ═══════════════ CHEGARALAR STATE ═══════════════ */
  const [nearLimit, setNearLimit] = useState(settings.nearLimit || 50);
  const [toInterval, setToInterval] = useState(settings.toInterval || 250);
  const [limitsSaved, setLimitsSaved] = useState(false);

  return (
    <div className="max-w-[1500px] mx-auto space-y-4 pb-16 text-[13px] p-2 sm:p-4">
      
      {/* HEADER */}
      <div className="bg-white dark:bg-slate-900 p-4 sm:p-5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-slate-900 dark:bg-blue-600 flex items-center justify-center text-white shadow-md shrink-0">
            <Settings2Icon className="size-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900 dark:text-white leading-tight">
              {t("set_title")}
            </h1>
            <p className="text-[13px] text-slate-500 dark:text-slate-400 mt-0.5">
              {t("set_sub")}
            </p>
          </div>
        </div>
      </div>

      {/* TABS */}
      <div className="flex gap-1 overflow-x-auto pb-1 scrollbar-none bg-white dark:bg-slate-900 p-1.5 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
        {([
          { key: "machines", label: t("set_tab_machines"), icon: TruckIcon, count: machines.length },
          { key: "brigades", label: t("set_tab_brigades"), icon: UsersIcon },
          { key: "workers", label: t("set_tab_workers"), icon: UserCheckIcon },
          { key: "professions", label: t("set_tab_professions"), icon: BriefcaseIcon, count: professions.length },
          { key: "roles", label: t("set_tab_roles"), icon: ShieldCheckIcon, count: roles.length },
          { key: "types", label: t("set_tab_types"), icon: WrenchIcon, count: settings.workTypes.length },
          { key: "measures", label: t("set_tab_measures"), icon: ShieldAlertIcon },
          { key: "reasons", label: t("set_tab_reasons"), icon: ListChecksIcon },
          { key: "limits", label: t("set_tab_limits"), icon: SlidersHorizontalIcon },
        ] as const).map(tabItem => (
          <button
            key={tabItem.key}
            onClick={() => setTab(tabItem.key)}
            className={cn(
              "px-4 py-2.5 rounded-lg text-[13px] font-semibold flex items-center gap-2 transition-all whitespace-nowrap outline-none",
              tab === tabItem.key
                ? "bg-slate-100 dark:bg-slate-800 text-slate-900 dark:text-white shadow-sm ring-1 ring-slate-200/50 dark:ring-slate-700"
                : "bg-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/50"
            )}
          >
            <tabItem.icon className={cn("size-4", tab === tabItem.key ? "text-blue-600 dark:text-blue-400" : "text-slate-400")} />
            {tabItem.label}
            {"count" in tabItem && typeof tabItem.count === "number" && tabItem.count > 0 && (
              <span className={cn("px-1.5 py-0.5 rounded-full text-[10px] font-mono", tab === tabItem.key ? "bg-white dark:bg-slate-700 text-slate-700 dark:text-slate-200 shadow-sm" : "bg-slate-100 dark:bg-slate-800 text-slate-400")}>
                {tabItem.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* ═══════════════ TAB 1: MASHINALAR ═══════════════ */}
      {tab === "machines" && (
        <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
          <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white dark:bg-slate-900">
            <div>
              <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{tr("Texnikalar Parki", "Парк автосамосвалов")}</h2>
              <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Tizimdagi barcha faol texnikalar ro'yxati", "Список всей активной техники в системе")}</p>
            </div>
            <div className="flex items-center gap-3">
              <div className="relative w-72">
                <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-slate-400" />
                <Input value={mSearch} onChange={e => setMSearch(e.target.value)} placeholder={tr("Garaj yoki model qidirish...", "Поиск по гаражу или модели...")} className="pl-9 h-10 text-[13px] bg-slate-50/50 dark:bg-slate-800 border-slate-200 dark:border-slate-700" />
              </div>
              <Button onClick={openAddMachine} className="bg-blue-600 hover:bg-blue-700 text-white h-10 px-4 font-bold">
                <PlusIcon className="size-4 mr-1.5" /> {tr("Yangi qo'shish", "Добавить технику")}
              </Button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse whitespace-nowrap">
              <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                <tr>
                  <th className="py-3 px-4 w-28">{t("col_garage_num")}</th>
                  <th className="py-3 px-4 min-w-[200px]">{tr("Marka va Model", "Марка и Модель")}</th>
                  <th className="py-3 px-4 w-48">{tr("Joylashuv (Uchastka)", "Местоположение (Участок)")}</th>
                  <th className="py-3 px-4 w-32 text-right">{tr("Moto-soat", "Моточасы")}</th>
                  <th className="py-3 px-4 w-32 text-center">{t("col_status")}</th>
                  <th className="py-3 px-4 w-24 text-right">{t("col_actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
                {loadingMachines ? (
                  <tr><td colSpan={6} className="py-12 text-center"><Loader2 className="size-6 animate-spin mx-auto text-blue-600" /></td></tr>
                ) : filteredMachines.length === 0 ? (
                  <TableEmptyState colSpan={6} icon={TruckIcon} message={tr("Ma'lumot topilmadi yoki baza bo'sh.", "Данные не найдены или база пуста.")} />
                ) : (
                  filteredMachines.map(m => (
                    <tr key={m.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group">
                      <td className="py-3 px-4">
                        <Badge variant="outline" className="font-mono font-bold text-[12px] bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 border-slate-200 dark:border-slate-700 px-2 py-0.5 rounded">
                          #{m.garage_number}
                        </Badge>
                      </td>
                      <td className="py-3 px-4 font-bold text-slate-900 dark:text-white">{m.manufacturer} {m.model}</td>
                      <td className="py-3 px-4 text-slate-500 dark:text-slate-400">{m.location || tr("Noma'lum", "Неизвестно")}</td>
                      <td className="py-3 px-4 text-right font-mono font-bold text-slate-900 dark:text-white">{m.moto_hours?.toLocaleString()} m/ch</td>
                      <td className="py-3 px-4 text-center">
                        <Badge variant="outline" className="bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800 text-[11px] font-semibold px-2">
                          {tr("Faol", "Активен")}
                        </Badge>
                      </td>
                      <td className="py-3 px-4 text-right">
                        <div className="flex items-center justify-end gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800" onClick={() => openEditMachine(m)}>
                            <PencilIcon className="size-4" />
                          </Button>
                          <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800" onClick={() => toggleMachineActive(m)} title={tr("Arxivga olish", "Архивировать")}>
                            <ArchiveIcon className="size-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* ═══════════════ TAB 2: XODIMLAR ═══════════════ */}
      {tab === "workers" && <WorkersTableSection professions={professions} roles={roles} showNotice={showNotice} />}

      {/* ═══════════════ TAB 3: BRIGADALAR ═══════════════ */}
      {tab === "brigades" && <BrigadesTableSection showNotice={showNotice} />}

      {/* ═══════════════ TAB 4: KASBLAR ═══════════════ */}
      {tab === "professions" && (
        <ProfessionsTableSection
          professions={professions}
          loading={loadingProfessions}
          onReload={loadProfessions}
          showNotice={showNotice}
        />
      )}

      {/* TAB: TIZIM ROLLARI */}
      {tab === "roles" && (
        <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
          <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">
                {t("set_tab_roles")}
              </h2>
              <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">
                {tr("Mavjud rollarning nomi va izohini boshqarish. Rol kodlari va vakolatlari o'zgartirilmaydi.", "Управление названиями и описаниями ролей. Системные коды и права не изменяются.")}
              </p>
            </div>

            <Badge variant="outline" className="w-fit bg-slate-50 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
              {roles.length} {tr("ta rol", "ролей")}
            </Badge>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                <tr>
                  <th className="py-3 px-4 w-12">№</th>
                  <th className="py-3 px-4 min-w-[150px]">{tr("Rol kodi", "Код роли")}</th>
                  <th className="py-3 px-4 min-w-[200px]">{tr("Rol nomi", "Название роли")}</th>
                  <th className="py-3 px-4 min-w-[250px]">{tr("Izoh", "Описание")}</th>
                  <th className="py-3 px-4 w-24 text-right">{t("col_actions")}</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
                {loadingRoles ? (
                  <tr>
                    <td colSpan={5} className="py-12 text-center">
                      <Loader2 className="size-6 animate-spin mx-auto text-blue-600" />
                    </td>
                  </tr>
                ) : roles.length === 0 ? (
                  <TableEmptyState
                    colSpan={5}
                    icon={ShieldCheckIcon}
                    message={tr("Tizim rollari topilmadi.", "Системные роли не найдены.")}
                  />
                ) : (
                  roles.map((role, index) => (
                    <tr
                      key={role.code}
                      className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group"
                    >
                      <td className="py-3 px-4 text-slate-400 font-mono">
                        {index + 1}
                      </td>

                      <td className="py-3 px-4">
                        <Badge
                          variant="outline"
                          className="font-mono text-[11px] bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                        >
                          {role.code}
                        </Badge>
                      </td>

                      <td className="py-3 px-4 font-semibold text-slate-900 dark:text-white">
                        {role.name}
                      </td>

                      <td className="py-3 px-4 text-slate-600 dark:text-slate-400 whitespace-normal min-w-[250px]">
                        {role.description || (
                          <span className="italic text-slate-400">
                            {tr("Izoh kiritilmagan", "Описание не указано")}
                          </span>
                        )}
                      </td>

                      <td className="py-3 px-4 text-right">
                        <Button
                          variant="ghost"
                          size="icon"
                          disabled={savingRole === role.code}
                          onClick={() => openEditRole(role)}
                          className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800"
                          title={tr("Rolni tahrirlash", "Редактировать роль")}
                        >
                          {savingRole === role.code ? (
                            <Loader2 className="size-4 animate-spin" />
                          ) : (
                            <PencilIcon className="size-4" />
                          )}
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* ═══════════════ TAB 5: ISH TURLARI ═══════════════ */}
      {tab === "types" && (
        <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
          <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between bg-white dark:bg-slate-900">
            <div>
              <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{tr("Ish Turlari va Ranglar", "Виды работ и цвета")}</h2>
              <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Reglament va Naryadlarda ko'rinuvchi vizual belgilar", "Визуальные обозначения в регламентах и нарядах")}</p>
            </div>
            <Button onClick={openAddType} className="bg-blue-600 hover:bg-blue-700 text-white h-10 px-4 font-bold">
              <PlusIcon className="size-4 mr-1.5" /> {tr("Yangi tur", "Новый вид")}
            </Button>
          </div>
          <div className="p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 bg-slate-50/50 dark:bg-slate-950/40">
            {settings.workTypes.map(t => (
              <div key={t.key} className="flex items-center gap-3 p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-blue-300 dark:hover:border-blue-700 hover:shadow-md transition-all group">
                <div className={cn("w-12 h-12 rounded-xl flex items-center justify-center shrink-0 border", t.bg, t.color)}>
                  <TypeIcon icon={t.icon} className="size-6" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-[14px] font-bold text-slate-900 dark:text-white truncate">{t.label}</div>
                  <div className="text-[11px] text-slate-400 font-mono mt-0.5">{t.key}</div>
                </div>
                <div className="flex flex-col gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <Button variant="ghost" size="icon" onClick={() => openEditType(t)} className="h-7 w-7 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800"><PencilIcon className="size-3.5" /></Button>
                  <Button variant="ghost" size="icon" onClick={() => { if(confirm(tr("O'chirilsinmi?", "Удалить?"))) deleteWorkType(t.key); }} className="h-7 w-7 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800"><Trash2Icon className="size-3.5" /></Button>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* ═══════════════ TAB 6: XAVFSIZLIK VA SABABLAR ═══════════════ */}
      {tab === "measures" && <MeasuresTableSection showNotice={showNotice} />}
      {tab === "reasons" && <ReasonsSection />}

      {/* ═══════════════ TAB 7: CHEGARALAR ═══════════════ */}
      {tab === "limits" && (
        <Card className="p-6 max-w-xl border-slate-200 dark:border-slate-800 shadow-sm rounded-xl bg-white dark:bg-slate-900">
          <h2 className="text-[15px] font-bold text-slate-900 dark:text-white border-b border-slate-100 dark:border-slate-800 pb-4 mb-5">
            {t("set_limits_title")}
          </h2>
          <div className="space-y-6">
            <div className="bg-slate-50 dark:bg-slate-800/60 p-4 rounded-xl border border-slate-100 dark:border-slate-700">
              <Label className="text-[13px] font-bold text-slate-800 dark:text-slate-200 flex items-center gap-2 mb-2">
                <TimerIcon className="size-4 text-blue-600"/> {t("set_limits_interval_lbl")}
              </Label>
              <Input 
                type="number" 
                value={toInterval} 
                onChange={e => setToInterval(Number(e.target.value))} 
                className="h-11 font-mono font-bold text-[15px] bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700" 
              />
              <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-2">
                {t("set_limits_interval_hint")}
              </p>
            </div>

            <div className="bg-amber-50 dark:bg-amber-950/40 p-4 rounded-xl border border-amber-100 dark:border-amber-900">
              <Label className="text-[13px] font-bold text-amber-900 dark:text-amber-300 flex items-center gap-2 mb-2">
                <ShieldAlertIcon className="size-4 text-amber-600"/> {t("set_limits_warn_lbl")}
              </Label>
              <Input 
                type="number" 
                value={nearLimit} 
                onChange={e => setNearLimit(Number(e.target.value))} 
                className="h-11 font-mono font-bold text-[15px] bg-white dark:bg-slate-900 border-amber-200 dark:border-amber-800" 
              />
              <p className="text-[12px] text-amber-700/80 dark:text-amber-400 mt-2">
                {t("set_limits_warn_hint")}
              </p>
            </div>

            <Button 
              onClick={async () => { 
                await updateLimits(nearLimit, toInterval); 
                setLimitsSaved(true); 
                showNotice("success", tr("Saqlandi", "Сохранено"), tr("TXK limitlari va qoidalari muvaffaqiyatli yangilandi.", "Интервалы и правила ТО успешно обновлены."));
                setTimeout(() => setLimitsSaved(false), 2000); 
              }} 
              disabled={limitsSaved}
              className="w-full bg-slate-900 dark:bg-blue-600 hover:bg-slate-800 dark:hover:bg-blue-700 text-white h-12 text-[14px] font-bold rounded-xl shadow-md transition-all"
            >
              {limitsSaved ? (
                <><CheckCircle2Icon className="size-5 mr-2 text-emerald-400" /> {t("set_limits_save_success")}</>
              ) : (
                <><SaveIcon className="size-5 mr-2" /> {tr("O'zgarishlarni saqlash", "Сохранить изменения")}</>
              )}
            </Button>
          </div>
        </Card>
      )}

      {/* MODAL: MASHINA */}
      {machineModal.open && (
        <Dialog open onOpenChange={o => !o && setMachineModal({ open: false })}>
          <DialogContent className="max-w-md rounded-xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="mb-4">
              <DialogTitle className="text-[16px] font-bold">{machineModal.edit ? tr("Avtosamosvalni tahrirlash", "Редактировать автосамосвал") : tr("Yangi Avtosamosval", "Новый автосамосвал")}</DialogTitle>
            </DialogHeader>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{t("col_garage_num")} *</Label>
                  <Input value={mForm.garage_number || ""} onChange={e => setMForm({ ...mForm, garage_number: e.target.value })} className="h-10 font-mono font-bold text-[14px]" autoFocus />
                </div>
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Markasi", "Марка")} *</Label>
                  <Input value={mForm.manufacturer || ""} onChange={e => setMForm({ ...mForm, manufacturer: e.target.value })} className="h-10 text-[14px]" />
                </div>
              </div>
              <div>
                <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Modeli", "Модель")} *</Label>
                <Input value={mForm.model || ""} onChange={e => setMForm({ ...mForm, model: e.target.value })} className="h-10 text-[14px]" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Boshlang'ich moto-soat", "Начальные моточасы")}</Label>
                  <Input
                    type="number"
                    min={0}
                    value={mForm.moto_hours === undefined ? "" : mForm.moto_hours}
                    onChange={e => setMForm({ ...mForm, moto_hours: e.target.value === "" ? ("" as any) : Number(e.target.value) })}
                    disabled={!!machineModal.edit}
                    placeholder="0"
                    className="h-10 font-mono text-[14px] disabled:opacity-70"
                  />
                  {machineModal.edit && (
                    <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400 leading-tight">
                      {tr("Moto-soat taksirovka bazasidan avtomatik yangilanadi.", "Моточасы обновляются автоматически из базы таксировки.")}
                    </p>
                  )}
                </div>
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Uchastka (Joylashuv)", "Участок (Локация)")}</Label>
                  <Input value={mForm.location || ""} onChange={e => setMForm({ ...mForm, location: e.target.value })} className="h-10 text-[14px]" />
                </div>
              </div>
            </div>
            <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
              <Button variant="outline" onClick={() => setMachineModal({ open: false })}>{t("btn_cancel")}</Button>
              <Button onClick={submitMachine} className="bg-blue-600 text-white min-w-[120px] font-bold">{t("btn_save")}</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* MODAL: ISH TURI */}
      {typeModal.open && (
        <Dialog open onOpenChange={o => !o && setTypeModal({ open: false })}>
          <DialogContent className="max-w-md rounded-xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="mb-4">
              <DialogTitle className="text-[16px] font-bold">{typeModal.edit ? tr("Ish turini tahrirlash", "Редактировать вид работ") : tr("Yangi ish turi", "Новый вид работ")}</DialogTitle>
            </DialogHeader>
            <div className="space-y-5">
              <div>
                <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Ish nomi", "Название работы")} *</Label>
                <Input value={tLabel} onChange={e => setTLabel(e.target.value)} placeholder="Masalan: Yuvish" className="h-10 text-[14px]" autoFocus />
              </div>
              <div>
                <Label className="text-[12px] text-slate-500 mb-2 block">{tr("Rang toifasi", "Цветовая категория")}</Label>
                <div className="flex gap-2.5 flex-wrap">
                  {COLOR_PRESETS.map((c, i) => (
                    <button key={i} onClick={() => setTColor(i)} className={cn("w-9 h-9 rounded-full transition-all ring-offset-2", c.dot, tColor === i ? "ring-2 ring-slate-800 dark:ring-white scale-110 shadow-md" : "hover:scale-105 opacity-80 hover:opacity-100")} />
                  ))}
                </div>
              </div>
              <div>
                <Label className="text-[12px] text-slate-500 mb-2 block">{tr("Maxsus Ikonka", "Иконка")}</Label>
                <div className="flex gap-2 flex-wrap bg-slate-50 dark:bg-slate-800 p-3 rounded-xl border border-slate-200 dark:border-slate-700">
                  {ICON_KEYS.map(k => (
                    <button key={k} onClick={() => setTIcon(k)} className={cn("w-10 h-10 rounded-lg border flex items-center justify-center transition-all", tIcon === k ? "bg-slate-800 dark:bg-blue-600 text-white border-slate-800 shadow-sm" : "bg-white dark:bg-slate-900 text-slate-500 border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800")}>
                      <TypeIcon icon={k} className="size-5" />
                    </button>
                  ))}
                </div>
              </div>
            </div>
            <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
              <Button variant="outline" onClick={() => setTypeModal({ open: false })}>{t("btn_cancel")}</Button>
              <Button onClick={submitType} className="bg-blue-600 text-white min-w-[120px] font-bold">{t("btn_save")}</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* MODAL: TIZIM ROLINI TAHRIRLASH */}
      {roleModal && editingRole && (
        <Dialog
          open={roleModal}
          onOpenChange={(open) => {
            setRoleModal(open);
            if (!open) setEditingRole(null);
          }}
        >
          <DialogContent className="max-w-lg rounded-xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <form onSubmit={submitRole}>
              <DialogHeader className="mb-5">
                <DialogTitle className="text-[16px] font-bold flex items-center gap-2">
                  <ShieldCheckIcon className="size-5 text-blue-600" />
                  {tr("Tizim rolini tahrirlash", "Редактирование системной роли")}
                </DialogTitle>
                <DialogDescription className="text-[12px] text-slate-500">
                  {tr("Rol nomi va izohini o'zgartiring. Rol kodi o'zgarmaydi.", "Измените название и описание роли. Системный код не меняется.")}
                </DialogDescription>
              </DialogHeader>

              <div className="space-y-4">
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Rol kodi", "Код роли")}</Label>
                  <Input value={editingRole.code} readOnly className="h-10 bg-slate-100 dark:bg-slate-800 font-mono text-slate-500" />
                </div>

                <div>
                  <Label className="text-[12px] font-semibold mb-1.5 block">{tr("Rol nomi", "Название роли")} *</Label>
                  <Input
                    value={roleName}
                    onChange={(e) => setRoleName(e.target.value)}
                    minLength={2}
                    maxLength={100}
                    required
                    autoFocus
                    className="h-10"
                  />
                </div>

                <div>
                  <Label className="text-[12px] font-semibold mb-1.5 block">{tr("Rol izohi", "Описание роли")}</Label>
                  <textarea
                    value={roleDescription}
                    onChange={(e) => setRoleDescription(e.target.value)}
                    maxLength={500}
                    rows={4}
                    className="w-full resize-y rounded-md border border-input bg-background px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  />
                  <p className="mt-1 text-right text-[11px] text-slate-400">{roleDescription.length}/500</p>
                </div>
              </div>

              <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => { setRoleModal(false); setEditingRole(null); }}>
                  {t("btn_cancel")}
                </Button>
                <Button
                  type="submit"
                  disabled={savingRole !== null || roleName.trim().length < 2}
                  className="bg-blue-600 hover:bg-blue-700 text-white min-w-[120px] font-bold"
                >
                  {savingRole === editingRole.code ? <Loader2 className="size-4 animate-spin mr-2" /> : <SaveIcon className="size-4 mr-2" />}
                  {t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══════════════ MARKAZIY XABARLAR MODALI (ALERT O'RNIGA) ═══════════════ */}
      <Dialog open={notice.open} onOpenChange={(o) => setNotice((prev) => ({ ...prev, open: o }))}>
        <DialogContent className="max-w-sm rounded-2xl p-6 text-center bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
          <div className="flex flex-col items-center gap-3">
            <div
              className={cn(
                "size-12 rounded-2xl flex items-center justify-center shrink-0 shadow-xs",
                notice.type === "success" && "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-800",
                notice.type === "error" && "bg-rose-50 text-rose-600 dark:bg-rose-950/60 dark:text-rose-400 border border-rose-200 dark:border-rose-800",
                notice.type === "warning" && "bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400 border border-amber-200 dark:border-amber-800"
              )}
            >
              {notice.type === "success" && <CheckCircle2Icon className="size-6" />}
              {notice.type === "error" && <XCircleIcon className="size-6" />}
              {notice.type === "warning" && <AlertTriangleIcon className="size-6" />}
            </div>

            <div>
              <DialogTitle className="text-base font-bold text-slate-900 dark:text-white">
                {notice.title}
              </DialogTitle>
              <DialogDescription className="text-xs text-slate-600 dark:text-slate-400 mt-1 leading-relaxed">
                {notice.message}
              </DialogDescription>
            </div>

            <Button
              size="sm"
              onClick={() => setNotice((prev) => ({ ...prev, open: false }))}
              className={cn(
                "w-full mt-2 font-bold text-xs h-9 text-white shadow-sm",
                notice.type === "success" && "bg-emerald-600 hover:bg-emerald-700",
                notice.type === "error" && "bg-rose-600 hover:bg-rose-700",
                notice.type === "warning" && "bg-amber-600 hover:bg-amber-700"
              )}
            >
              {t("btn_understand")}
            </Button>
          </div>
        </DialogContent>
      </Dialog>

    </div>
  );
}

/* ═══════════════ TABLE COMPONENT: XODIMLAR VA AKKAUNTLAR (RFID BILAN) ═══════════════ */
function WorkersTableSection({ professions, roles, showNotice }: { professions: ProfessionItem[], roles: RoleMetadata[], showNotice: any }) {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [workers, setWorkers] = useState<Worker[]>([]);
  const [brigades, setBrigades] = useState<Brigade[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [modal, setModal] = useState<{ open: boolean; edit?: Worker }>({ open: false });
  const [showAccountFields, setShowAccountFields] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState<any>({});

  const [rfidModalWorker, setRfidModalWorker] = useState<Worker | null>(null);
  const [rfidCardInput, setRfidCardInput] = useState("");
  const [savingRfid, setSavingRfid] = useState(false);
  const rfidInputRef = useRef<HTMLInputElement | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [wData, bData] = await Promise.all([
        api.get<Worker[]>("/api/workers?active_only=true"),
        api.get<Brigade[]>("/api/brigades?active_only=true"),
      ]);
      setWorkers(wData || []); 
      setBrigades(bData || []);
    } catch (e) {} finally { setLoading(false); }
  };

  useEffect(() => { loadData(); }, []);

  const filteredWorkers = workers.filter(w => 
    w.full_name.toLowerCase().includes(search.toLowerCase()) || 
    w.tabel_number.includes(search) ||
    (w.rfid_card && w.rfid_card.includes(search))
  );

  const openAdd = () => {
    setShowAccountFields(true);
    setForm({
      tabel_number: "", full_name: "", profession: professions.find(p => p.is_active)?.name || "",
      department: tr("TXK uchastkasi", "Участок ТО"), rank: "", shift_pattern: "five_day", brigade_id: "",
      is_active: true, is_field_worker: true, username: "", password: "", system_role: "worker",
      rfid_card: "",
    });
    setModal({ open: true });
  };

  const openEdit = (w: any) => {
    setShowAccountFields(Boolean(w.username));
    setForm({ 
      ...w, 
      brigade_id: String(w.brigade_id || ""), 
      username: w.username || "", 
      password: "", 
      system_role: w.system_role || "worker",
      rfid_card: w.rfid_card || "",
    });
    setModal({ open: true, edit: w });
  };

  const openQuickRfid = (w: Worker) => {
    setRfidModalWorker(w);
    setRfidCardInput(w.rfid_card || "");
    setTimeout(() => rfidInputRef.current?.focus(), 150);
  };

  const handleSaveRfidQuick = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!rfidModalWorker) return;
    setSavingRfid(true);
    try {
      await api.patch(`/api/workers/${rfidModalWorker.id}`, {
        rfid_card: rfidCardInput.trim() || null,
      });
      await loadData();
      setRfidModalWorker(null);
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("RFID karta xodimga muvaffaqiyatli biriktirildi.", "RFID-карта успешно привязана к сотруднику."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    } finally {
      setSavingRfid(false);
    }
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.tabel_number.trim() || !form.full_name.trim()) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Tabel № va F.I.O kiritilishi shart!", "Табельный номер и Ф.И.О обязательны!"));
    }
    setSubmitting(true);
    try {
      const payload: any = {
        tabel_number: form.tabel_number.trim(), 
        full_name: form.full_name.trim(), 
        profession: form.profession,
        rank: Number(form.rank), 
        brigade_id: form.brigade_id ? Number(form.brigade_id) : null,
        is_active: form.is_active, 
        is_field_worker: form.is_field_worker,
        rfid_card: form.rfid_card?.trim() || null,
      };

      if (showAccountFields && form.username?.trim()) {
        payload.username = form.username.trim();
        if (form.password) payload.password = form.password;
        payload.system_role = form.system_role;
      }

      if (modal.edit) await api.patch(`/api/workers/${modal.edit.id}`, payload);
      else await api.post("/api/workers", payload);

      await loadData(); 
      setModal({ open: false });
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Xodim ma'lumotlari saqlandi.", "Данные сотрудника сохранены."));
    } catch (e: any) { 
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message); 
    } finally { 
      setSubmitting(false); 
    }
  };

  const deleteWorker = async (w: Worker) => {
    if(!confirm(tr(`${w.full_name} arxivga olinsinmi?`, `Архивировать ${w.full_name}?`))) return;
    try { 
      await api.delete(`/api/workers/${w.id}`); 
      await loadData(); 
      showNotice("success", tr("Arxivlandi", "Архивировано"), tr("Xodim arxivga olindi.", "Сотрудник архивирован."));
    } catch (e: any) { 
      showNotice("error", tr("Xatolik", "Ошибка"), e.message); 
    }
  };

  return (
    <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900">
      <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white dark:bg-slate-900">
        <div>
          <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{tr("Xodimlar Jurnali", "Журнал персонала")}</h2>
          <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Shaxsiy ma'lumotlar, RFID kartalar va tizimga kirish akkauntlari", "Личные данные, RFID-карты и учетные записи системы")}</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="relative w-72">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-slate-400" />
            <Input value={search} onChange={e => setSearch(e.target.value)} placeholder={tr("F.I.O, Tabel № yoki RFID...", "Ф.И.О, Табель или RFID...")} className="pl-9 h-10 text-[13px] bg-slate-50/50 dark:bg-slate-800 border-slate-200 dark:border-slate-700" />
          </div>
          <Button onClick={openAdd} className="bg-blue-600 hover:bg-blue-700 text-white h-10 px-4 font-bold">
            <UserPlusIcon className="size-4 mr-1.5" /> {tr("Yangi xodim", "Новый сотрудник")}
          </Button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse whitespace-nowrap">
          <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
            <tr>
              <th className="py-3 px-4 w-28">{t("tabel_num_lbl")}</th>
              <th className="py-3 px-4 min-w-[200px]">{t("col_fio")}</th>
              <th className="py-3 px-4 min-w-[150px] text-center">{tr("RFID Karta", "RFID-карта")}</th>
              <th className="py-3 px-4 w-16 text-center">{tr("Razryad", "Разряд")}</th>
              <th className="py-3 px-4 min-w-[150px]">{t("sh_col_profession")}</th>
              <th className="py-3 px-4 min-w-[140px]">{tr("Tizim roli", "Роль")}</th>
              <th className="py-3 px-4 min-w-[130px]">{t("col_brigade")}</th>
              <th className="py-3 px-4 w-32 text-center">{tr("Akkaunt", "Аккаунт")}</th>
              <th className="py-3 px-4 w-24 text-right">{t("col_actions")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
            {loading ? (
              <tr><td colSpan={9} className="py-12 text-center"><Loader2 className="size-6 animate-spin mx-auto text-blue-600" /></td></tr>
            ) : filteredWorkers.length === 0 ? (
              <TableEmptyState colSpan={9} icon={UsersIcon} message={tr("Xodimlar topilmadi.", "Сотрудники не найдены.")} />
            ) : (
              filteredWorkers.map(w => {
                const roleLabel = w.system_role
                  ? roles.find(r => r.code === w.system_role)?.name || w.system_role
                  : null;

                return (
                  <tr key={w.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group">
                    <td className="py-3 px-4">
                      <Badge variant="outline" className="font-mono text-[12px] bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 border-slate-200 dark:border-slate-700 px-2 py-0.5 rounded">
                        #{w.tabel_number}
                      </Badge>
                    </td>
                    <td className="py-3 px-4 font-bold text-slate-900 dark:text-white">{w.full_name}</td>
                    
                    <td className="py-3 px-4 text-center">
                      {w.rfid_card ? (
                        <div className="inline-flex items-center gap-1.5 bg-blue-50 dark:bg-blue-950/60 border border-blue-200 dark:border-blue-800 text-blue-700 dark:text-blue-300 px-2 py-0.5 rounded-lg">
                          <span className="font-mono font-bold text-[11px] tracking-wider">{w.rfid_card}</span>
                          <button
                            type="button"
                            onClick={() => openQuickRfid(w)}
                            title={tr("Kartani o'zgartirish", "Изменить карту")}
                            className="text-blue-400 hover:text-blue-800"
                          >
                            <PencilIcon className="size-3" />
                          </button>
                        </div>
                      ) : (
                        <button
                          type="button"
                          onClick={() => openQuickRfid(w)}
                          className="text-[11px] font-bold text-slate-500 hover:text-blue-700 bg-slate-100 dark:bg-slate-800 hover:bg-blue-50 dark:hover:bg-blue-950 border border-dashed border-slate-300 dark:border-slate-700 px-2.5 py-1 rounded-md transition-colors"
                        >
                          + {tr("Karta biriktirish", "Привязать карту")}
                        </button>
                      )}
                    </td>

                    <td className="py-3 px-4 text-center">
                      <Badge variant="outline" className="text-[11px] px-1.5 font-mono font-semibold border-slate-300">
                        {w.rank}
                      </Badge>
                    </td>
                    <td className="py-3 px-4 text-slate-700 dark:text-slate-300">
                      {w.profession || <span className="italic text-slate-400">{tr("Kiritilmagan", "Не указана")}</span>}
                    </td>
                    <td className="py-3 px-4">
                      {roleLabel ? (
                        <Badge variant="outline" className="bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800 text-[11px] font-semibold">
                          {roleLabel}
                        </Badge>
                      ) : (
                        <span className="italic text-slate-400 text-[11px]">{tr("Rol yo'q", "Без роли")}</span>
                      )}
                    </td>
                    <td className="py-3 px-4 font-medium text-slate-700 dark:text-slate-300">
                      {w.brigade_name || <span className="text-slate-400 italic font-normal">{tr("Biriktirilmagan", "Не привязан")}</span>}
                    </td>
                    <td className="py-3 px-4 text-center">
                      {w.username ? (
                        <span className="inline-flex items-center gap-1 text-[11px] bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 px-2 py-1 rounded font-mono font-bold">
                          <LockIcon className="size-3" /> {w.username}
                        </span>
                      ) : <span className="text-[11px] text-slate-400 italic">{tr("Akkaunt yo'q", "Нет аккаунта")}</span>}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <div className="flex items-center justify-end gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800" onClick={() => openEdit(w)}><PencilIcon className="size-4" /></Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800" onClick={() => deleteWorker(w)}><ArchiveIcon className="size-4" /></Button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* TEZKOR RFID KARTANI SKANERLASH MODALI */}
      {rfidModalWorker && (
        <Dialog open onOpenChange={(o) => !o && setRfidModalWorker(null)}>
          <DialogContent className="max-w-md rounded-2xl p-6 text-center bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl [&>button]:hidden">
            <form onSubmit={handleSaveRfidQuick} className="space-y-4">
              <div className="w-14 h-14 rounded-2xl bg-blue-50 dark:bg-blue-950 text-blue-600 dark:text-blue-400 flex items-center justify-center mx-auto shadow-sm border border-blue-200 dark:border-blue-800">
                <LockIcon className="size-7" />
              </div>

              <div>
                <DialogTitle className="text-[16px] font-bold text-slate-900 dark:text-white">
                  {t("set_rfid_quick_modal_title")}
                </DialogTitle>
                <DialogDescription className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                  {t("worker_label")}: <strong className="text-slate-800 dark:text-slate-200">{rfidModalWorker.full_name}</strong> (#{rfidModalWorker.tabel_number})
                </DialogDescription>
              </div>

              <div className="space-y-2 text-left">
                <Label className="text-xs font-bold text-slate-700 dark:text-slate-300 block text-center">
                  {t("set_rfid_scan_hint")}
                </Label>
                <Input
                  ref={rfidInputRef}
                  value={rfidCardInput}
                  onChange={(e) => setRfidCardInput(e.target.value)}
                  placeholder="0008456123..."
                  className="h-11 text-center font-mono font-bold text-sm bg-slate-50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"
                  autoFocus
                />
                <p className="text-[11px] text-slate-400 text-center">
                  {t("set_rfid_auto_read")}
                </p>
              </div>

              <DialogFooter className="mt-4 flex gap-2">
                <Button type="button" variant="outline" onClick={() => setRfidModalWorker(null)} className="flex-1">
                  {t("btn_cancel")}
                </Button>
                <Button type="submit" disabled={savingRfid} className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-bold">
                  {savingRfid ? <Loader2 className="size-4 animate-spin mr-1.5" /> : null}
                  {t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {/* XODIM VA AKKAUNT QO'SHISH / TAHRIRLASH MODALI */}
      {modal.open && (
        <Dialog open onOpenChange={o => !o && setModal({ open: false })}>
          <DialogContent className="max-w-xl rounded-xl p-6 text-xs bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <form onSubmit={submit}>
              <DialogHeader className="mb-5">
                <DialogTitle className="text-[16px] font-bold flex items-center gap-2">
                  <UserPlusIcon className="size-5 text-blue-600" /> 
                  {modal.edit ? tr("Xodim ma'lumotlarini yangilash", "Обновление данных сотрудника") : tr("Yangi xodim va akkaunt yaratish", "Создание сотрудника и аккаунта")}
                </DialogTitle>
                <DialogDescription asChild>
                  <div className="text-xs text-slate-500 pt-1">
                    {tr("Xodimning shaxsiy ma'lumotlari, kasbi va RFID kartasini belgilang.", "Укажите личные данные сотрудника, профессию и RFID-карту.")}
                  </div>
                </DialogDescription>
              </DialogHeader>

              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <Label className="text-[12px] text-slate-500 mb-1.5 block">{t("tabel_num_lbl")} *</Label>
                    <Input 
                      value={form.tabel_number} 
                      onChange={e => { 
                        const val = e.target.value; 
                        setForm({
                          ...form, 
                          tabel_number: val, 
                          username: !modal.edit && !form.username ? `tabel_${val}` : form.username
                        });
                      }} 
                      className="h-10 font-mono font-bold text-[14px]" 
                      placeholder="1045"
                      required 
                      autoFocus 
                    />
                  </div>
                  <div>
                    <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Razryad", "Разряд")} *</Label>
                    <Input 
                      type="number" 
                      min="1" 
                      max="20" 
                      value={form.rank} 
                      onChange={e => setForm({ ...form, rank: Number(e.target.value) })} 
                      className="h-10 font-mono text-center text-[14px]" 
                      placeholder="9"
                      required 
                    />
                  </div>
                  <div>
                    <Label className="text-[12px] text-slate-500 mb-1.5 block">{t("col_brigade")}</Label>
                    <Select value={form.brigade_id || "none"} onValueChange={v => setForm({ ...form, brigade_id: v === "none" ? "" : v })}>
                      <SelectTrigger className="h-10 text-[14px]"><SelectValue placeholder={tr("Yo'q", "Нет")} /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="none">{tr("Brigadasiz", "Без бригады")}</SelectItem>
                        {brigades.map(b => <SelectItem key={b.id} value={String(b.id)}>{b.name}</SelectItem>)}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <Label className="text-[12px] text-slate-500 mb-1.5 block">{t("col_fio")} *</Label>
                    <Input 
                      value={form.full_name} 
                      onChange={e => setForm({ ...form, full_name: e.target.value })} 
                      placeholder="Aliyev Vali Karomovich"
                      className="h-10 text-[14px]" 
                      required 
                    />
                  </div>

                  <div>
                    <Label className="text-[12px] text-blue-700 dark:text-blue-400 font-bold mb-1.5 block flex items-center gap-1">
                      {tr("RFID Karta kodi (Kiosk uchun)", "Код RFID-карты (для киоска)")}
                    </Label>
                    <Input 
                      value={form.rfid_card || ""} 
                      onChange={e => setForm({ ...form, rfid_card: e.target.value })} 
                      placeholder="0008456123..."
                      className="h-10 font-mono text-[13px] bg-blue-50/40 dark:bg-slate-800 border-blue-200 dark:border-slate-700" 
                    />
                  </div>
                </div>

                {/* KASB TANLASH BLOKI */}
                <div className="p-4 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl">
                  <Label className="text-[12px] font-bold text-slate-800 dark:text-slate-200 mb-1.5 block">
                    {tr("Kasbi / Lavozimi", "Профессия / Должность")} *
                  </Label>
                  <Select
                    value={form.profession}
                    onValueChange={prof => setForm({ ...form, profession: prof })}
                  >
                    <SelectTrigger className="h-10 bg-white dark:bg-slate-900 text-[13px]">
                      <SelectValue placeholder={tr("Kasbni tanlang", "Выберите профессию")} />
                    </SelectTrigger>
                    <SelectContent>
                      {professions
                        .filter(p => p.is_active)
                        .map(p => (
                          <SelectItem key={p.id} value={p.name}>
                            {p.name}
                          </SelectItem>
                        ))}
                    </SelectContent>
                  </Select>
                </div>
                
                {/* TIZIMGA KIRISH (LOGIN, PAROL VA ROL) */}
                <div className="p-4 bg-blue-50/50 dark:bg-slate-800/80 border border-blue-200 dark:border-slate-700 rounded-xl space-y-3">
                  <div className="flex items-center justify-between">
                    <Label className="text-[13px] font-bold text-blue-900 dark:text-blue-300 flex items-center gap-1.5">
                      <LockIcon className="size-4 text-blue-600" /> {tr("Tizimga kirish akkaunti", "Учетная запись системы")}
                    </Label>
                    <Switch checked={showAccountFields} onCheckedChange={setShowAccountFields} />
                  </div>

                  {showAccountFields && (
                    <div className="space-y-3 pt-2 border-t border-blue-100 dark:border-slate-700">
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <Label className="text-[12px] text-slate-600 dark:text-slate-400 mb-1.5 block">{t("lgn_username_lbl")} *</Label>
                          <Input
                            value={form.username}
                            onChange={e => setForm({ ...form, username: e.target.value })}
                            className="h-10 font-mono bg-white dark:bg-slate-900 text-[13px]"
                            placeholder="tabel_1045"
                            required={showAccountFields}
                          />
                        </div>
                        <div>
                          <Label className="text-[12px] text-slate-600 dark:text-slate-400 mb-1.5 block">
                            {modal.edit ? tr("Yangi Parol (ixtiyoriy)", "Новый пароль (опц.)") : `${t("lgn_password_lbl")} *`}
                          </Label>
                          <Input
                            type="password"
                            autoComplete="new-password"
                            value={form.password}
                            onChange={e => setForm({ ...form, password: e.target.value })}
                            placeholder={modal.edit ? tr("Bo'sh qoldiring", "Оставьте пустым") : "••••••"}
                            className="h-10 font-mono bg-white dark:bg-slate-900 text-[13px]"
                            required={showAccountFields && !modal.edit}
                          />
                        </div>
                      </div>

                      <div>
                        <Label className="text-[12px] font-bold text-slate-800 dark:text-slate-200 mb-1.5 block">
                          {tr("Tizimdagi Roli", "Роль в системе")} *
                        </Label>
                        <Select
                          value={form.system_role}
                          onValueChange={(r: string) =>
                            setForm((f: any) => ({ ...f, system_role: r, is_field_worker: r === "worker" }))
                          }
                        >
                          <SelectTrigger className="h-10 bg-white dark:bg-slate-900 font-bold text-blue-700 dark:text-blue-400 border-blue-200 dark:border-slate-700 text-[13px]">
                            <SelectValue placeholder={tr("Rolni tanlang", "Выберите роль")} />
                          </SelectTrigger>
                          <SelectContent>
                            {roles.map(r => (
                              <SelectItem key={r.code} value={r.code}>{r.name}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setModal({ open: false })}>
                  {t("btn_cancel")}
                </Button>
                <Button type="submit" disabled={submitting} className="bg-blue-600 hover:bg-blue-700 text-white min-w-[120px] font-bold">
                  {submitting ? <Loader2 className="size-4 animate-spin mr-2" /> : t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}
    </Card>
  );
}

/* ═══════════════ TABLE: BRIGADALAR ═══════════════ */
function BrigadesTableSection({ showNotice }: { showNotice: any }) {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [brigades, setBrigades] = useState<Brigade[]>([]);
  const [workers, setWorkers] = useState<Worker[]>([]);
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState<{ open: boolean; edit?: Brigade }>({ open: false });
  const [form, setForm] = useState({ name: "", leader_id: "" });

  const loadData = async () => {
    setLoading(true);
    try {
      const [bData, wData] = await Promise.all([
        api.get<Brigade[]>("/api/brigades?active_only=true"),
        api.get<Worker[]>("/api/workers?active_only=true"),
      ]);
      setBrigades(bData || []);
      setWorkers(wData || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const submit = async () => {
    if (!form.name.trim()) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Brigada nomini kiriting!", "Введите название бригады!"));
    }
    try {
      const payload = {
        name: form.name.trim(),
        leader_id: form.leader_id ? Number(form.leader_id) : null,
      };
      if (modal.edit) await api.patch(`/api/brigades/${modal.edit.id}`, payload);
      else await api.post("/api/brigades", payload);
      await loadData();
      setModal({ open: false });
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Brigada ma'lumotlari saqlandi.", "Данные бригады сохранены."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    }
  };

  const deleteB = async (b: Brigade) => {
    if (!confirm(tr(`"${b.name}" brigadasini o'chirishni tasdiqlaysizmi?`, `Удалить бригаду "${b.name}"?`))) return;
    try {
      await api.delete(`/api/brigades/${b.id}`);
      await loadData();
      showNotice("success", tr("O'chirildi", "Удалено"), tr("Brigada o'chirildi.", "Бригада удалена."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    }
  };

  return (
    <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 w-full">
      <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white dark:bg-slate-900">
        <div>
          <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{tr("Brigadalar Ro'yxati", "Список бригад")}</h2>
          <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Texnik xizmat ko'rsatish brigadalari va ularning tarkibi", "Бригады технического обслуживания и их состав")}</p>
        </div>
        <Button
          onClick={() => {
            setForm({ name: "", leader_id: "" });
            setModal({ open: true });
          }}
          className="bg-blue-600 hover:bg-blue-700 text-white h-10 px-4 font-bold"
        >
          <PlusIcon className="size-4 mr-1.5" /> {tr("Yangi Brigada", "Новая бригада")}
        </Button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse whitespace-nowrap">
          <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
            <tr>
              <th className="py-3 px-4 w-16 text-center text-slate-400">№</th>
              <th className="py-3 px-4 min-w-[240px]">{tr("Brigada nomi", "Название бригады")}</th>
              <th className="py-3 px-4 min-w-[240px]">{t("brigade_leader_title")}</th>
              <th className="py-3 px-4 w-40 text-center">{t("total_workers_card")}</th>
              <th className="py-3 px-4 text-right w-28">{t("col_actions")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
            {loading ? (
              <tr>
                <td colSpan={5} className="py-12 text-center">
                  <Loader2 className="size-6 animate-spin mx-auto text-blue-600" />
                </td>
              </tr>
            ) : brigades.length === 0 ? (
              <TableEmptyState colSpan={5} icon={UsersIcon} message={tr("Brigadalar topilmadi", "Бригады не найдены")} />
            ) : (
              brigades.map((b, i) => (
                <tr key={b.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group">
                  <td className="py-3.5 px-4 text-slate-400 font-mono font-bold text-[12px] text-center">{i + 1}</td>
                  <td className="py-3.5 px-4 font-bold text-slate-900 dark:text-white text-[14px]">{b.name}</td>
                  <td className="py-3.5 px-4 font-medium text-slate-700 dark:text-slate-300">
                    {b.leader_name || <span className="italic text-slate-400 font-normal">{tr("Tayinlanmagan", "Не назначен")}</span>}
                  </td>
                  <td className="py-3.5 px-4 text-center">
                    <span className="inline-flex items-center justify-center min-w-[32px] h-7 px-2.5 rounded-full bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 font-bold text-[13px]">
                      {b.workers_count || 0}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <div className="flex items-center justify-end gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800"
                        onClick={() => {
                          setForm({ name: b.name, leader_id: String(b.leader_id || "") });
                          setModal({ open: true, edit: b });
                        }}
                      >
                        <PencilIcon className="size-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800"
                        onClick={() => deleteB(b)}
                      >
                        <Trash2Icon className="size-4" />
                      </Button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {modal.open && (
        <Dialog open onOpenChange={(o) => !o && setModal({ open: false })}>
          <DialogContent className="max-w-md rounded-xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="mb-4">
              <DialogTitle className="text-[16px] font-bold">
                {modal.edit ? tr("Brigadani tahrirlash", "Редактировать бригаду") : tr("Yangi brigada", "Новая бригада")}
              </DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-2">
              <div>
                <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Nomi", "Название")} *</Label>
                <Input
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  placeholder="1-brigada..."
                  className="h-10 text-[14px]"
                  autoFocus
                />
              </div>
              <div>
                <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Brigadir (Ixtiyoriy)", "Бригадир (Опционально)")}</Label>
                <Select
                  value={form.leader_id || "none"}
                  onValueChange={(v) => setForm({ ...form, leader_id: v === "none" ? "" : v })}
                >
                  <SelectTrigger className="h-10 text-[14px]">
                    <SelectValue placeholder={tr("Tanlanmagan", "Не выбран")} />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="none">{tr("Tayinlanmagan", "Не назначен")}</SelectItem>
                    {workers.map((w) => (
                      <SelectItem key={w.id} value={String(w.id)}>
                        {w.full_name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
              <Button variant="outline" onClick={() => setModal({ open: false })}>{t("btn_cancel")}</Button>
              <Button onClick={submit} className="bg-blue-600 hover:bg-blue-700 text-white min-w-[100px] font-bold">
                {t("btn_save")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </Card>
  );
}

/* ═══════════════ TABLE: KASBLAR ═══════════════ */
function ProfessionsTableSection({
  professions,
  loading,
  onReload,
  showNotice,
}: {
  professions: ProfessionItem[];
  loading: boolean;
  onReload: () => Promise<void>;
  showNotice: any;
}) {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [modal, setModal] = useState<{ open: boolean; edit?: ProfessionItem }>({ open: false });
  const [name, setName] = useState("");
  const [isActive, setIsActive] = useState(true);
  const [saving, setSaving] = useState(false);
  const [search, setSearch] = useState("");

  const filtered = professions.filter((p) =>
    p.name.toLowerCase().includes(search.toLowerCase())
  );

  const openAdd = () => { setName(""); setIsActive(true); setModal({ open: true }); };
  const openEdit = (p: ProfessionItem) => { setName(p.name); setIsActive(p.is_active); setModal({ open: true, edit: p }); };
  const closeModal = () => setModal({ open: false });

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (name.trim().length < 2) {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Kasb nomini kiriting (kamida 2 ta belgi).", "Введите название профессии (мин. 2 символа)."));
    }

    setSaving(true);
    try {
      if (modal.edit) {
        await api.patch(`/api/professions/${modal.edit.id}`, { name: name.trim(), is_active: isActive });
      } else {
        await api.post("/api/professions", { name: name.trim() });
      }
      closeModal();
      await onReload();
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Kasb muvaffaqiyatli saqlandi.", "Профессия успешно сохранена."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    } finally {
      setSaving(false);
    }
  };

  const toggleActive = async (p: ProfessionItem) => {
    try {
      await api.patch(`/api/professions/${p.id}`, { is_active: !p.is_active });
      await onReload();
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    }
  };

  const remove = async (p: ProfessionItem) => {
    if (!confirm(tr(`"${p.name}" kasbini o'chirishni tasdiqlaysizmi?`, `Удалить профессию "${p.name}"?`))) return;
    try {
      await api.delete(`/api/professions/${p.id}`);
      await onReload();
      showNotice("success", tr("O'chirildi", "Удалено"), tr("Kasb o'chirildi.", "Профессия удалена."));
    } catch (e: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), e?.response?.data?.detail || e?.message);
    }
  };

  return (
    <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 w-full">
      <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white dark:bg-slate-900">
        <div>
          <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{t("set_tab_professions")}</h2>
          <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Xodimlarga biriktiriladigan kasb va mutaxassisliklar ro'yxati", "Список профессий и специальностей сотрудников")}</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="relative w-72">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-slate-400" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={tr("Kasb qidirish...", "Поиск профессии...")}
              className="pl-9 h-10 text-[13px] bg-slate-50/50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"
            />
          </div>
          <Button onClick={openAdd} className="bg-blue-600 hover:bg-blue-700 text-white h-10 px-4 font-bold">
            <PlusIcon className="size-4 mr-1.5" /> {tr("Yangi kasb", "Новая профессия")}
          </Button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse whitespace-nowrap">
          <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
            <tr>
              <th className="py-3 px-4 w-16 text-center text-slate-400">№</th>
              <th className="py-3 px-4 min-w-[300px]">{tr("Kasb nomi", "Название профессии")}</th>
              <th className="py-3 px-4 w-40 text-center">{t("col_status")}</th>
              <th className="py-3 px-4 w-28 text-right">{t("col_actions")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
            {loading ? (
              <tr>
                <td colSpan={4} className="py-12 text-center">
                  <Loader2 className="size-6 animate-spin mx-auto text-blue-600" />
                </td>
              </tr>
            ) : filtered.length === 0 ? (
              <TableEmptyState colSpan={4} icon={BriefcaseIcon} message={tr("Kasblar topilmadi.", "Профессии не найдены.")} />
            ) : (
              filtered.map((p, i) => (
                <tr key={p.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group">
                  <td className="py-3.5 px-4 text-slate-400 font-mono font-bold text-[12px] text-center">{i + 1}</td>
                  <td className="py-3.5 px-4 font-bold text-slate-900 dark:text-white text-[14px]">{p.name}</td>
                  <td className="py-3.5 px-4 text-center">
                    <button type="button" onClick={() => toggleActive(p)} className="outline-none">
                      {p.is_active ? (
                        <Badge variant="outline" className="bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800 text-[11px] font-semibold px-2.5 py-0.5 cursor-pointer">
                          {tr("Faol", "Активен")}
                        </Badge>
                      ) : (
                        <Badge variant="outline" className="bg-slate-100 dark:bg-slate-800 text-slate-500 border-slate-200 dark:border-slate-700 text-[11px] font-semibold px-2.5 py-0.5 cursor-pointer">
                          {tr("Faol emas", "Не активен")}
                        </Badge>
                      )}
                    </button>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <div className="flex items-center justify-end gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800" onClick={() => openEdit(p)}>
                        <PencilIcon className="size-4" />
                      </Button>
                      {p.is_active && (
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800" onClick={() => remove(p)}>
                          <Trash2Icon className="size-4" />
                        </Button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {modal.open && (
        <Dialog open onOpenChange={(o) => !o && closeModal()}>
          <DialogContent className="max-w-md rounded-xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <form onSubmit={submit}>
              <DialogHeader className="mb-4">
                <DialogTitle className="text-[16px] font-bold flex items-center gap-2">
                  <BriefcaseIcon className="size-5 text-blue-600" />
                  {modal.edit ? tr("Kasbni tahrirlash", "Редактировать профессию") : tr("Yangi kasb qo'shish", "Добавить профессию")}
                </DialogTitle>
              </DialogHeader>

              <div className="space-y-4 py-2">
                <div>
                  <Label className="text-[12px] text-slate-500 mb-1.5 block">{tr("Kasb nomi", "Название профессии")} *</Label>
                  <Input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Masalan: Avtoelektrik..."
                    minLength={2}
                    maxLength={120}
                    required
                    autoFocus
                    className="h-10 text-[14px]"
                  />
                </div>

                {modal.edit && (
                  <div className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl">
                    <div>
                      <Label className="text-[13px] font-bold text-slate-800 dark:text-slate-200">{tr("Faol", "Активен")}</Label>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                        {tr("Nofaol kasb xodim qo'shishda tanlovda ko'rinmaydi.", "Неактивная профессия скрывается при выборе.")}
                      </p>
                    </div>
                    <Switch checked={isActive} onCheckedChange={setIsActive} />
                  </div>
                )}
              </div>

              <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={closeModal}>{t("btn_cancel")}</Button>
                <Button type="submit" disabled={saving || name.trim().length < 2} className="bg-blue-600 hover:bg-blue-700 text-white min-w-[120px] font-bold">
                  {saving ? <Loader2 className="size-4 animate-spin mr-2" /> : t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}
    </Card>
  );
}

/* ═══════════════ TABLE: MEHNAT MUHOFAZASI VA XAVFSIZLIK QOIDALARI ═══════════════ */
type HazardGroup = 1 | 2 | 3;
function MeasuresTableSection({ showNotice }: { showNotice: any }) {
  const { t, locale } = useI18nTheme();
  const tr = (uz: string, ru: string) => (locale === "ru" ? ru : uz);

  const [measures, setMeasures] = useState<SafetyMeasure[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [groupFilter, setGroupFilter] = useState<0 | HazardGroup>(0);

  const [editModal, setEditModal] = useState(false);
  const [viewModal, setViewModal] = useState(false);
  const [selected, setSelected] = useState<SafetyMeasure | null>(null);

  const [deleteTarget, setDeleteTarget] = useState<SafetyMeasure | null>(null);
  const [deleting, setDeleting] = useState(false);

  const [code, setCode] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [content, setContent] = useState("");
  const [hazardGroup, setHazardGroup] = useState<HazardGroup>(2);
  const [saving, setSaving] = useState(false);
  const [previewMode, setPreviewMode] = useState(false);

  const editorRef = useRef<HTMLDivElement | null>(null);

  // ═══ Xavf guruhlari konfiguratsiyasi ═══
  const GROUPS: Record<HazardGroup, {
    label: string; short: string; hint: string;
    badge: string; active: string;
  }> = {
    1: {
      label: tr("1-guruh · Oddiy", "Группа 1 · Простые"),
      short: tr("1-guruh", "Группа 1"),
      hint: tr(
        "Oddiy ishlar. Bir nechta ish birdan boshlansa, shu guruhdan faqat bitta yo'riqnoma ko'rsatiladi.",
        "Простые работы. При одновременном старте показывается только один инструктаж из этой группы."
      ),
      badge: "bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800",
      active: "bg-emerald-600 text-white border-emerald-600",
    },
    2: {
      label: tr("2-guruh · O'rtacha", "Группа 2 · Средние"),
      short: tr("2-guruh", "Группа 2"),
      hint: tr(
        "O'rtacha xavf. Har bir qoida bir smenada bir marta ko'rsatiladi, bir nechta ishda takrorlansa ham.",
        "Средний риск. Каждое правило показывается один раз за смену, даже если оно повторяется в нескольких работах."
      ),
      badge: "bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800",
      active: "bg-amber-500 text-white border-amber-500",
    },
    3: {
      label: tr("3-guruh · Xavfli", "Группа 3 · Опасные"),
      short: tr("3-guruh", "Группа 3"),
      hint: tr(
        "Xavfli ishlar. Har bir ish uchun qoida alohida va har safar ko'rsatiladi.",
        "Опасные работы. Правило показывается отдельно для каждой работы и каждый раз."
      ),
      badge: "bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800",
      active: "bg-rose-600 text-white border-rose-600",
    },
  };

  const loadData = async () => {
    setLoading(true);
    try {
      const data = await api.get<SafetyMeasure[]>("/api/safety-measures");
      setMeasures(data || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadData(); }, []);

  const filtered = measures.filter((m) => {
    const q = search.toLowerCase();
    const matchSearch =
      m.title.toLowerCase().includes(q) ||
      (m.code && m.code.toLowerCase().includes(q));
    const matchGroup = groupFilter === 0 || m.hazard_group === groupFilter;
    return matchSearch && matchGroup;
  });

  useEffect(() => {
    if (editModal && editorRef.current) {
      editorRef.current.innerHTML = content || "";
    }
  }, [editModal]);

  const openAdd = () => {
    setSelected(null);
    setCode("");
    setTitle("");
    setDescription("");
    setHazardGroup(2);
    setContent(
      `<ol>
  <li><strong>Shaxsiy himoya:</strong> Maxsus kiyim va himoya ko'zoynagi kiyilsin.</li>
  <li><strong>Texnika xavfsizligi:</strong> Dvigatel o'chirilib, boshmaklar qo'yilsin.</li>
  <li><strong>Tizim bosimi:</strong> Bosim ostida shlanglarni yechish qat'iyan man etiladi!</li>
</ol>`
    );
    setPreviewMode(false);
    setEditModal(true);
  };

  const openEdit = (m: SafetyMeasure) => {
    setSelected(m);
    setCode(m.code || "");
    setTitle(m.title);
    setDescription(m.description || "");
    setHazardGroup((m.hazard_group as HazardGroup) || 2);
    setContent(m.content);
    setPreviewMode(false);
    setEditModal(true);
  };

  const openView = (m: SafetyMeasure) => { setSelected(m); setViewModal(true); };

  const executeCmd = (cmd: string, val: string | undefined = undefined) => {
    document.execCommand(cmd, false, val);
    if (editorRef.current) setContent(editorRef.current.innerHTML);
  };

  const insertCallout = (type: "warning" | "danger") => {
    const isWarn = type === "warning";
    const bg = isWarn ? "#fffbeb" : "#fef2f2";
    const border = isWarn ? "#f59e0b" : "#ef4444";
    const icon = isWarn ? "⚠️ DIQQAT:" : "🛑 QAT'IYAN TAQIQLANADI:";
    const text = isWarn
      ? tr("Ushbu operatsiyani faqat yo'riqnomadan o'tgan mutaxassis bajarishi shart!", "Эту операцию должен выполнять только обученный специалист!")
      : tr("Bosim ostidagi yoki elektr ulangan holatda qismlarni yechish taqiqlanadi!", "Запрещается снимать детали под давлением или под напряжением!");

    const html = `<div style="background:${bg}; border-left:4px solid ${border}; padding:10px 14px; margin:10px 0; border-radius:6px; font-weight:600; color:#1e293b;">
      <span style="color:${border}; font-weight:bold; margin-right:6px;">${icon}</span> ${text}
    </div><p></p>`;

    document.execCommand("insertHTML", false, html);
    if (editorRef.current) setContent(editorRef.current.innerHTML);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const finalContent = editorRef.current ? editorRef.current.innerHTML.trim() : content.trim();

    if (!title.trim() || !finalContent || finalContent === "<p></p>") {
      return showNotice("warning", tr("Diqqat", "Внимание"), tr("Qoida sarlavhasi va batafsil matni kiritilishi shart!", "Заголовок и подробный текст правила обязательны!"));
    }

    setSaving(true);
    try {
      const payload = {
        code: code.trim() || null,
        title: title.trim(),
        description: description.trim() || null,
        content: finalContent,
        hazard_group: hazardGroup,
      };

      if (selected) await api.patch(`/api/safety-measures/${selected.id}`, payload);
      else await api.post("/api/safety-measures", payload);

      setEditModal(false);
      await loadData();
      showNotice("success", tr("Saqlandi", "Сохранено"), tr("Xavfsizlik qoidasi saqlandi.", "Правило безопасности сохранено."));
    } catch (err: any) {
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setSaving(false);
    }
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await api.delete(`/api/safety-measures/${deleteTarget.id}`);
      setDeleteTarget(null);
      await loadData();
      showNotice("success", tr("O'chirildi", "Удалено"), tr("Qoida o'chirildi.", "Правило удалено."));
    } catch (err: any) {
      setDeleteTarget(null);
      showNotice("error", tr("Xatolik", "Ошибка"), err?.response?.data?.detail || err?.message);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <Card className="flex flex-col border-slate-200 dark:border-slate-800 shadow-sm rounded-xl overflow-hidden bg-white dark:bg-slate-900 w-full">
      <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex flex-col gap-3 bg-white dark:bg-slate-900">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-[15px] font-bold text-slate-900 dark:text-white">{tr("Mehnat Muhofazasi va Xavfsizlik Qoidalari", "Правила охраны труда и техники безопасности")}</h2>
            <p className="text-[12px] text-slate-500 dark:text-slate-400 mt-0.5">{tr("Texnikalarni ta'mirlash va TXK jarayonida rioya qilinishi shart bo'lgan yo'riqnomalar", "Инструкции по ТБ, обязательные при ТО и ремонте техники")}</p>
          </div>

          <div className="flex items-center gap-3">
            <div className="relative w-72">
              <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-slate-400" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder={tr("Qoida nomi yoki kodi...", "Поиск по названию или коду...")}
                className="pl-9 h-10 text-[13px] bg-slate-50/50 dark:bg-slate-800 border-slate-200 dark:border-slate-700"
              />
            </div>
            <Button onClick={openAdd} className="bg-rose-600 hover:bg-rose-700 text-white h-10 px-4 font-bold">
              <PlusIcon className="size-4 mr-1.5" /> {tr("Yangi Qoida Qo'shish", "Новое правило ТБ")}
            </Button>
          </div>
        </div>

        {/* Guruh bo'yicha filtr */}
        <div className="flex items-center gap-1.5 flex-wrap">
          {([0, 1, 2, 3] as const).map((g) => {
            const isActive = groupFilter === g;
            return (
              <button
                key={g}
                type="button"
                onClick={() => setGroupFilter(g)}
                className={`px-3 py-1 rounded-lg border text-[12px] font-bold transition-colors ${
                  isActive
                    ? g === 0
                      ? "bg-slate-900 dark:bg-slate-100 text-white dark:text-slate-900 border-slate-900 dark:border-slate-100"
                      : GROUPS[g].active
                    : "bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700"
                }`}
              >
                {g === 0 ? tr("Hammasi", "Все") : GROUPS[g].short}
              </button>
            );
          })}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse whitespace-nowrap">
          <thead className="bg-slate-50 dark:bg-slate-800/70 border-b border-slate-200 dark:border-slate-800 text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
            <tr>
              <th className="py-3 px-4 w-12 text-center text-slate-400">№</th>
              <th className="py-3 px-4 w-28">{tr("Kodi", "Код")}</th>
              <th className="py-3 px-4 min-w-[280px]">{tr("Qoida Sarlavhasi (Nomi)", "Заголовок правила")}</th>
              <th className="py-3 px-4 w-32 text-center">{tr("Xavf guruhi", "Группа риска")}</th>
              <th className="py-3 px-4 min-w-[280px]">{tr("Qisqacha Tavsif", "Краткое описание")}</th>
              <th className="py-3 px-4 text-center w-28">{t("col_status")}</th>
              <th className="py-3 px-4 text-right w-32">{t("col_actions")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-[13px]">
            {loading ? (
              <tr><td colSpan={7} className="py-16 text-center"><Loader2 className="size-6 animate-spin mx-auto text-rose-500" /></td></tr>
            ) : filtered.length === 0 ? (
              <TableEmptyState colSpan={7} icon={ShieldAlertIcon} message={tr("Xavfsizlik qoidalari topilmadi.", "Правила ТБ не найдены.")} />
            ) : (
              filtered.map((m, i) => {
                const g = GROUPS[(m.hazard_group as HazardGroup) || 2];
                return (
                  <tr key={m.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/50 transition-colors group">
                    <td className="py-3.5 px-4 text-center text-slate-400 font-mono font-bold text-[12px]">{i + 1}</td>
                    <td className="py-3.5 px-4">
                      {m.code ? <Badge className="bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-mono font-bold text-[11px] px-2.5 py-0.5">{m.code}</Badge> : "—"}
                    </td>
                    <td className="py-3.5 px-4 font-bold text-slate-900 dark:text-white text-[13px]">{m.title}</td>
                    <td className="py-3.5 px-4 text-center">
                      <Badge variant="outline" className={`${g.badge} text-[11px] font-bold px-2.5`}>
                        {g.short}
                      </Badge>
                    </td>
                    <td className="py-3.5 px-4 text-slate-500 dark:text-slate-400 text-[12px] max-w-sm truncate whitespace-normal leading-snug">
                      {m.description || <span className="italic text-slate-400">{tr("Izoh yo'q", "Нет описания")}</span>}
                    </td>
                    <td className="py-3.5 px-4 text-center">
                      <Badge variant="outline" className="bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800 text-[11px] font-semibold px-2">
                        {tr("Faol", "Активно")}
                      </Badge>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-500 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-slate-800" onClick={() => openView(m)}><FileTextIcon className="size-4" /></Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-500 hover:text-amber-600 hover:bg-amber-50 dark:hover:bg-slate-800" onClick={() => openEdit(m)}><PencilIcon className="size-4" /></Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-slate-500 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-slate-800" onClick={() => setDeleteTarget(m)}><Trash2Icon className="size-4" /></Button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* ═══ TAHRIRLASH / YARATISH MODALI ═══ */}
      {editModal && (
        <Dialog open onOpenChange={setEditModal}>
          <DialogContent className="max-w-3xl rounded-2xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <form onSubmit={handleSubmit} className="space-y-4">
              <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-3">
                <DialogTitle className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <ShieldAlertIcon className="size-5 text-rose-600" />
                  {selected ? tr("Xavfsizlik qoidasini tahrirlash", "Редактировать правило ТБ") : tr("Yangi Xavfsizlik Qoidasi Yaratish", "Создание правила ТБ")}
                </DialogTitle>
              </DialogHeader>

              <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                <div className="sm:col-span-1">
                  <Label className="text-[12px] font-semibold text-slate-600 dark:text-slate-400 mb-1.5 block">{tr("Qoida Kodi", "Код")} *</Label>
                  <Input value={code} onChange={(e) => setCode(e.target.value)} placeholder="XQ-01" className="h-10 text-[13px] font-mono font-bold" />
                </div>
                <div className="sm:col-span-3">
                  <Label className="text-[12px] font-semibold text-slate-600 dark:text-slate-400 mb-1.5 block">{tr("Qoida Sarlavhasi (Nomi)", "Заголовок правила")} *</Label>
                  <Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Gidravlika tizimi xavfsizligi..." className="h-10 text-[13px] font-bold" required autoFocus />
                </div>
              </div>

              <div>
                <Label className="text-[12px] font-semibold text-slate-600 dark:text-slate-400 mb-1.5 block">{tr("Qisqacha ta'rif", "Краткое описание")}</Label>
                <Input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Bosim ostida shlanglarni yechish taqiqlanadi..." className="h-10 text-[13px]" />
              </div>

              {/* Xavf guruhi tanlash */}
              <div>
                <Label className="text-[12px] font-bold text-slate-800 dark:text-slate-200 mb-1.5 block">
                  {tr("Xavf guruhi", "Группа риска")} *
                </Label>
                <div className="grid grid-cols-3 gap-2">
                  {([1, 2, 3] as HazardGroup[]).map((g) => {
                    const isActive = hazardGroup === g;
                    return (
                      <button
                        key={g}
                        type="button"
                        onClick={() => setHazardGroup(g)}
                        className={`h-10 rounded-lg border text-[13px] font-bold transition-colors ${
                          isActive
                            ? GROUPS[g].active
                            : "bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700"
                        }`}
                      >
                        {GROUPS[g].label}
                      </button>
                    );
                  })}
                </div>
                <p className="text-[11.5px] text-slate-500 dark:text-slate-400 mt-1.5 leading-snug">
                  {GROUPS[hazardGroup].hint}
                </p>
              </div>

              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <Label className="text-[12px] font-bold text-slate-800 dark:text-slate-200">
                    {tr("Batafsil Xavfsizlik Talablari (Punktlar)", "Подробные требования ТБ (Пункты)")} *
                  </Label>
                  <button type="button" onClick={() => setPreviewMode(!previewMode)} className="text-[11px] font-bold text-rose-600 hover:text-rose-700 underline">
                    {previewMode ? tr("Tahrirlashga qaytish", "Вернуться к редактору") : tr("Ko'rinishni tekshirish (Preview)", "Предпросмотр")}
                  </button>
                </div>

                <div className="border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden bg-white dark:bg-slate-900 shadow-sm">
                  <div className="flex items-center gap-1 p-1.5 bg-slate-50 dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700 flex-wrap">
                    <button type="button" onClick={() => executeCmd("bold")} className="px-2 py-1 bg-white dark:bg-slate-700 text-slate-800 dark:text-slate-200 font-bold rounded border text-xs">B</button>
                    <button type="button" onClick={() => executeCmd("italic")} className="px-2.5 py-1 bg-white dark:bg-slate-700 text-slate-800 dark:text-slate-200 italic rounded border text-xs">I</button>
                    <button type="button" onClick={() => executeCmd("underline")} className="px-2 py-1 bg-white dark:bg-slate-700 text-slate-800 dark:text-slate-200 underline rounded border text-xs">U</button>
                    <div className="w-[1px] h-4 bg-slate-300 dark:bg-slate-700 mx-1" />
                    <button type="button" onClick={() => executeCmd("insertOrderedList")} className="px-2.5 py-1 bg-white dark:bg-slate-700 text-slate-700 dark:text-slate-200 rounded border text-xs font-mono font-bold">1. 2. 3.</button>
                    <button type="button" onClick={() => executeCmd("insertUnorderedList")} className="px-2.5 py-1 bg-white dark:bg-slate-700 text-slate-700 dark:text-slate-200 rounded border text-xs font-bold">• Ro'yxat</button>
                    <div className="w-[1px] h-4 bg-slate-300 dark:bg-slate-700 mx-1" />
                    <button type="button" onClick={() => insertCallout("warning")} className="px-2.5 py-1 bg-amber-50 text-amber-900 border border-amber-300 font-bold rounded text-xs">⚠️ Diqqat</button>
                    <button type="button" onClick={() => insertCallout("danger")} className="px-2.5 py-1 bg-rose-50 text-rose-900 border border-rose-300 font-bold rounded text-xs">🛑 Taqiqlanadi</button>
                  </div>

                  {previewMode ? (
                    <div className="p-4 min-h-[180px] bg-amber-50/20 dark:bg-slate-950 text-[13px] leading-relaxed font-medium [&>ol]:list-decimal [&>ol]:pl-5 [&>ul]:list-disc [&>ul]:pl-5" dangerouslySetInnerHTML={{ __html: sanitizeHtml(content) }} />
                  ) : (
                    <div ref={editorRef} contentEditable onInput={(e) => setContent(e.currentTarget.innerHTML)} className="p-3 min-h-[180px] outline-none text-[13px] leading-relaxed text-slate-900 dark:text-slate-100 [&>ol]:list-decimal [&>ol]:pl-5 [&>ul]:list-disc [&>ul]:pl-5" />
                  )}
                </div>
              </div>

              <DialogFooter className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setEditModal(false)}>{t("btn_cancel")}</Button>
                <Button type="submit" disabled={saving || !title.trim()} className="bg-rose-600 hover:bg-rose-700 text-white min-w-[120px] font-bold">
                  {saving ? <Loader2 className="size-4 animate-spin mr-2" /> : t("btn_save")}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══ KO'RISH MODALI ═══ */}
      {viewModal && selected && (
        <Dialog open onOpenChange={setViewModal}>
          <DialogContent className="max-w-3xl rounded-2xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader className="border-b border-slate-100 dark:border-slate-800 pb-3">
              <div className="flex items-center gap-2 mb-1 flex-wrap">
                {selected.code && (
                  <Badge className="bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-mono font-bold text-xs px-2.5 py-0.5">
                    {selected.code}
                  </Badge>
                )}
                <Badge variant="outline" className={`${GROUPS[(selected.hazard_group as HazardGroup) || 2].badge} text-xs font-bold px-2.5 py-0.5`}>
                  {GROUPS[(selected.hazard_group as HazardGroup) || 2].label}
                </Badge>
                <span className="text-[11px] text-slate-400 font-bold uppercase tracking-wider">
                  {t("safety_rule_title")}
                </span>
              </div>
              <DialogTitle className="text-lg font-bold text-slate-900 dark:text-white leading-snug">
                {selected.title}
              </DialogTitle>
              {selected.description && <p className="text-xs text-slate-500 mt-1 italic">{selected.description}</p>}
            </DialogHeader>

            <div className="py-4">
              <div className="p-5 bg-slate-50/80 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-xl space-y-3">
                <div className="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-xs uppercase tracking-wide">
                  <ShieldAlertIcon className="size-4 text-rose-600" /> {t("wc_mandatory_rules")}
                </div>
                <div className="text-[13px] text-slate-800 dark:text-slate-200 leading-relaxed font-medium [&>ol]:list-decimal [&>ol]:pl-5 [&>ol>li]:mb-1.5 [&>ul]:list-disc [&>ul]:pl-5 [&>ul>li]:mb-1.5" dangerouslySetInnerHTML={{ __html: sanitizeHtml(selected.content) }} />
              </div>
            </div>

            <DialogFooter className="border-t border-slate-100 dark:border-slate-800 pt-3">
              <Button onClick={() => setViewModal(false)} className="bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white h-9 px-6 text-xs font-bold rounded-lg">
                {t("btn_close")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      {/* ═══ O'CHIRISH TASDIQLASH MODALI ═══ */}
      {deleteTarget && (
        <Dialog open onOpenChange={(o) => { if (!o && !deleting) setDeleteTarget(null); }}>
          <DialogContent className="max-w-md rounded-2xl p-6 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100">
            <DialogHeader>
              <DialogTitle className="text-base font-bold flex items-center gap-2">
                <Trash2Icon className="size-5 text-rose-600" />
                {tr("Qoidani o'chirish", "Удаление правила")}
              </DialogTitle>
            </DialogHeader>
            <p className="text-[13px] text-slate-600 dark:text-slate-300 leading-relaxed py-2">
              {tr(
                `"${deleteTarget.title}" qoidasini o'chirishni tasdiqlaysizmi?`,
                `Удалить правило "${deleteTarget.title}"?`
              )}
            </p>
            <DialogFooter className="pt-3 border-t border-slate-100 dark:border-slate-800 flex justify-end gap-2">
              <Button type="button" variant="outline" disabled={deleting} onClick={() => setDeleteTarget(null)}>
                {t("btn_cancel")}
              </Button>
              <Button type="button" disabled={deleting} onClick={confirmDelete} className="bg-rose-600 hover:bg-rose-700 text-white min-w-[110px] font-bold">
                {deleting ? <Loader2 className="size-4 animate-spin" /> : tr("O'chirish", "Удалить")}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </Card>
  );
}