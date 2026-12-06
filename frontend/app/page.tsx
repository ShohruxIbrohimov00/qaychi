import { redirect } from "next/navigation";

export default function Home() {
  // Foydalanuvchini darhol yo'naltirish
  redirect("/monitoring");

  // Redirect amalga oshguncha juda qisqa vaqt ko'rinadigan qism
  return (
    <div className="flex items-center justify-center min-h-screen bg-slate-50 font-sans">
      <div className="flex flex-col items-center gap-4">
        {/* Spinner - aylana yuklanish belgisi */}
        <div className="w-10 h-10 border-4 border-blue-600/20 border-t-blue-600 rounded-full animate-spin" />
        
        <div className="flex flex-col items-center">
          <h1 className="text-slate-900 font-bold text-lg tracking-tight">
            UAT <span className="text-blue-600">Monitoring</span>
          </h1>
          <p className="text-slate-400 text-sm animate-pulse">
            Tizimga kirilmoqda...
          </p>
        </div>
      </div>
    </div>
  );
}