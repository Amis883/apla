"use client";
import { Button, Logo } from "./ui";

export function Nav({ me, paymentsEnabled, onAccount, demoOnly = false }) {
  return (
    <header className="sticky top-0 z-40 w-full border-b border-stone-200/60 bg-paper/80 backdrop-blur-md">
      <nav className="mx-auto flex h-16 max-w-5xl items-center justify-between px-5 sm:px-8" aria-label="Main navigation">
        <Logo />
        <div className="flex items-center gap-6 sm:gap-8">
          <a href="#how" className="hidden text-sm text-ink/70 transition-colors hover:text-ink sm:block">How it works</a>
          {paymentsEnabled && <a href="#pricing" className="hidden text-sm text-ink/70 transition-colors hover:text-ink sm:block">Pricing</a>}
          {demoOnly
            ? <a href="https://github.com/Amis883/apla" className="text-sm text-ink/70 transition-colors hover:text-ink" data-testid="nav-github">GitHub</a>
            : <Button className="!h-9 !px-4" onClick={onAccount} data-testid="nav-account">{me ? "Account" : "Sign in"}</Button>}
        </div>
      </nav>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="mt-24 border-t border-line">
      <div className="mx-auto flex max-w-5xl flex-col items-center justify-between gap-4 px-5 py-8 sm:flex-row">
        <Logo muted />
        <div className="flex flex-wrap justify-center gap-6 text-sm text-ink-3">
          <a className="hover:text-ink" href="/impressum.html">Impressum</a>
          <a className="hover:text-ink" href="/privacy.html">Privacy</a>
          <a className="hover:text-ink" href="/terms.html">Terms</a>
          <a className="hover:text-ink" href="/impressum.html#contact">Contact</a>
        </div>
      </div>
    </footer>
  );
}

// Shown only when PAYMENTS_ENABLED=true on the server. Edit prices here when you launch paid plans
// (they must match the prices you create in Stripe).
const PLANS = [
  { id: "free", name: "Free", price: "€0", note: "no card required",
    features: [["3 applications", true], ["Resume tailoring", true], ["PDF export", true], ["DOCX & LaTeX", false], ["Cover letter", false]] },
  { id: "pro", name: "Pro", price: "€19", per: "/ mo", note: "cancel any time", popular: true,
    features: [["Unlimited applications", true], ["Resume tailoring", true], ["PDF, DOCX & LaTeX", true], ["Cover letter", true], ["Country-specific formats", true]] },
];

export function Pricing({ onChoose }) {
  return (
    <section id="pricing" className="mx-auto mt-24 max-w-2xl border-t border-line px-5 pt-16">
      <p className="text-xs font-medium uppercase tracking-[.18em] text-ink-3">Pricing</p>
      <h2 className="mt-2 font-serif text-3xl tracking-tight">Honest, simple pricing</h2>
      <p className="mt-1 text-sm text-ink-2">Pay when it matters. No annual lock-in.</p>
      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        {PLANS.map((p) => (
          <div key={p.id} className={`relative rounded-3xl border bg-white p-6 ${p.popular ? "border-ink" : "border-line"}`}>
            {p.popular && <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 rounded bg-ink px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-white">Most popular</span>}
            <p className="text-xs font-medium uppercase tracking-[.18em] text-ink-3">{p.name}</p>
            <p className="mt-3 font-serif text-4xl">{p.price}{p.per && <span className="ml-1 font-sans text-sm text-ink-3">{p.per}</span>}</p>
            <p className="text-xs text-ink-3">{p.note}</p>
            <ul className="mt-5 space-y-2 text-sm">
              {p.features.map(([f, on]) => (
                <li key={f} className={`flex items-center gap-2 ${on ? "text-ink" : "text-ink-3"}`}>
                  <span className={`size-3.5 rounded-full border ${on ? "border-moss bg-moss-soft" : "border-line"}`} />{f}
                </li>
              ))}
            </ul>
            <Button variant={p.popular ? "dark" : "outline"} className="mt-6 w-full" onClick={() => onChoose(p.id)}>
              {p.id === "free" ? "Start for free" : `Get ${p.name}`}
            </Button>
          </div>
        ))}
      </div>
    </section>
  );
}
