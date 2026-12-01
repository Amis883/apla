"use client";
import { useMemo, useRef, useState } from "react";
import { Paperclip, X } from "lucide-react";
import { Button } from "./ui";
import { CardFooter } from "./StepCard";

// Quick hint while typing; the AI makes the real decision when generating.
const HINTS = [
  { k: ["berlin", "münchen", "munich", "hamburg", "germany", "gmbh", "deutschland"], t: "Germany" },
  { k: ["vienna", "wien", "austria", "österreich"], t: "Austria" },
  { k: ["zurich", "zürich", "geneva", "switzerland", "schweiz"], t: "Switzerland" },
  { k: ["london", "united kingdom", "£", " ltd"], t: "the UK" },
  { k: ["new york", "san francisco", "california", "united states", " inc."], t: "the USA" },
  { k: ["dubai", "abu dhabi", "uae", "riyadh"], t: "UAE / Gulf" },
  { k: ["paris", "france"], t: "France" },
  { k: ["amsterdam", "netherlands"], t: "the Netherlands" },
  { k: ["toronto", "vancouver", "canada"], t: "Canada" },
  { k: ["sydney", "melbourne", "australia"], t: "Australia" },
];

export default function JobStep({ onGenerate, busy, onBack, initialText = "", aiEnabled = true }) {
  const [text, setText] = useState(initialText);
  const [file, setFile] = useState(null);
  const input = useRef(null);
  const hint = useMemo(() => {
    const v = text.toLowerCase();
    return HINTS.find((h) => h.k.some((k) => v.includes(k)))?.t;
  }, [text]);
  const ready = file || text.trim().length >= 20;

  return (
    <div>
      {!aiEnabled && (
        <p className="mb-5 rounded-xl border border-moss-line/60 bg-moss-soft px-4 py-3 text-sm">Live AI is paused during the beta, so new resumes can&apos;t be generated right now.</p>
      )}
      <p className="mb-5 text-sm leading-relaxed text-ink-2">
        Share the position you&apos;re applying for. We&apos;ll analyze the requirements, detect the employer&apos;s country and align your resume and cover letter to match.
      </p>
      <label htmlFor="job-description" className="sr-only">Job description</label>
      <textarea
        id="job-description" value={text} onChange={(e) => setText(e.target.value)} rows={8} data-testid="job-text"
        placeholder="Paste the full job description here…"
        className="w-full resize-y rounded-xl border border-stone-200 bg-sand px-4 py-3 text-sm leading-relaxed text-ink transition-colors placeholder:text-ink-2/70 focus:border-moss-line focus:outline-none focus:ring-2 focus:ring-moss/20"
      />
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <Button variant="ghost" className="!h-9 !px-3" onClick={() => input.current?.click()}>
          <Paperclip className="size-4" /> {file ? "Change file" : "Or upload a screenshot / file"}
        </Button>
        {file && (
          <span className="flex items-center gap-2 text-sm text-ink-2">
            {file.name}
            <button className="text-ink-3 hover:text-danger" aria-label="Remove file" onClick={() => setFile(null)}><X className="size-4" /></button>
          </span>
        )}
        <input ref={input} type="file" accept=".pdf,.docx,.txt,.png,.jpg,.jpeg,.webp" className="sr-only"
          onChange={(e) => { setFile(e.target.files[0] || null); e.target.value = ""; }} />
      </div>
      <p className="mt-2 min-h-5 text-xs text-moss">{hint ? `Looks like ${hint}. We'll confirm the employer's country when generating.` : ""}</p>
      <CardFooter
        hint="Anything the job asks for that isn't in your profile is listed as a gap, never invented."
        onBack={onBack} onPrimary={() => onGenerate({ text, file })}
        primaryLabel={busy ? "Writing your materials…" : "Generate"} primaryDisabled={!ready || !aiEnabled} loading={busy} primaryTestId="generate"
      />
    </div>
  );
}
