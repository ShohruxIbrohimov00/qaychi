import type { NextConfig } from "next";

// `npm run build:out` — serverga qo'yish uchun statik `out/` papkasi (nginx/IIS to'g'ridan-to'g'ri beradi).
// `npm run dev` / `npm run build` — oddiy Next server (dev uchun /api backendga rewrites orqali boradi).
const isStaticExport = process.env.npm_lifecycle_event === "build:out";

const nextConfig: NextConfig = {
  ...(isStaticExport ? { output: "export" as const } : {}),
  trailingSlash: true,
  skipTrailingSlashRedirect: true, // <-- POST /api/auth/login oxiriga "/" qo'shib yubormasligi uchun SHART!
  images: { unoptimized: true },

  // Statik eksportda headers/rewrites ishlamaydi — ularni veb-server (nginx/IIS) beradi.
  ...(isStaticExport
    ? {}
    : {
        // Brauzer darajasidagi himoya: sahifani begona saytga iframe qilib bo'lmaydi (clickjacking),
        // MIME-sniffing o'chiriladi, kamera/mikrofon/geolokatsiyaga ruxsat yo'q.
        async headers() {
          return [
            {
              source: "/:path*",
              headers: [
                { key: "X-Frame-Options", value: "SAMEORIGIN" },
                { key: "X-Content-Type-Options", value: "nosniff" },
                { key: "Referrer-Policy", value: "same-origin" },
                { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
              ],
            },
          ];
        },
        async rewrites() {
          return [
            {
              source: "/api/:path*",
              // Lokal dev'da 8000 band bo'lsa: BACKEND_URL=http://127.0.0.1:8010
              destination: `${process.env.BACKEND_URL || "http://127.0.0.1:8000"}/api/:path*`,
            },
          ];
        },
      }),
};

export default nextConfig;
