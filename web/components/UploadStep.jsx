"use client";
import { useRef, useState } from "react";
import { Check, FileText, Pencil, Plus, Upload, X } from "lucide-react";
import { Button, Spinner } from "./ui";
import { CardFooter } from "./StepCard";

const ACCEPT = ".pdf,.docx,.txt,.md,.png,.jpg,.jpeg,.webp";
const BUILD_STEPS = ["Reading your documents", "Merging duplicates", "Mapping your experience", "Finding your strongest work", "Building your profile"];

/** Step 1: upload everything, then the AI builds the profile. */
export default function UploadStep({ loggedIn, requireLogin, api, hasProfile, onBuilt, onCancel, notify, maxMb = 4, aiEnabled = true, demoOnly = false, onDemo }) {
  const [files, setFiles] = useState([]);
  const [drag, setDrag] = useState(false);
  const [phase, setPhase] = useState("pick"); // pick | uploading | building
  const [progress, setProgress] = useState("");
  const [buildIdx, setBuildIdx] = useState(0);
  const input = useRef(null);

  function addFiles(list) {
    const arr = [...list];
    const limit = maxMb * 1024 * 1024;
    const tooBig = arr.filter((f) => f.size > limit);
    if (tooBig.length) notify(`${tooBig.map((f) => f.name).join(", ")} is larger than ${maxMb} MB.`, true);
    setFiles((cur) => {
      const seen = new Set(cur.map((f) => `${f.name}:${f.size}`));   // the same file twice adds nothing
      return [...cur, ...arr.filter((f) => f.size <= limit && !seen.has(`${f.name}:${f.size}`) && seen.add(`${f.name}:${f.size}`))];
    });
  }

  async function build() {
    if (!loggedIn) return requireLogin(() => {});
    try {
      setPhase("uploading");
      for (let i = 0; i < files.length; i++) {
        setProgress(`Uploading ${i + 1} of ${files.length}…`);
        const fd = new FormData();
        fd.append("files", files[i]);              // one file per request: hosts cap the request size
        await api("/documents", { method: "POST", body: fd });
      }
      setPhase("building"); setBuildIdx(0);
      const timer = setInterval(() => setBuildIdx((i) => Math.min(i + 1, BUILD_STEPS.length - 1)), 2500);
      try {
        const j = await api("/profile/build", { method: "POST" });
        setFiles([]);
        onBuilt(j.profile, j.source_count);
      } finally { clearInterval(timer); }
    } catch (e) {
      notify(e.message, true);
    } finally { setPhase("pick"); }
  }

  if (phase !== "pick") {
    return (
      <div className="flex flex-col items-center py-10 text-center">
        <Spinner className="size-8 border-[3px] text-moss" />
        <p className="mt-6 font-serif text-xl">{phase === "uploading" ? "Uploading your files" : "Building your career profile"}</p>
        {phase === "uploading" ? <p className="mt-2 text-sm text-ink-2">{progress}</p> : (
          <ul className="mt-5 space-y-2 text-left">
            {BUILD_STEPS.map((s, i) => (
              <li key={s} className={`flex items-center gap-3 text-sm ${i <= buildIdx ? "text-ink" : "text-ink-3"}`}>
                {i < buildIdx ? <Check className="size-4 text-moss" /> : i === buildIdx ? <Spinner className="size-3.5 text-moss" /> : <span className="size-3.5 rounded-full border border-line" />}
                {s}
              </li>
            ))}
          </ul>
        )}
      </div>
    );
  }

  if (demoOnly) {
    return (
      <div data-testid="portfolio-note">
        <p className="mb-5 text-sm leading-relaxed text-ink-2">
          This public version is a portfolio demo, so accounts and uploads are switched off and no personal data is collected.
          Walk through the full flow with a sample person and a sample job: the AI-built profile, the job analysis, and the
          tailored resume and cover letter as DOCX, PDF and LaTeX.
        </p>
        <button type="button" onClick={onDemo}
          className="flex w-full flex-col items-center justify-center rounded-xl border border-dashed border-line bg-sand px-6 py-12 text-center transition-colors hover:border-moss-line hover:bg-sand/80">
          <span className="mb-4 flex size-10 items-center justify-center rounded-full bg-white text-ink/60 shadow-sm"><Upload className="size-5" strokeWidth={1.5} aria-hidden /></span>
          <span className="text-sm font-medium">Start the demo with sample data</span>
          <span className="mt-1.5 text-xs text-ink-2">No sign-up · about one minute</span>
        </button>
        <CardFooter hint="Source code and architecture notes are on GitHub." onPrimary={onDemo} primaryLabel="Try the demo" primaryTestId="start-demo" />
      </div>
    );
  }

  return (
    <div>
      {!aiEnabled && (
        <div className="mb-5 rounded-xl border border-moss-line/60 bg-moss-soft px-4 py-3 text-sm text-ink" data-testid="ai-paused">
          Live AI is paused during the beta, so new profiles can&apos;t be built yet.{" "}
          <button onClick={onDemo} className="font-medium underline underline-offset-4">Try the full flow with sample data →</button>
        </div>
      )}
      <p className="mb-5 text-sm leading-relaxed text-ink-2">
        Upload your existing CV, a LinkedIn export, certificates, or even a plain text summary. We read your full background, not just keywords.
      </p>
      <input ref={input} type="file" multiple accept={ACCEPT} className="sr-only" data-testid="file-input" aria-label="Upload your career documents"
        onChange={(e) => { addFiles(e.target.files); e.target.value = ""; }} />
      <button
        type="button"
        onClick={() => (loggedIn ? input.current?.click() : requireLogin(() => input.current?.click()))}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); if (!loggedIn) return requireLogin(() => {}); addFiles(e.dataTransfer.files); }}
        className={`flex w-full flex-col items-center justify-center rounded-xl border border-dashed px-6 py-12 text-center transition-colors ${
          drag ? "border-moss bg-moss-soft/50" : files.length ? "border-moss/40 bg-sand" : "border-line bg-sand hover:border-moss-line hover:bg-sand/80"}`}
      >
        <span className="mb-4 flex size-10 items-center justify-center rounded-full bg-white text-ink/60 shadow-sm">
          <Upload className="size-5" strokeWidth={1.5} aria-hidden />
        </span>
        <span className="text-sm font-medium">Drop your CV or resume here</span>
        <span className="mt-1.5 text-xs text-ink-2">or click to browse · PDF, DOCX, TXT, images · max {maxMb} MB each</span>
      </button>

      {files.length > 0 && (
        <ul className="mt-4 space-y-1.5">
          {files.map((f, i) => (
            <li key={i} className="flex items-center gap-3 rounded-lg border border-line bg-white px-3 py-2 text-sm">
              <FileText className="size-4 shrink-0 text-ink-3" aria-hidden />
              <span className="min-w-0 flex-1 truncate">{f.name}</span>
              <span className="text-xs text-ink-3">{Math.max(1, Math.round(f.size / 1024))} KB</span>
              <button className="text-ink-3 hover:text-danger" aria-label={`Remove ${f.name}`} onClick={() => setFiles((cur) => cur.filter((_, j) => j !== i))}>
                <X className="size-4" />
              </button>
            </li>
          ))}
        </ul>
      )}

      <CardFooter
        hint="Only facts from your documents are used. Delete everything anytime."
        onBack={hasProfile ? onCancel : undefined}
        onPrimary={build} primaryDisabled={!files.length || !aiEnabled} primaryTestId="build"
        primaryLabel={hasProfile ? "Rebuild profile" : "Continue"}
      />
    </div>
  );
}

function Tags({ items }) {
  const list = items?.length ? items : ["—"];
  return (
    <ul className="flex flex-wrap gap-1.5">
      {list.map((t, i) => <li key={i} className="rounded-full border border-line bg-white px-3 py-1 text-xs text-ink-2">{t}</li>)}
    </ul>
  );
}

/** Step 2: what the AI understood. Users can fix it before any resume is written. */
export function SnapshotStep({ profile, sourceCount, onEdit, onAddFiles, onContinue, demo = false }) {
  const p = profile || {};
  return (
    <div>
      <div className="flex flex-wrap items-center gap-4 rounded-xl border border-line bg-sand/50 px-5 py-4">
        <div className="flex size-11 items-center justify-center rounded-full bg-moss-soft font-serif text-lg text-moss">
          {(p.name || "?").trim().charAt(0).toUpperCase()}
        </div>
        <div className="min-w-0 flex-1">
          <p className="font-serif text-lg" data-testid="snap-name">{p.name || "Your career profile"}</p>
          <p className="truncate text-sm text-moss">{[p.headline || p.profession, p.seniority].filter(Boolean).join(" · ")}</p>
        </div>
        {!demo && <div className="flex w-full gap-2 sm:w-auto">
          <Button variant="outline" className="!h-9 flex-1 !px-3 sm:flex-none" onClick={onAddFiles}><Plus className="size-4" /> Add files</Button>
          <Button variant="outline" className="!h-9 flex-1 !px-3 sm:flex-none" onClick={onEdit}><Pencil className="size-3.5" /> Edit</Button>
        </div>}
      </div>
      <div className="mt-5 grid gap-5 sm:grid-cols-2">
        {[["Skills", (p.skills || []).slice(0, 14)],
          ["Experience", (p.experience || []).slice(0, 4).map((e) => `${e.role || ""} · ${e.company || ""}`)],
          ["Achievements", (p.achievements || []).slice(0, 4)],
          ["Your voice", p.voice?.tone]].map(([h, items]) => (
          <div key={h}>
            <p className="mb-2 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-2">{h}</p>
            <Tags items={items} />
          </div>
        ))}
      </div>
      <CardFooter
        hint={demo ? "In the real app you can edit this before any resume is written." : `Built from ${sourceCount} file${sourceCount === 1 ? "" : "s"}. Fix anything that looks off.`}
        onPrimary={onContinue} primaryLabel="Looks right" primaryTestId="snap-continue"
      />
    </div>
  );
}
