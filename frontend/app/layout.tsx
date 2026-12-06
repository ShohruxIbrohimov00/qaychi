import type { Metadata, Viewport } from "next";
import "./globals.css";
import AppLayout from "@/components/AppLayout";

// Inter variable font — lokal, internet kerak emas
import "@fontsource-variable/inter";

export const metadata: Metadata = {
  title: "MKB TO Jurnali",
  description: "UAT texnik xizmat boshqaruvi",
  applicationName: "MKB TXK Jurnali",
  // PWA: kompyuter/telefonga ilova sifatida o'rnatish
  manifest: "/manifest.webmanifest",
  appleWebApp: {
    capable: true,
    title: "TXK Jurnali",
    statusBarStyle: "black-translucent",
  },
  icons: {
    apple: [{ url: "/icons/apple-touch-icon.png", sizes: "180x180" }],
  },
  formatDetection: { telephone: false },
};

export const viewport: Viewport = {
  themeColor: "#0f172a",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="uz" suppressHydrationWarning>
      <body className="antialiased font-sans">
        <AppLayout>{children}</AppLayout>
      </body>
    </html>
  );
}
