// lib/route-guard.tsx
"use client";

import { useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import { getSession, canAccess } from "@/services/auth";

/** "/login/" -> "/login" (statik eksportda trailingSlash: true bo'lgani uchun yo'l "/" bilan tugashi mumkin) */
export function normalizePath(p: string | null | undefined): string {
  const s = (p || "/").replace(/\/+$/, "");
  return s || "/";
}

export function useRouteGuard() {
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    const path = normalizePath(pathname);

    // 1. Ochiq sahifalar (hech qanday tekshiruv va yo'naltirish shart emas)
    const publicPaths = ["/login", "/forbidden", "/offline"];
    if (publicPaths.includes(path)) return;

    const session = getSession();

    // 2. Agar foydalanuvchi kirmagan bo'lsa -> Loginga yuborish
    // ⚠️ Oxiridagi "/" muhim: statik eksportda "/login/index.txt" mavjud, "/login.txt" esa yo'q
    // (aks holda 404 -> sahifa to'liq qayta yuklanadi).
    if (!session || !session.user) {
      router.replace("/login/");
      return;
    }

    // 3. Agar kirdi, lekin huquqi yo'q sahifaga kirmoqchi bo'lsa
    if (session.user.role) {
      // /dashboard barcha kirgan foydalanuvchilar uchun har doim ochiq!
      if (path === "/dashboard") return;

      const hasAccess = canAccess(path, session.user.role);
      if (!hasAccess) {
        console.warn(`⚠️ Ruxsat cheklangan: ${path} (${session.user.role} roli uchun)`);
        router.replace("/forbidden/");
      }
    }
  }, [pathname, router]);
}
