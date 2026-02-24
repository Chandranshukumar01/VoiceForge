import { Metadata } from "next";

export const metadata: Metadata = {
    title: "Documentation — VoiceForge",
    description:
        "VoiceForge documentation: Getting Started, Architecture, API Reference, and Deployment guides.",
};

export default function DocsLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <div className="min-h-screen bg-slate-950 text-slate-200">
            <div className="max-w-7xl mx-auto flex">
                {/* Sidebar */}
                <aside className="hidden lg:block w-64 shrink-0 border-r border-slate-800 p-6 sticky top-0 h-screen overflow-y-auto">
                    <a
                        href="/"
                        className="text-lg font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent mb-8 block"
                    >
                        VoiceForge
                    </a>
                    <nav className="space-y-1">
                        {[
                            { href: "/docs", label: "Overview" },
                            { href: "/docs#getting-started", label: "Getting Started" },
                            { href: "/docs#architecture", label: "Architecture" },
                            { href: "/docs#api", label: "API Reference" },
                            { href: "/docs#deployment", label: "Deployment" },
                            { href: "/docs#browser-ml", label: "Browser ML" },
                            { href: "/docs#privacy", label: "Privacy & Security" },
                        ].map((item) => (
                            <a
                                key={item.href}
                                href={item.href}
                                className="block px-3 py-2 rounded-lg text-sm text-slate-400 hover:text-white hover:bg-slate-800/50 transition-colors"
                            >
                                {item.label}
                            </a>
                        ))}
                    </nav>
                </aside>

                {/* Main content */}
                <main className="flex-1 min-w-0 p-6 lg:p-12">{children}</main>
            </div>
        </div>
    );
}
