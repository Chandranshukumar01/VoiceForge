import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Voice Demo | VoiceForge",
  description:
    "Try the VoiceForge AI voice demo: speech-to-text, emotion recognition, and real-time processing. 209 tests passing.",
  alternates: {
    canonical: "https://voiceforge.vercel.app/demo",
  },
};

export default function DemoLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return children;
}
