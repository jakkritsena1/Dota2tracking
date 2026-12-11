import type { Metadata, Viewport } from "next";
import { SpeedInsights } from "@vercel/speed-insights/next";
import { Inter, Noto_Sans_Thai } from "next/font/google";
import "./globals.css";
import AppShell, { type Profile } from "@/components/layout/AppShell";
import { getServerSupabaseForUser } from "@/lib/supabase/server-user";

// Self-hosted by next/font at build time: no render-blocking request to
// Google Fonts on page load.
const inter = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
  variable: "--font-inter",
  display: "swap",
});
const notoSansThai = Noto_Sans_Thai({
  subsets: ["thai"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-noto-thai",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Dota 2 Dashboard",
    template: "%s | Dota 2 Dashboard",
  },
  description: "Personal Dota 2 statistics and coaching dashboard",
  robots: "noindex, nofollow", // personal dashboard — don't index
  openGraph: {
    type: "website",
    siteName: "Dota 2 Dashboard",
    title: "Dota 2 Dashboard",
    description: "เข้าสู่ระบบด้วย Steam เพื่อดูสถิติ Dota 2 ของคุณ",
  },
};

export const viewport: Viewport = {
  themeColor: "#000000",
  width: "device-width",
  initialScale: 1,
};

export default async function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const supabase = getServerSupabaseForUser();
  const { data: { user } } = await supabase.auth.getUser();

  let profile: Profile | null = null;
  if (user) {
    const { data } = await supabase
      .from("profiles")
      .select("persona_name, avatar_url, season_rank, season_leaderboard_rank")
      .eq("user_id", user.id)
      .single();
    profile = data;
  }

  return (
    <html lang="th" suppressHydrationWarning className={`${inter.variable} ${notoSansThai.variable}`}>
      <body>
        <AppShell profile={profile}>{children}</AppShell>
        <SpeedInsights />
      </body>
    </html>
  );
}
