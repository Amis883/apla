"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, downloadFile, getToken, setToken, setUnauthorizedHandler } from "../lib/api";
import { Footer, Nav, Pricing } from "../components/Chrome";
import { AccountModal, AuthModal, CountryModal, EditProfileModal } from "../components/Modals";
import StepCard, { StepProgress } from "../components/StepCard";
import UploadStep, { SnapshotStep } from "../components/UploadStep";
import JobStep from "../components/JobStep";
import ResultStep from "../components/ResultStep";
import { Toast } from "../components/ui";

export default function Home() {
  const [cfg, setCfg] = useState({ payments_enabled: false, ai_enabled: true, demo_only: false, daily_resumes_per_user: 5, max_upload_mb: 4 });
  const [demo, setDemo] = useState(null);           // sample data while the demo runs
  const [me, setMe] = useState(null);
  const [profile, setProfile] = useState(null);
  const [sourceCount, setSourceCount] = useState(0);
  const [step, setStepRaw] = useState(0);           // 0 upload, 1 snapshot, 2 job, 3 materials
  const [dir, setDir] = useState("forward");
  const stepRef = useRef(0);
  const setStep = useCallback((n) => { setDir(n < stepRef.current ? "back" : "forward"); stepRef.current = n; setStepRaw(n); }, []);
  const [gen, setGen] = useState(null);
  const [busy, setBusy] = useState(false);
  const [modal, setModal] = useState(null);         // auth | account | edit | country
  const [authMode, setAuthMode] = useState("register");
  const [countries, setCountries] = useState({});
  const [toast, setToastState] = useState(null);
  const afterLogin = useRef(null);
  const pendingJob = useRef(null);
  const flow = useRef(null);

  const notify = useCallback((msg, err = false) => {
    setToastState({ msg, err });
    clearTimeout(notify.t);
    notify.t = setTimeout(() => setToastState(null), 4500);
  }, []);

  const logout = useCallback((show = true) => {
    setToken(null); setMe(null); setProfile(null); setGen(null); setStep(0); setModal(null);
    if (show) notify("Signed out.");
  }, [notify]);

  useEffect(() => {
    setUnauthorizedHandler(() => logout(false));
    (async () => {
      try {
        const conf = await fetch("/api/config").then((r) => r.json());
        setCfg((c) => ({ ...c, ...conf }));
        if (conf.demo_only) return;               // portfolio mode: no accounts at all
      } catch { /* keep defaults */ }
      if (!getToken()) return;
      try {
        const u = await api("/me");
        setMe(u);
        if (u.has_profile) {
          const j = await api("/profile");
          setProfile(j.profile); setSourceCount(j.source_count); setStep(2);  // upload once: returning users start at the job
        }
      } catch { /* expired session handled in api() */ }
    })();
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
  }, [logout, setStep]);

  const scrollToFlow = () => flow.current?.scrollIntoView({ behavior: "smooth", block: "start" });

  function requireLogin(next) {
    afterLogin.current = next; setAuthMode("register"); setModal("auth");
  }

  async function submitAuth(mode, email, password) {
    const j = await api(`/auth/${mode}`, { method: "POST", json: { email, password } });
    setToken(j.token); setMe(j.user); setModal(null);
    if (j.user.has_profile) {
      const p = await api("/profile");
      setProfile(p.profile); setSourceCount(p.source_count); setStep(2);
    }
    const next = afterLogin.current; afterLogin.current = null;
    notify(mode === "register" ? "Account created. Now add your files." : "Signed in.");
    next?.();
  }

  async function startDemo() {
    try {
      const d = await api("/demo");
      setDemo(d); setGen(null); setStep(1);
      setTimeout(scrollToFlow, 50);
    } catch (e) { notify(e.message, true); }
  }

  function exitDemo() {
    setDemo(null); setGen(null);
    setStep(profile ? 2 : 0);
  }

  async function generate({ text, file }, country) {
    if (demo) {                                     // demo: no AI call, just show the sample after a short pause
      setBusy(true);
      setTimeout(() => { setBusy(false); setGen(demo.generation); setStep(3); setTimeout(scrollToFlow, 50); }, 1400);
      return;
    }
    pendingJob.current = { text, file };
    setBusy(true);
    try {
      const fd = new FormData();
      if (text.trim()) fd.append("job_text", text);
      if (file) fd.append("job_file", file);
      if (country) fd.append("country_code", country);
      const j = await api("/generate", { method: "POST", body: fd });
      if (j.needs_country) { setCountries(j.countries); setModal("country"); return; }
      setGen(j); setStep(3);
      setMe((u) => u && { ...u, generations_used: u.generations_used + 1, resumes_today: (u.resumes_today || 0) + 1 });
      setTimeout(scrollToFlow, 50);
    } catch (e) { notify(e.message, true); }
    finally { setBusy(false); }
  }

  async function download(fmt, doc) {
    const name = `${demo ? "demo-" : ""}${doc === "cover" ? "cover-letter" : "resume"}.${fmt}`;
    const path = demo ? `/demo/download?format=${fmt}&doc=${doc}` : `/generations/${gen.id}/download?format=${fmt}&doc=${doc}`;
    try { await downloadFile(path, name); }
    catch (e) { notify(e.message, true); }
  }

  async function exportData() {
    const data = await api("/me/export");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
    a.download = "apla-data.json"; a.click();
  }

  async function deleteAccount() {
    if (!confirm("Permanently delete your account, files, profile and resumes? This cannot be undone.")) return;
    try { await api("/me", { method: "DELETE", raw: true }); logout(false); notify("Account deleted."); }
    catch (e) { notify(e.message, true); }
  }

  async function checkout(plan) {
    if (!me) return requireLogin(() => checkout(plan));
    if (plan === "free") return scrollToFlow();
    try { location.href = (await api("/billing/checkout", { method: "POST", json: { plan } })).url; }
    catch (e) { notify(e.message, true); }
  }

  const shownProfile = demo ? demo.profile : profile;
  const canAccess = (i) => !busy && (demo ? i >= 1 && (i <= 2 || !!gen) : i === 0 || (i <= 2 && !!profile) || (i === 3 && !!gen));

  return (
    <>
      <Nav me={me} paymentsEnabled={cfg.payments_enabled} demoOnly={cfg.demo_only} onAccount={() => (me ? setModal("account") : (setAuthMode("login"), setModal("auth")))} />

      <main className="px-5">
        <section className="mx-auto max-w-3xl pt-14 pb-10 text-center sm:pt-20 sm:pb-14" aria-labelledby="hero-heading">
          <p className="mb-6 inline-flex items-center gap-2 rounded-full border border-moss-line/60 bg-moss-soft px-4 py-1.5 text-[11px] font-medium uppercase tracking-[0.12em] text-moss">
            <span className="size-1.5 rounded-full bg-moss" aria-hidden />Personalised applications
          </p>
          <h1 id="hero-heading" className="font-serif text-4xl leading-[1.15] tracking-tight sm:text-5xl md:text-[3.25rem]">
            Apply as who<br />you <em className="italic text-moss">actually</em> are
          </h1>
          <p className="mx-auto mt-6 max-w-xl text-base leading-relaxed text-ink-2 sm:text-lg">
            Most applications look the same. Yours won&apos;t. Share your career history and we&apos;ll craft materials that
            represent you, precisely matched to every role.
          </p>
          <StepProgress current={step} total={4} canAccess={canAccess} onPick={setStep} />
          {!demo && (
            <button onClick={startDemo} className="mt-5 text-sm text-ink-2 underline-offset-4 transition-colors hover:text-ink hover:underline" data-testid="try-demo">
              No CV at hand? Try the demo with sample data →
            </button>
          )}
        </section>

        <section id="how" ref={flow} className={`mx-auto scroll-mt-20 pb-6 ${step === 3 ? "max-w-3xl" : "max-w-2xl"}`} aria-live="polite">
          {demo && (
            <div className="mb-4 flex items-center justify-between gap-3 rounded-xl border border-moss-line/60 bg-moss-soft px-4 py-3 text-sm" data-testid="demo-banner">
              <span><b className="font-medium">Demo</b> · sample person and job, nothing is saved</span>
              <button onClick={exitDemo} className="shrink-0 text-ink-2 underline underline-offset-4 hover:text-ink">Exit demo</button>
            </div>
          )}
          <div key={step} className={dir === "forward" ? "step-forward" : "step-back"}>
            {step === 0 && (
              <StepCard n={1} title="Share your career history" subtitle="Your experience, in any format">
                <UploadStep loggedIn={!!me} requireLogin={requireLogin} api={api} hasProfile={!!profile}
                  aiEnabled={cfg.ai_enabled} demoOnly={cfg.demo_only} onDemo={startDemo}
                  maxMb={cfg.max_upload_mb} notify={notify} onCancel={() => setStep(1)}
                  onBuilt={(p, n) => { setProfile(p); setSourceCount(n); setMe((u) => u && { ...u, has_profile: true }); setStep(1); }} />
              </StepCard>
            )}
            {step === 1 && (
              <StepCard n={2} title="Your career snapshot" subtitle="Check what we understood about you">
                <SnapshotStep profile={shownProfile} sourceCount={demo ? demo.source_count : sourceCount} demo={!!demo} onEdit={() => setModal("edit")}
                  onAddFiles={() => setStep(0)} onContinue={() => setStep(2)} />
              </StepCard>
            )}
            {step === 2 && (
              <StepCard n={3} title="Tell us about the role" subtitle="Paste the job description or upload a screenshot">
                <JobStep key={demo ? "demo" : "real"} busy={busy} onBack={() => setStep(1)} onGenerate={(j) => generate(j)}
                  initialText={demo ? demo.job_text : ""} aiEnabled={cfg.ai_enabled || !!demo} />
              </StepCard>
            )}
            {step === 3 && gen && (
              <StepCard n={4} title="Your tailored materials" subtitle="Resume and cover letter, ready to download">
                <ResultStep gen={gen} onDownload={download} onBack={() => setStep(2)} onAnother={() => { setGen(null); if (demo) exitDemo(); else setStep(2); }} />
              </StepCard>
            )}
          </div>
        </section>

        {cfg.payments_enabled && <Pricing onChoose={checkout} />}
      </main>

      <Footer />

      <AuthModal open={modal === "auth"} mode={authMode} onClose={() => { setModal(null); afterLogin.current = null; }} onSubmit={submitAuth} />
      <AccountModal open={modal === "account"} me={me} cfg={cfg} onClose={() => setModal(null)}
        onExport={exportData} onLogout={() => logout()} onDelete={deleteAccount}
        onPortal={async () => { try { location.href = (await api("/billing/portal", { method: "POST" })).url; } catch (e) { notify(e.message, true); } }} />
      <EditProfileModal open={modal === "edit"} profile={profile} onClose={() => setModal(null)}
        onSave={async (body) => { const j = await api("/profile", { method: "PUT", json: body }); setProfile(j.profile); setModal(null); notify("Profile saved."); }} />
      <CountryModal open={modal === "country"} countries={countries} onClose={() => setModal(null)}
        onPick={(code) => { setModal(null); generate(pendingJob.current, code); }} />
      <Toast toast={toast} />
    </>
  );
}
