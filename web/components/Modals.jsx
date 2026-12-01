"use client";
import { useEffect, useState } from "react";
import { Button, Field, Modal, inputCls } from "./ui";

export function AuthModal({ open, mode: initialMode = "register", onClose, onSubmit }) {
  const [mode, setMode] = useState(initialMode);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (open) { setMode(initialMode); setErr(""); } }, [open, initialMode]);
  const reg = mode === "register";
  async function submit(e) {
    e.preventDefault(); setErr(""); setBusy(true);
    try { await onSubmit(mode, email.trim(), password); setPassword(""); }
    catch (x) { setErr(x.message); }
    finally { setBusy(false); }
  }
  return (
    <Modal open={open} onClose={onClose} title={reg ? "Create your account" : "Welcome back"}
      subtitle={reg ? "Free during launch. No credit card." : "Sign in to continue."}>
      <form onSubmit={submit}>
        <Field label="Email"><input className={inputCls} type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} data-testid="auth-email" /></Field>
        <Field label={reg ? "Password (min 8 characters)" : "Password"}>
          <input className={inputCls} type="password" minLength={8} required autoComplete={reg ? "new-password" : "current-password"}
            value={password} onChange={(e) => setPassword(e.target.value)} data-testid="auth-password" />
        </Field>
        {reg && <p className="-mt-1 mb-4 text-xs text-ink-3">By creating an account you agree to the <a className="underline" href="/terms.html">Terms</a> and <a className="underline" href="/privacy.html">Privacy policy</a>.</p>}
        {err && <p className="mb-3 text-sm text-danger">{err}</p>}
        <div className="flex gap-2">
          <Button type="button" variant="outline" className="flex-1" onClick={onClose}>Cancel</Button>
          <Button type="submit" className="flex-1" disabled={busy} data-testid="auth-submit">{reg ? "Create account" : "Sign in"}</Button>
        </div>
        <button type="button" className="mt-4 text-sm text-ink-2 underline underline-offset-4" onClick={() => { setMode(reg ? "login" : "register"); setErr(""); }}>
          {reg ? "Already have an account? Sign in" : "New here? Create an account"}
        </button>
      </form>
    </Modal>
  );
}

export function AccountModal({ open, me, cfg, onClose, onExport, onLogout, onDelete, onPortal }) {
  if (!me) return null;
  const daily = cfg.daily_resumes_per_user;
  const planName = { launch: "Free (launch)", free: "Free", pro: "Pro", elite: "Elite" }[me.plan] || me.plan;
  const left = me.plan === "free" ? `${Math.max(0, 3 - me.generations_used)} free resumes left`
    : !cfg.payments_enabled && daily ? `${Math.max(0, daily - (me.resumes_today || 0))} of ${daily} resumes left today` : "";
  return (
    <Modal open={open} onClose={onClose} title="Your account" subtitle={[me.email, planName, left].filter(Boolean).join(" · ")}>
      <div className="flex flex-col gap-2" data-testid="account">
        {cfg.payments_enabled && me.plan !== "free" && me.plan !== "launch" && <Button onClick={onPortal}>Manage billing</Button>}
        <Button variant="outline" onClick={onExport}>Download my data</Button>
        <Button variant="outline" onClick={onLogout}>Sign out</Button>
        <Button variant="danger" className="mt-2" onClick={onDelete}>Delete my account and all data</Button>
      </div>
    </Modal>
  );
}

export function EditProfileModal({ open, profile, onClose, onSave }) {
  const [f, setF] = useState({ headline: "", summary: "", skills: "", voice: "" });
  const [err, setErr] = useState("");
  useEffect(() => {
    if (open) {
      const p = profile || {};
      setF({ headline: p.headline || "", summary: p.summary || "", skills: (p.skills || []).join(", "), voice: p.voice?.notes || "" });
      setErr("");
    }
  }, [open, profile]);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  async function save() {
    try { await onSave({ headline: f.headline, summary: f.summary, skills: f.skills.split(","), voice_notes: f.voice }); }
    catch (x) { setErr(x.message); }
  }
  return (
    <Modal open={open} onClose={onClose} wide title="Edit your profile" subtitle="This drives every resume and cover letter. Fix anything the AI got wrong.">
      <Field label="Headline"><input className={inputCls} value={f.headline} onChange={set("headline")} /></Field>
      <Field label="Summary"><textarea className={`${inputCls} min-h-24`} value={f.summary} onChange={set("summary")} /></Field>
      <Field label="Skills (comma separated)"><textarea className={`${inputCls} min-h-20`} value={f.skills} onChange={set("skills")} /></Field>
      <Field label="Notes for your letters">
        <textarea className={`${inputCls} min-h-20`} value={f.voice} onChange={set("voice")}
          placeholder="e.g. Open to relocation. Can start immediately. Don't mention my language levels. Keep it warm but direct." />
      </Field>
      {err && <p className="mb-3 text-sm text-danger">{err}</p>}
      <div className="flex gap-2">
        <Button variant="outline" className="flex-1" onClick={onClose}>Cancel</Button>
        <Button className="flex-1" onClick={save}>Save</Button>
      </div>
    </Modal>
  );
}

export function CountryModal({ open, countries, onClose, onPick }) {
  const [code, setCode] = useState("");
  useEffect(() => { if (open) setCode(Object.keys(countries || {})[0] || "XX"); }, [open, countries]);
  return (
    <Modal open={open} onClose={onClose} title="Which country is this job in?"
      subtitle="We couldn't tell from the posting. Pick the employer's country so we use the right standard.">
      <select className={inputCls} value={code} onChange={(e) => setCode(e.target.value)} data-testid="country-select">
        {Object.entries(countries || {}).map(([c, n]) => <option key={c} value={c}>{n}</option>)}
        <option value="XX">Somewhere else (international format)</option>
      </select>
      <div className="mt-5 flex gap-2">
        <Button variant="outline" className="flex-1" onClick={onClose}>Cancel</Button>
        <Button className="flex-1" onClick={() => onPick(code)}>Continue</Button>
      </div>
    </Modal>
  );
}
