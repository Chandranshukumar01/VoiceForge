/**
 * Theme script component
 * Uses inline scripts with CSP 'strict-dynamic' support
 * Nonce is handled by proxy.ts CSP header
 * Scripts work because 'strict-dynamic' allows scripts loaded by the page
 */

export function ThemeScript({ nonce }: { nonce?: string }) {
  return (
    <>
      {/* Set theme before paint to avoid flash and hydration mismatch */}
      <script
        nonce={nonce}
        dangerouslySetInnerHTML={{
          __html: `(function(){var t=typeof document!=='undefined'&&document.documentElement;if(!t)return;var s=typeof localStorage!=='undefined'?localStorage.getItem('theme'):null;var d=typeof window!=='undefined'&&window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches;var dark=s===null?d:s==='dark';t.classList.add(dark?'dark':'light');t.classList.remove(dark?'light':'dark');})();`,
        }}
      />
      <script
        nonce={nonce}
        type="speculationrules"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            prerender: [
              {
                source: "document",
                where: {
                  href_matches: "/*",
                },
                eagerness: "moderate",
              },
            ],
          }),
        }}
      />
    </>
  );
}
