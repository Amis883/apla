import { readFileSync } from "node:fs";
import { join } from "node:path";

// Server component: reads content/<name>.html at build time (static export).
export default function LegalPage({ name }) {
  const html = readFileSync(join(process.cwd(), "content", `${name}.html`), "utf8");
  return (
    <main className="mx-auto max-w-2xl px-5 py-10">
      <a href="/" className="mb-10 inline-flex items-center gap-2 font-serif text-xl text-ink">
        <span className="size-2 rounded-full bg-moss" />apla
      </a>
      <div className="legal" dangerouslySetInnerHTML={{ __html: html }} />
      <p className="mt-12 text-sm text-ink-3">
        <a className="underline" href="/impressum.html">Impressum</a> · <a className="underline" href="/privacy.html">Privacy</a> ·{" "}
        <a className="underline" href="/terms.html">Terms</a>
      </p>
    </main>
  );
}
