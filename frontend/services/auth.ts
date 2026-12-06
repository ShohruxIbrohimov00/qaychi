// services/auth.ts

// Brauzerda nisbiy yo'l (Nginx /api/ ni backend'ga yo'naltiradi), SSR'da env yoki lokal backend
const API_URL =
  typeof window !== "undefined"
    ? ""
    : process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export type Role =
  | "admin"
  | "engineer"
  | "master"
  | "inspector"
  | "chief"
  | "manager"
  | "worker"
  | "accountant"
  | "kiosk";

export interface User {
  id: number;
  username: string;
  full_name: string;
  role: Role;
}

export interface Session {
  access_token: string;
  token_type?: string;
  user: User;
}

export interface NavItemType {
  title: string;
  href: string;
  description?: string;
  icon?: any;
  roles: Role[];
}

// ✅ Sahifa → rollar uchun YAGONA manba. components/AppLayout.tsx menyusi ham
// rollarni shu yerdan oladi (navRoles), shuning uchun faqat shu ro'yxatni o'zgartiring.
const ALL_MENU_ITEMS: NavItemType[] = [
  {
    title: "Boshqaruv paneli",
    href: "/dashboard",
    roles: ["admin", "manager", "chief", "engineer", "master", "inspector"],
  },
  {
    title: "TXK rejalashtirish",
    href: "/monitoring",
    roles: ["admin", "manager", "chief", "engineer", "master"],
  },
  {
    title: "Chilangar kabineti",
    href: "/ishchi",
    roles: ["worker"],
  },
  {
    title: "Smena va davomat",
    href: "/smena",
    roles: ["master", "admin"],
  },
  {
    title: "Barcha ishlar",
    href: "/barchaishlar",
    roles: ["kiosk", "admin", "master"],
  },
  {
    title: "Topshiriqlar jurnali",
    href: "/journal",
    roles: ["admin", "master", "inspector"],
  },
  {
    title: "Topshiriqlar tarixi",
    href: "/journaltarixi",
    roles: ["admin", "manager", "chief", "engineer", "master", "inspector"],
  },
  {
    title: "Smena Dalolatnomasi",
    href: "/dalolatnoma",
    roles: ["admin", "manager", "chief", "master", "inspector"],
  },
  {
    title: "Motochas nazorati",
    href: "/motochas",
    roles: ["admin", "manager", "engineer"],
  },
  {
    title: "TXK Reglamentlari",
    href: "/reglaments",
    roles: ["admin", "manager", "engineer"],
  },
  {
    title: "Moy va Filtrlar",
    href: "/ehtiyotqismlar",
    roles: ["admin", "manager", "engineer"],
  },
  {
    title: "Texnika tarixi",
    href: "/texnikatarixi",
    roles: ["admin", "manager", "chief", "engineer", "master", "inspector"],
  },
  {
    title: "Oylik hisobot & Mukofot",
    href: "/hisobotlar",
    roles: ["admin", "manager", "chief", "engineer", "accountant"],
  },
  {
    title: "Tizim sozlamalari",
    href: "/sozlamalar",
    roles: ["admin", "engineer"],
  },
];

/** Sahifaga kira oladigan rollar (menyu va route-guard uchun yagona manba). */
export function navRoles(href: string): Role[] {
  return ALL_MENU_ITEMS.find((i) => i.href === href)?.roles ?? [];
}

export function canAccess(href: string, role: Role): boolean {
  if (["/login", "/forbidden", "/offline", "/dashboard"].includes(href)) return true;

  // /journal/xyz kabi ichki yo'llar ham asosiy sahifa qoidasiga bo'ysunsin
  const item = ALL_MENU_ITEMS.find((i) => href === i.href || href.startsWith(`${i.href}/`));
  if (!item) return true;

  return item.roles.includes(role);
}

export async function login(username: string, password: string): Promise<Session> {
  try {
    const response = await fetch(`${API_URL}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || "Login yoki parol xato");
    }

    const data: Session = await response.json();

    if (typeof window !== "undefined") {
      // Token faqat bitta joyda: "uat_session". Eski kalitlar tozalanadi.
      logout();
      localStorage.setItem("uat_session", JSON.stringify(data));
    }
    return data;
  } catch (error: any) {
    console.error("Login xatosi:", error);
    throw error;
  }
}

export function getSession(): Session | null {
  if (typeof window === "undefined") return null;
  const sessionStr = localStorage.getItem("uat_session");
  if (!sessionStr) return null;
  try {
    return JSON.parse(sessionStr);
  } catch {
    logout();
    return null;
  }
}

export function logout() {
  if (typeof window !== "undefined") {
    localStorage.removeItem("uat_session");
    localStorage.removeItem("auth_token");
    localStorage.removeItem("access_token");
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  }
}

export function getDefaultRoute(role: Role): string {
  // "/" bilan tugashi shart: statik eksportda router "/x/index.txt" ni so'raydi ("/x.txt" yo'q)
  if (role === "kiosk") return "/barchaishlar/";
  if (role === "worker") return "/ishchi/";
  return "/dashboard/";
}