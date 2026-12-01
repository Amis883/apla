"use client";
import { Download } from "lucide-react";
import { CardFooter } from "./StepCard";

function DownloadRow({ label, kind, onDownload, formats }) {
  const names = { docx: ["DOCX", "Editable"], pdf: ["PDF", "Send-ready"], tex: ["LaTeX", "Precise"] };
  return (
    <div>
      <p className="mb-2 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-2">{label}</p>
      <div className="grid grid-cols-3 gap-2">
        {["docx", "pdf", "tex"].map((f) => (
          <button key={f} disabled={!formats.includes(f)} onClick={() => onDownload(f)} data-testid={`dl-${kind}-${f}`}
            className="rounded-xl border border-stone-300 bg-white px-2 py-3 text-center transition hover:border-stone-400 hover:bg-stone-50 disabled:opacity-40">
            <span className="flex items-center justify-center gap-1.5 text-sm font-medium"><Download className="size-3.5" aria-hidden />{names[f][0]}</span>
            <span className="block text-xs text-ink-3">{names[f][1]}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

export default function ResultStep({ gen, onDownload, onAnother, onBack }) {
  const r = gen.resume || {};
  const st = gen.standard || {};
  const cl = typeof r.cover_letter === "string" ? { body: r.cover_letter } : r.cover_letter;
  const c = r.contact || {};
  return (
    <div>
      <p className="mb-5 rounded-xl bg-moss-soft px-4 py-3 text-sm text-ink" data-testid="result-note">
        Tailored for {gen.job?.title || "this job"}{gen.job?.company ? ` at ${gen.job.company}` : ""} · {st.name} {st.doc_name} standard
        {st.photo === "optional" ? " · a photo is optional, add one yourself if you like" : ""}
      </p>

      <article className="rounded-xl border border-line bg-sand/50 p-5">
        <h3 className="font-serif text-2xl tracking-tight" data-testid="res-name">{r.name}</h3>
        <p className="text-sm text-moss">{r.headline}</p>
        <p className="mt-1 text-xs text-ink-3">{[c.email, c.phone, c.location].filter(Boolean).join(" · ")}</p>
        {r.summary && <section className="mt-5"><p className="mb-1 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-2">Profile</p><p className="text-sm leading-relaxed text-ink-2">{r.summary}</p></section>}
        {r.skills?.length > 0 && (
          <section className="mt-5"><p className="mb-2 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-2">Key skills</p>
            <div className="flex flex-wrap gap-1.5">{r.skills.map((s, i) => <span key={i} className="rounded-full border border-line bg-white px-3 py-1 text-xs text-ink-2">{s}</span>)}</div>
          </section>
        )}
        {(r.experience || []).slice(0, 3).map((e, i) => (
          <section key={i} className="mt-5">
            <p className="text-sm font-medium">{e.role} · {e.company} <span className="font-normal text-ink-3">{e.dates}</span></p>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-ink-2">{(e.bullets || []).map((b, j) => <li key={j}>{b}</li>)}</ul>
          </section>
        ))}
        <p className="mt-5 text-xs text-ink-3">Preview shows the top of your resume. Download the full document, and always read it once before sending.</p>
      </article>

      {cl && (
        <article className="mt-4 rounded-xl border border-line bg-sand/50 p-5">
          <p className="mb-3 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-2">Cover letter</p>
          {cl.subject && <p className="mb-3 text-sm font-medium">{cl.subject}</p>}
          <p className="whitespace-pre-wrap font-serif text-[15px] leading-relaxed text-ink">{[cl.salutation, cl.body, cl.closing].filter(Boolean).join("\n\n")}</p>
        </article>
      )}

      {r.gaps?.length > 0 && (
        <div className="mt-4 rounded-xl border border-line bg-white p-4 text-sm text-ink-2">
          <span className="font-medium text-ink">Not in your profile, so we didn't claim it:</span> {r.gaps.join(", ")}
        </div>
      )}

      <div className="mt-6 space-y-4">
        <DownloadRow label="Resume" kind="resume" formats={gen.formats || []} onDownload={(f) => onDownload(f, "resume")} />
        {cl && <DownloadRow label="Cover letter" kind="cover" formats={gen.formats || []} onDownload={(f) => onDownload(f, "cover")} />}
      </div>
      <CardFooter hint="Always read your documents once before sending." onBack={onBack}
        onPrimary={onAnother} primaryLabel="Apply to another job" />
    </div>
  );
}
