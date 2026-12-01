"use client";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { Button, Spinner } from "./ui";

/** Card for the step that is currently open (one at a time, like the original design). */
export default function StepCard({ n, title, subtitle, children }) {
  return (
    <article className="overflow-hidden rounded-2xl border border-line bg-white shadow-sm">
      <header className="border-b border-line/70 px-6 py-5 sm:px-8 sm:py-6">
        <div className="flex items-start gap-4">
          <span className="flex size-8 shrink-0 items-center justify-center rounded-full border border-line bg-paper text-sm font-medium" aria-hidden>
            {n}
          </span>
          <div>
            <h2 className="font-serif text-xl tracking-tight sm:text-2xl">{title}</h2>
            <p className="mt-0.5 text-sm text-ink-2">{subtitle}</p>
          </div>
        </div>
      </header>
      <div className="px-6 py-5 sm:px-8 sm:py-6">{children}</div>
    </article>
  );
}

/** Footer row inside a card: hint on the left, Back / primary button on the right. */
export function CardFooter({ hint, onBack, onPrimary, primaryLabel, primaryDisabled, loading, arrow = true, primaryTestId }) {
  return (
    <div className="-mx-6 -mb-5 mt-6 flex flex-col gap-4 border-t border-line/70 px-6 py-4 sm:-mx-8 sm:-mb-6 sm:flex-row sm:items-center sm:justify-between sm:px-8">
      {hint ? <p className="text-xs text-ink-2">{hint}</p> : <span className="hidden sm:block" />}
      <div className="flex w-full flex-col gap-3 sm:w-auto sm:flex-row sm:items-center">
        {onBack && (
          <Button variant="ghost" onClick={onBack} disabled={loading} className="w-full sm:w-auto">
            <ArrowLeft className="size-4" aria-hidden /> Back
          </Button>
        )}
        {onPrimary && (
          <Button variant="outline" onClick={onPrimary} disabled={primaryDisabled || loading} className="w-full sm:w-auto" data-testid={primaryTestId}>
            {loading && <Spinner />}
            {primaryLabel}
            {!loading && arrow && <ArrowRight className="size-4" aria-hidden />}
          </Button>
        )}
      </div>
    </div>
  );
}

/** Progress dots under the hero: the active step is a wide pill. */
export function StepProgress({ current, total, canAccess, onPick }) {
  return (
    <div className="mt-8 flex items-center justify-center gap-2" role="tablist" aria-label="Application steps">
      {Array.from({ length: total }, (_, i) => {
        const active = i === current;
        const done = i < current;
        return (
          <button key={i} type="button" role="tab" aria-selected={active} aria-label={`Step ${i + 1}`}
            disabled={!canAccess(i)} onClick={() => onPick(i)} data-testid={`dot-${i}`}
            className={`rounded-full transition-all duration-300 ease-out focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-moss/40 focus-visible:ring-offset-2 focus-visible:ring-offset-paper disabled:cursor-not-allowed ${
              active ? "h-1.5 w-6 bg-moss" : done ? "size-1.5 cursor-pointer bg-moss/50 hover:opacity-80" : "size-1.5 bg-stone-300"}`} />
        );
      })}
    </div>
  );
}
