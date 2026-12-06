"use client";

import { useEffect, useMemo, useState } from "react";
import type { ReactNode, ComponentType } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Activity, LayoutDashboard, BookOpen, ClipboardCheck, Menu, X,
  UserRound, LogOut, Package, History, UserCog, FileCheck,
  BarChart3, ClipboardList, CalendarDays, Clock3, ChevronLeft,
  ChevronRight, Settings2, PanelLeft, LucideProps, Wrench,
  SunIcon, MoonIcon
} from "lucide-react";
import { getSession, logout, navRoles, type Role } from "@/services/auth";
import { useRouteGuard, normalizePath } from "@/lib/route-guard";
import { Sheet, SheetContent } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { SettingsProvider } from "@/lib/settings";
import { I18nThemeProvider, useI18nTheme } from "@/lib/i18n-theme";
import { PwaRegister } from "@/components/pwa-register";
import { api } from "@/lib/api";

/* =====================================================
   TYPES
===================================================== */
export type AppRole = Role | "accountant";

interface AppUser {
  id?: number;
  role?: string;
  full_name?: string;
  username?: string;
}

interface RoleSetting {
  label: string;
  description: string;
}

type MenuSection = "main" | "operations" | "fleet" | "analytics";

interface MenuItem {
  titleKey: any; 
  href: string;
  icon: ComponentType<LucideProps>;
  roles: AppRole[];
  section: MenuSection;
}

const ALL_ROLES: AppRole[] = [
  "admin", "engineer", "master", "inspector",
  "chief", "manager", "worker", "accountant", "kiosk",
];

const ROLE_COLORS: Record<AppRole, string> = {
  admin: "bg-rose-50 text-rose-700 dark:bg-rose-950 dark:text-rose-300",
  engineer: "bg-indigo-50 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300",
  master: "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300",
  inspector: "bg-sky-50 text-sky-700 dark:bg-sky-950 dark:text-sky-300",
  chief: "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300",
  manager: "bg-purple-50 text-purple-700 dark:bg-purple-950 dark:text-purple-300",
  worker: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
  accountant: "bg-teal-50 text-teal-700 dark:bg-teal-950 dark:text-teal-300",
  kiosk: "bg-cyan-50 text-cyan-700 dark:bg-cyan-950 dark:text-cyan-300",
};

function normalizeRole(value?: string): AppRole {
  const role = value?.toLowerCase();
  return ALL_ROLES.includes(role as AppRole) ? (role as AppRole) : "worker";
}

/* =====================================================
   MENU (Kiosk uchun faqat barchaishlar, dashboard yo'q!)
===================================================== */
const ALL_MENU_ITEMS: MenuItem[] = [
  {
    titleKey: "dashboard",
    href: "/dashboard",
    icon: LayoutDashboard,
    roles: navRoles("/dashboard"),
    section: "main",
  },
  {
    titleKey: "worker_cabinet",
    href: "/ishchi",
    icon: UserCog,
    roles: navRoles("/ishchi"),
    section: "main",
  },
  {
    titleKey: "monitoring",
    href: "/monitoring",
    icon: Activity,
    roles: navRoles("/monitoring"),
    section: "operations",
  },
  {
    titleKey: "shifts",
    href: "/smena",
    icon: Clock3,
    roles: navRoles("/smena"),
    section: "operations",
  },
  {
    titleKey: "kiosk",
    href: "/barchaishlar",
    icon: Wrench,
    roles: navRoles("/barchaishlar"),
    section: "operations",
  },
  {
    titleKey: "journal",
    href: "/journal",
    icon: ClipboardList,
    roles: navRoles("/journal"),
    section: "operations",
  },
  {
    titleKey: "journal_history",
    href: "/journaltarixi",
    icon: CalendarDays,
    roles: navRoles("/journaltarixi"),
    section: "operations",
  },
  {
    titleKey: "act",
    href: "/dalolatnoma",
    icon: FileCheck,
    roles: navRoles("/dalolatnoma"),
    section: "operations",
  },
  {
    titleKey: "moto_control",
    href: "/motochas",
    icon: ClipboardCheck,
    roles: navRoles("/motochas"),
    section: "fleet",
  },
  {
    titleKey: "reglaments",
    href: "/reglaments",
    icon: BookOpen,
    roles: navRoles("/reglaments"),
    section: "fleet",
  },
  {
    titleKey: "consumables",
    href: "/ehtiyotqismlar",
    icon: Package,
    roles: navRoles("/ehtiyotqismlar"),
    section: "fleet",
  },
  {
    titleKey: "tech_history",
    href: "/texnikatarixi",
    icon: History,
    roles: navRoles("/texnikatarixi"),
    section: "fleet",
  },
  {
    titleKey: "reports",
    href: "/hisobotlar",
    icon: BarChart3,
    roles: navRoles("/hisobotlar"),
    section: "analytics",
  },
  {
    titleKey: "settings",
    href: "/sozlamalar",
    icon: Settings2,
    roles: navRoles("/sozlamalar"),
    section: "analytics",
  },
];

/* =====================================================
   CLOCK
===================================================== */
function LiveClock() {
  const [time, setTime] = useState<Date | null>(null);

  useEffect(() => {
    const update = () => setTime(new Date());
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <span className="font-mono text-xs tabular-nums text-slate-600 dark:text-slate-400">
      {time ? time.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "--:--:--"}
    </span>
  );
}

/* =====================================================
   SIDEBAR NAVIGATION ITEM (Xatolar tuzatildi)
===================================================== */
function NavItem({
  item,
  pathname,
  collapsed,
  onNavigate,
}: {
  item: MenuItem;
  pathname: string;
  collapsed: boolean;
  onNavigate?: () => void;
}) {
  const { t } = useI18nTheme();
  const Icon = item.icon;
  const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
  const title = t(item.titleKey as any);

  return (
    <Link
      href={item.href}
      onClick={onNavigate}
      title={collapsed ? title : undefined}
      aria-current={active ? "page" : undefined}
      className={cn(
        "group relative flex h-10 items-center rounded-md text-[13px] transition-colors duration-150",
        collapsed ? "justify-center px-0" : "gap-3 px-3",
        active
          ? "bg-blue-50 font-semibold text-blue-800 dark:bg-blue-900/40 dark:text-blue-300"
          : "font-medium text-slate-600 hover:bg-slate-50 hover:text-slate-950 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100"
      )}
    >
      {active && (
        <span className="absolute bottom-2 left-0 top-2 w-[3px] rounded-r bg-blue-700 dark:bg-blue-500" />
      )}

      <Icon
        className={cn(
          "size-[18px] shrink-0",
          active ? "text-blue-700 dark:text-blue-400" : "text-slate-400 group-hover:text-slate-700 dark:text-slate-500 dark:group-hover:text-slate-300"
        )}
        strokeWidth={active ? 2 : 1}
      />

      {!collapsed && (
        <>
          <span className="min-w-0 flex-1 truncate">{title}</span>
          {active && <span className="size-1.5 rounded-full bg-blue-700 dark:bg-blue-400" />}
        </>
      )}
    </Link>
  );
}

/* =====================================================
   SIDEBAR
===================================================== */
function SidebarNav({
  user,
  roleSettings,
  collapsed,
  onToggle,
  mobile = false,
  onNavigate,
}: {
  user: AppUser;
  roleSettings: Record<string, RoleSetting>;
  collapsed: boolean;
  onToggle: () => void;
  mobile?: boolean;
  onNavigate?: () => void;
}) {
  const pathname = usePathname();
  const { t } = useI18nTheme();
  const role = normalizeRole(user.role);

  const menuGroups = [
    { id: "main", title: t("general_group" as any) },
    { id: "operations", title: t("operations_group" as any) },
    { id: "fleet", title: t("fleet_group" as any) },
    { id: "analytics", title: t("analytics_group" as any) },
  ];

  const groups = useMemo(() => {
    const permitted = ALL_MENU_ITEMS.filter((item) => item.roles.includes(role));
    return menuGroups
      .map((group) => ({
        ...group,
        items: permitted.filter((item) => item.section === group.id),
      }))
      .filter((group) => group.items.length > 0);
  }, [role]);

  const roleLabel = roleSettings[role]?.label || role;
  const isCollapsed = collapsed && !mobile;

  return (
    <aside
      className={cn(
        "flex h-full min-h-0 flex-col overflow-hidden bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transition-[width] duration-200 ease-out",
        isCollapsed ? "w-[72px]" : "w-[260px]"
      )}
    >
      {/* BRAND */}
      <div
        className={cn(
          "flex h-[68px] shrink-0 items-center border-b border-slate-200 dark:border-slate-800",
          isCollapsed ? "justify-center px-2" : "gap-3 px-5"
        )}
      >
        <Link
          href={role === "kiosk" ? "/barchaishlar" : role === "worker" ? "/ishchi" : "/dashboard"}
          onClick={onNavigate}
          className="flex min-w-0 items-center gap-3"
          title={t("system_name")}
        >
          <img src="/txn.png" alt="TXN" className="size-9 shrink-0 rounded-lg object-contain" />

          {!isCollapsed && (
            <div className="min-w-0">
              <p className="truncate text-[14px] font-bold tracking-tight text-slate-900 dark:text-white">
                {t("system_name")}
              </p>
              <p className="mt-0.5 text-[10px] font-medium text-slate-500 dark:text-slate-400">
                {t("system_sub")}
              </p>
            </div>
          )}
        </Link>
      </div>

      {/* NAVIGATION */}
      <nav
        aria-label="Navigation"
        className={cn(
          "min-h-0 flex-1 space-y-5 overflow-y-auto overflow-x-hidden py-5",
          isCollapsed ? "px-2" : "px-3"
        )}
      >
        {groups.map((group) => (
          <section key={group.id}>
            {!isCollapsed && (
              <p className="mb-2 px-3 text-[10px] font-bold tracking-[0.09em] text-slate-400 dark:text-slate-500">
                {group.title}
              </p>
            )}

            {isCollapsed && <div className="mx-auto mb-3 h-px w-7 bg-slate-200 dark:bg-slate-800" />}

            <div className="space-y-1">
              {group.items.map((item) => (
                <NavItem
                  key={item.href}
                  item={item}
                  pathname={pathname}
                  collapsed={isCollapsed}
                  onNavigate={onNavigate}
                />
              ))}
            </div>
          </section>
        ))}
      </nav>

      {/* USER */}
      <div className="shrink-0 border-t border-slate-200 dark:border-slate-800 p-3">
        <div
          className={cn(
            "flex min-h-11 items-center rounded-md",
            isCollapsed ? "justify-center" : "gap-3 bg-slate-50 dark:bg-slate-800/60 px-2.5 py-2"
          )}
          title={isCollapsed ? user.full_name || user.username : undefined}
        >
          <div className="flex size-8 shrink-0 items-center justify-center rounded-full border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300">
            <UserRound size={17} />
          </div>

          {!isCollapsed && (
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs font-semibold text-slate-800 dark:text-slate-200">
                {user.full_name || user.username || t("user_default")}
              </p>
              <p className="mt-0.5 truncate text-[10px] text-slate-500 dark:text-slate-400">
                {roleLabel}
              </p>
            </div>
          )}
        </div>

        {!mobile && (
          <button
            type="button"
            onClick={onToggle}
            aria-label={t("collapse_menu")}
            title={t("collapse_menu")}
            className={cn(
              "mt-3 flex h-9 w-full items-center rounded-md border border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 transition-colors hover:border-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-100",
              isCollapsed ? "justify-center" : "gap-2 px-3"
            )}
          >
            {isCollapsed ? (
              <ChevronRight size={17} />
            ) : (
              <>
                <PanelLeft size={16} />
                <span className="flex-1 text-left text-xs font-medium">{t("collapse_menu")}</span>
                <ChevronLeft size={15} />
              </>
            )}
          </button>
        )}
      </div>
    </aside>
  );
}

/* =====================================================
   MAIN LAYOUT CONTENT
===================================================== */
function LayoutInner({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { locale, setLocale, theme, toggleTheme, t } = useI18nTheme();

  const [user, setUser] = useState<AppUser | null>(null);
  const [mounted, setMounted] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [roleSettings, setRoleSettings] = useState<Record<string, RoleSetting>>({});

  useRouteGuard();

  useEffect(() => {
    setMounted(true);
    const session = getSession();
    const currentUser = session?.user || null;
    setUser(currentUser);

    const role = currentUser?.role?.toLowerCase();

    // ✅ KIOSK FAQAT /barchaishlar SAHIFASIDA BO'LISHI SHART!
    // Statik eksportda yo'l "/barchaishlar/" ko'rinishida keladi — solishtirishdan oldin normallashtiramiz,
    // yo'naltirishda esa "/" bilan tugaydigan manzil (aks holda "/x.txt" 404 -> sahifa qayta yuklanadi)
    const path = normalizePath(pathname);
    if (role === "kiosk") {
      if (path !== "/barchaishlar") {
        router.replace("/barchaishlar/");
      }
      return;
    }

    // Boshqa foydalanuvchilar yo'naltirilishi
    if (path === "/") {
      if (role === "worker") {
        router.replace("/ishchi/");
      } else {
        router.replace("/dashboard/");
      }
    }
  }, [pathname, router]);

  
  useEffect(() => {
    let cancelled = false;

    async function loadRoles() {
      // Login qilmagan foydalanuvchiga roles so'rovi yuborilmaydi
      if (!api.getToken() || pathname?.startsWith("/login")) {
        return;
      }

      try {
        const data = await api.get<
          { code: string; name: string; description?: string }[]
        >("/api/roles");

        if (!data || cancelled) return;

        const result: Record<string, RoleSetting> = {};

        data.forEach((item) => {
          result[item.code] = {
            label: item.name,
            description: item.description || "",
          };
        });

        if (!cancelled) {
          setRoleSettings(result);
        }
      } catch (error) {
        console.error("Rollarni yuklashda xato:", error);
      }
    }

    loadRoles();

    return () => {
      cancelled = true;
    };
  }, [pathname]);


  useEffect(() => {
    setMobileOpen(false);
  }, [pathname]);

  const page = useMemo(() => {
    return ALL_MENU_ITEMS.find((item) => pathname === item.href || pathname.startsWith(`${item.href}/`));
  }, [pathname]);

  const handleLogout = async () => {
    // Serverda ham tokenni bekor qilamiz (o'g'irlangan/eski token ishlamasligi uchun).
    // Tarmoq xatosi chiqishga to'sqinlik qilmasligi kerak.
    try {
      await api.post("/api/auth/logout");
    } catch {
      /* e'tiborsiz */
    }
    logout();
    router.replace("/login/");
  };

  const normPath = normalizePath(pathname);
  if (
    normPath === "/login" ||
    normPath === "/forbidden" ||
    normPath === "/offline"
  ) {
    return <SettingsProvider>{children}</SettingsProvider>;
  }

  if (!mounted || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="flex flex-col items-center gap-3">
          <img src="/txn.png" alt="TXN" className="size-11 rounded-lg object-contain" />
          <div className="h-1 w-20 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
            <div className="h-full w-1/2 animate-pulse rounded-full bg-blue-700" />
          </div>
        </div>
      </div>
    );
  }

  const role = normalizeRole(user.role);
  const roleLabel = roleSettings[role]?.label || role;
  const isKiosk = role === "kiosk";

  const pageTitle = isKiosk
    ? "Ustaxona Kioski (Barcha ishlar)"
    : page
    ? t(page.titleKey as any)
    : pathname === "/dashboard"
    ? t("dashboard")
    : t("system_name");

  return (
    <div className="flex h-dvh min-h-0 overflow-hidden bg-[#f5f7fa] dark:bg-slate-950 font-sans text-slate-900 dark:text-slate-100">
      
      {/* ❌ AGAR FOYDALANUVCHI KIOSK BO'LSA SIDEBAR UMUMAN CHIQMAYDI */}
      {!isKiosk && (
        <>
          {/* DESKTOP SIDEBAR */}
          <div className="hidden h-full shrink-0 lg:block">
            <SidebarNav
              user={user}
              roleSettings={roleSettings}
              collapsed={collapsed}
              onToggle={() => setCollapsed((v) => !v)}
            />
          </div>

          {/* MOBILE SIDEBAR */}
          <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
            <SheetContent side="left" showClose={false} className="w-[280px] border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-0">
              <button
                type="button"
                aria-label="Close"
                onClick={() => setMobileOpen(false)}
                className="absolute right-3 top-4 z-20 flex size-8 items-center justify-center rounded-md text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X size={18} />
              </button>
              <SidebarNav
                user={user}
                roleSettings={roleSettings}
                collapsed={false}
                onToggle={() => {}}
                mobile
                onNavigate={() => setMobileOpen(false)}
              />
            </SheetContent>
          </Sheet>
        </>
      )}

      {/* MAIN CONTENT AREA */}
      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        {/* TOP HEADER */}
        <header className="z-20 flex h-[68px] shrink-0 items-center justify-between gap-3 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-4 sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            {!isKiosk && (
              <Button
                variant="outline"
                size="icon"
                aria-label="Open menu"
                className="size-9 shrink-0 rounded-md border-slate-200 dark:border-slate-700 lg:hidden"
                onClick={() => setMobileOpen(true)}
              >
                <Menu size={18} />
              </Button>
            )}

            {isKiosk && (
              <img src="/txn.png" alt="TXN" className="size-9 shrink-0 rounded-lg object-contain" />
            )}

            <div className="min-w-0">
              <h1 className="truncate text-sm font-semibold text-slate-900 dark:text-white sm:text-base">
                {pageTitle}
              </h1>
              <p className="mt-0.5 hidden text-[11px] text-slate-500 dark:text-slate-400 sm:block">
                {t("system_name")} {isKiosk ? "• Ustaxona terminali" : `/ ${pageTitle}`}
              </p>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-4">
            {/* 1. TIL ALMASHTIRGICH (UZ / RU) */}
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

            {/* 2. TUNGI / KUNDUZGI REJIM */}
            <button
              type="button"
              onClick={toggleTheme}
              title={theme === "light" ? t("night_mode") : t("day_mode")}
              className="flex size-9 items-center justify-center rounded-lg border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              {theme === "light" ? <MoonIcon size={17} /> : <SunIcon size={17} className="text-amber-400" />}
            </button>

            {/* Live Clock */}
            <div className="hidden items-center gap-2 border-r border-slate-200 dark:border-slate-800 pr-3 sm:flex">
              <Clock3 size={15} className="text-slate-400" />
              <LiveClock />
            </div>

            {/* User profil */}
            <div className="hidden items-center gap-2.5 sm:flex">
              <div className="flex size-9 items-center justify-center rounded-full border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                <UserRound size={17} />
              </div>

              <div className="hidden min-w-0 lg:block">
                <p className="max-w-40 truncate text-xs font-semibold text-slate-800 dark:text-slate-200">
                  {user.full_name || user.username || t("user_default")}
                </p>
                <Badge variant="outline" className={cn("mt-1 border-0 px-1.5 py-0 text-[10px] font-medium", ROLE_COLORS[role])}>
                  {roleLabel}
                </Badge>
              </div>
            </div>

            {/* Chiqish */}
            <button
              type="button"
              onClick={handleLogout}
              title={t("logout")}
              aria-label={t("logout")}
              className="flex size-9 items-center justify-center rounded-md border border-slate-200 dark:border-slate-700 text-slate-500 hover:border-rose-200 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-950/50 dark:hover:text-rose-400 transition-colors"
            >
              <LogOut size={17} />
            </button>
          </div>
        </header>

        {/* PAGE CONTENT */}
        <main className="flex min-h-0 flex-1 flex-col overflow-y-auto bg-slate-50 dark:bg-slate-950">
          {/* flex-1: bo'sh joyni to'ldiradi, footer bilan birga ekranga sig'adi (min-h-full scroll chiqarardi) */}
          <div className="mx-auto w-full max-w-[1800px] flex-1 p-4 sm:p-6 xl:p-8">
            {children}
          </div>

          <footer className="flex min-h-10 shrink-0 items-center justify-between gap-3 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-4 text-[10px] text-slate-500 dark:text-slate-400 sm:px-6">
            <span>{t("system_name")}</span>
            <span>{isKiosk ? "Ustaxona elektron jurnali" : t("system_sub")}</span>
          </footer>
        </main>
      </div>
    </div>
  );
}

export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <I18nThemeProvider>
      <SettingsProvider>
        <LayoutInner>{children}</LayoutInner>
        <PwaRegister />
      </SettingsProvider>
    </I18nThemeProvider>
  );
}

