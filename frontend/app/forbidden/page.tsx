"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ShieldAlertIcon, LogInIcon, HomeIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getSession } from "@/services/auth";
import { useI18nTheme } from "@/lib/i18n-theme";

export default function ForbiddenPage() {
  const { t } = useI18nTheme();
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    const session = getSession();
    setUser(session?.user || null);
  }, []);

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-50 dark:bg-slate-950">
      <Card className="p-8 sm:p-10 text-center max-w-md w-full bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 shadow-xl rounded-2xl space-y-5">
        <div className="w-16 h-16 mx-auto rounded-2xl bg-rose-50 dark:bg-rose-950/60 border border-rose-100 dark:border-rose-800 flex items-center justify-center shadow-inner">
          <ShieldAlertIcon className="size-9 text-rose-600 dark:text-rose-400" />
        </div>

        <div className="space-y-1.5">
          <span className="text-[11px] font-bold uppercase tracking-wider text-rose-600 dark:text-rose-400 bg-rose-50 dark:bg-rose-950/60 px-2.5 py-1 rounded-full border border-rose-200 dark:border-rose-800">
            {t("forb_badge")}
          </span>
          <h1 className="text-xl font-black text-slate-900 dark:text-white pt-2">
            {t("forb_title")}
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
            {t("forb_desc")}
          </p>
        </div>

        {user && (
          <div className="p-3 bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-xl text-xs space-y-1">
            <div className="text-slate-500 dark:text-slate-400">
              {t("forb_current_user")}:{" "}
              <strong className="text-slate-900 dark:text-white">
                {user.full_name || user.username}
              </strong>
            </div>
            <div className="flex items-center justify-center gap-1.5 pt-0.5">
              <span className="text-slate-500 dark:text-slate-400">
                {t("forb_role_label")}:
              </span>
              <Badge
                variant="outline"
                className="text-[10px] uppercase font-bold text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/60 border-indigo-200 dark:border-indigo-800"
              >
                {user.role}
              </Badge>
            </div>
          </div>
        )}

        <div className="flex flex-col sm:flex-row gap-2.5 pt-2">
          <Link href="/dashboard" className="flex-1">
            <Button className="w-full bg-slate-900 hover:bg-slate-800 dark:bg-blue-600 dark:hover:bg-blue-700 text-white text-xs h-10 shadow-sm font-bold">
              <HomeIcon className="size-4 mr-1.5" /> {t("forb_btn_home")}
            </Button>
          </Link>
          <Link href="/login" className="flex-1">
            <Button
              variant="outline"
              className="w-full text-xs h-10 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 font-bold"
            >
              <LogInIcon className="size-4 mr-1.5" /> {t("forb_btn_other_acc")}
            </Button>
          </Link>
        </div>
      </Card>
    </div>
  );
}