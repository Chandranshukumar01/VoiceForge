import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { LoadingExperience } from "./components/loading-experience";
import { EasterEggs } from "./components/easter-eggs";
import { MetricsDashboard } from "./components/metrics-dashboard";
import { LiveActivity } from "./components/live-activity";
import { InteractiveCursor } from "./components/interactive-cursor";
import { ConfettiContainer } from "./components/confetti-celebration";
import { ScrollProgress } from "./components/scroll-progress";
import { DarkModeToggle } from "./components/dark-mode-toggle";

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "VoiceForge | Universal AI Communication Platform (WebLLM + WebGPU 2026)",
  description: "Enterprise-grade Speech-to-Text, Text-to-Speech, and Multimodal Emotion Recognition with in-browser LLM via WebLLM. 209 tests passing. 60x GPU acceleration. 100% open source.",
  keywords: ["AI voice", "speech-to-text", "text-to-speech", "WebLLM", "WebGPU", "Llama 3.2", "emotion recognition", "open source", "fastapi", "nextjs", "pytorch", "whisper", "ollama", "View Transitions"],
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
    title: "VoiceForge - Universal Communication Platform with WebLLM",
    description: "3-tier AI platform with in-browser LLM: STT, TTS, Emotion AI, Voice Agent, Sign Language. 209 tests passing. 60x GPU acceleration.",
  },
  twitter: {
    card: "summary_large_image",
    title: "VoiceForge AI Platform with WebLLM",
    description: "209 tests passing. 60x GPU acceleration. 100% open source. Runs Llama 3.2 in browser.",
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
    <html lang="en">
      <body
        className={`${inter.variable} antialiased bg-slate-950 text-white`}
      >
        <LoadingExperience>
          <InteractiveCursor />
          <ConfettiContainer />
          <ScrollProgress />
          <DarkModeToggle />
          {children}
          <EasterEggs />
          <MetricsDashboard />
          <LiveActivity />
        </LoadingExperience>
      </body>
    </html>
  );
}
