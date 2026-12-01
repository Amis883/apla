"use client";
import { useEffect } from "react";

export function Logo({ muted = false }) {
  return (
    <a href="/" className={`inline-flex items-center gap-2.5 font-serif text-xl tracking-tight transition-opacity hover:opacity-80 ${muted ? "text-ink-2" : "text-ink"}`}>
      <span className="size-2 rounded-full bg-moss" aria-hidden />
      apla
    </a>
  );
}

export function Button({ variant = "dark", className = "", ...props }) {
  const styles = {
    dark: "bg-ink text-white shadow-sm hover:bg-ink/90 active:scale-[0.98]",
    outline: "border border-stone-300 bg-white text-ink hover:border-stone-400 hover:bg-stone-50 active:scale-[0.98]",
    ghost: "text-ink/70 hover:bg-stone-100 hover:text-ink",
    danger: "text-danger hover:bg-red-50",
  };
  return (
    <button
      className={`inline-flex h-10 shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-lg px-5 text-sm font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-moss/40 focus-visible:ring-offset-2 focus-visible:ring-offset-paper disabled:pointer-events-none disabled:opacity-50 ${styles[variant]} ${className}`}
      {...props}
    />
  );
}

export function Spinner({ className = "size-4" }) {
  return <span className={`spin inline-block rounded-full border-2 border-current border-t-transparent ${className}`} aria-hidden />;
}

export function Modal({ open, onClose, title, subtitle, children, wide = false }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e) => e.key === "Escape" && onClose?.();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-ink/30 p-3 backdrop-blur-sm sm:items-center" onMouseDown={(e) => e.target === e.currentTarget && onClose?.()}>
      <div role="dialog" aria-modal="true" aria-label={title}
        className={`rise max-h-[90vh] w-full overflow-y-auto rounded-2xl border border-line bg-white p-6 shadow-xl ${wide ? "max-w-lg" : "max-w-md"}`}>
        <h3 className="font-serif text-2xl tracking-tight">{title}</h3>
        {subtitle && <p className="mt-1 text-sm text-ink-2">{subtitle}</p>}
        <div className="mt-5">{children}</div>
      </div>
    </div>
  );
}

export function Field({ label, children }) {
  return (
    <label className="mb-4 block">
      <span className="mb-1.5 block text-xs font-medium uppercase tracking-wider text-ink-3">{label}</span>
      {children}
    </label>
  );
}

export const inputCls =
  "w-full rounded-lg border border-line bg-paper/60 px-3 py-2.5 text-sm text-ink outline-none transition placeholder:text-ink-3 focus:border-ink-2 focus:bg-white";

export function Toast({ toast }) {
  if (!toast) return null;
  return (
    <div className="fixed inset-x-0 bottom-[max(1rem,env(safe-area-inset-bottom))] z-[60] flex justify-center px-4" role="status">
      <div className={`rise max-w-md rounded-xl border bg-white px-4 py-3 text-sm shadow-lg ${toast.err ? "border-danger/40 text-danger" : "border-line text-ink"}`}>
        {toast.msg}
      </div>
    </div>
  );
}
