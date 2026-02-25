import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { LoadingExperience } from "./components/loading-experience";
import { EasterEggs } from "./components/easter-eggs";
import { ClientOverlays } from "./components/client-overlays";
import { InteractiveCursor } from "./components/interactive-cursor";
import { ConfettiContainer } from "./components/confetti-celebration";
import { ScrollProgress } from "./components/scroll-progress";
import { DarkModeToggle } from "./components/dark-mode-toggle";
import { WebNNAccelerator } from "./components/webnn-accelerator";
import { ThemeScript } from "./components/theme-script";
import { SkipLink } from "./components/skip-link";
import { JsonLd } from "./components/json-ld";
import { TransparencyProvider } from "./components/TransparencyNotifications";

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "VoiceForge | Universal AI Communication Platform (WebGPU + Voice AI 2026)",
  description: "Enterprise-grade Speech-to-Text, Text-to-Speech, and Multimodal Emotion Recognition with Hugging Face Space deployment. 209 tests passing. 60x GPU acceleration. 100% open source.",
  keywords: ["AI voice", "speech-to-text", "text-to-speech", "WebGPU", "Hugging Face", "emotion recognition", "open source", "fastapi", "nextjs", "pytorch", "whisper", "View Transitions"],
  authors: [{ name: "VoiceForge Team", url: "https://github.com/Chandranshukumar01" }],
  creator: "VoiceForge",
  publisher: "VoiceForge",
  other: {
    'view-transition': 'same-origin',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://voiceforge.vercel.app",
    siteName: "VoiceForge",
    title: "VoiceForge - Universal Communication Platform",
    description: "3-tier AI platform: STT, TTS, Emotion AI, Voice Agent, Sign Language. 209 tests passing. 60x GPU acceleration.",
    images: [
      {
        url: "https://voiceforge.vercel.app/og-image.png",
        width: 1200,
        height: 630,
        alt: "VoiceForge - Universal AI Communication Platform",
        type: "image/png",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "VoiceForge AI Platform",
    description: "209 tests passing. 60x GPU acceleration. 100% open source.",
    creator: "@voiceforge",
  },
  alternates: {
    canonical: "https://voiceforge.vercel.app",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0f172a" },
  ],
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning className="dark">
      <head>
        <ThemeScript />
        <JsonLd />
      </head>
      <body
        className={`${inter.variable} antialiased bg-slate-950 dark:bg-slate-950 bg-white text-white dark:text-white text-gray-900`}
      >
        <SkipLink />
        <LoadingExperience>
          <TransparencyProvider>
            <WebNNAccelerator />
            <InteractiveCursor />
            <ConfettiContainer />
            <ScrollProgress />
            <DarkModeToggle />
            {children}
            <EasterEggs />
            <ClientOverlays />
          </TransparencyProvider>
        </LoadingExperience>
      </body>
    </html>
  );
}
