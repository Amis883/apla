import io
from xml.sax.saxutils import escape as xml_escape


def _contact_line(r: dict) -> str:
    c = r.get("contact") or {}
    parts = [c.get("email"), c.get("phone"), c.get("location"), *(c.get("links") or [])]
    return "  |  ".join(p for p in parts if p)


# ---------- DOCX ----------
def to_docx(r: dict) -> bytes:
    from docx import Document
    from docx.shared import Cm, Pt

    d = Document()
    s = d.sections[0]
    s.left_margin = s.right_margin = Cm(2)
    s.top_margin = s.bottom_margin = Cm(1.8)
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(10.5)

    run = d.add_paragraph().add_run(r.get("name", ""))
    run.bold, run.font.size = True, Pt(20)
    if r.get("headline"):
        d.add_paragraph(r["headline"])
    if _contact_line(r):
        d.add_paragraph(_contact_line(r))

    def heading(t):
        p = d.add_paragraph()
        x = p.add_run(t.upper())
        x.bold, x.font.size = True, Pt(11)

    if r.get("summary"):
        heading("Profile")
        d.add_paragraph(r["summary"])
    if r.get("skills"):
        heading("Skills")
        d.add_paragraph(" · ".join(r["skills"]))
    if r.get("experience"):
        heading("Experience")
        for e in r["experience"]:
            p = d.add_paragraph()
            b = p.add_run(f"{e.get('role','')} — {e.get('company','')}")
            b.bold = True
            p.add_run(f"\n{e.get('dates','')}" + (f" · {e['location']}" if e.get("location") else ""))
            for bl in e.get("bullets") or []:
                d.add_paragraph(bl, style="List Bullet")
    if r.get("education"):
        heading("Education")
        for e in r["education"]:
            d.add_paragraph(f"{e.get('degree','')} — {e.get('school','')} ({e.get('dates','')})")
    ex = r.get("extras") or {}
    for label, key in (("Languages", "languages"), ("Certifications", "certifications")):
        if ex.get(key):
            heading(label)
            d.add_paragraph(" · ".join(ex[key]))
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


# ---------- PDF ----------
def to_pdf(r: dict) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    ss = getSampleStyleSheet()
    base = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13)
    h = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=10.5, spaceBefore=10, spaceAfter=3)
    name = ParagraphStyle("n", parent=base, fontName="Helvetica-Bold", fontSize=20, leading=24)
    bullet = ParagraphStyle("bl", parent=base, leftIndent=12, bulletIndent=2)
    e = lambda s: xml_escape(str(s or ""))  # noqa: E731

    story = [Paragraph(e(r.get("name")), name)]
    if r.get("headline"):
        story.append(Paragraph(e(r["headline"]), base))
    if _contact_line(r):
        story.append(Paragraph(e(_contact_line(r)), base))
    if r.get("summary"):
        story += [Paragraph("PROFILE", h), Paragraph(e(r["summary"]), base)]
    if r.get("skills"):
        story += [Paragraph("SKILLS", h), Paragraph(e(" · ".join(r["skills"])), base)]
    if r.get("experience"):
        story.append(Paragraph("EXPERIENCE", h))
        for x in r["experience"]:
            story.append(Paragraph(f"<b>{e(x.get('role'))}</b> — {e(x.get('company'))}", base))
            story.append(Paragraph(e(x.get("dates")) + (f" · {e(x['location'])}" if x.get("location") else ""), base))
            for bl in x.get("bullets") or []:
                story.append(Paragraph(e(bl), bullet, bulletText="•"))
            story.append(Spacer(1, 4))
    if r.get("education"):
        story.append(Paragraph("EDUCATION", h))
        for x in r["education"]:
            story.append(Paragraph(f"{e(x.get('degree'))} — {e(x.get('school'))} ({e(x.get('dates'))})", base))
    ex = r.get("extras") or {}
    for label, key in (("LANGUAGES", "languages"), ("CERTIFICATIONS", "certifications")):
        if ex.get(key):
            story += [Paragraph(label, h), Paragraph(e(" · ".join(ex[key])), base)]

    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=1.8 * cm, bottomMargin=1.8 * cm, title=r.get("name", "Resume")).build(story)
    return buf.getvalue()


# ---------- LaTeX ----------
_TEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def tex(s) -> str:
    return "".join(_TEX.get(ch, ch) for ch in str(s or ""))


def to_latex(r: dict) -> str:
    out = [
        r"\documentclass[10pt,a4paper]{article}",
        r"\usepackage[margin=2cm]{geometry}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage{enumitem}",
        r"\pagestyle{empty}",
        r"\setlength{\parindent}{0pt}",
        r"\newcommand{\sect}[1]{\vspace{8pt}{\large\textbf{\MakeUppercase{#1}}}\par\vspace{2pt}\hrule\vspace{4pt}}",
        r"\begin{document}",
        rf"{{\Huge\textbf{{{tex(r.get('name'))}}}}}\par",
    ]
    if r.get("headline"):
        out.append(rf"{tex(r['headline'])}\par")
    if _contact_line(r):
        out.append(rf"{tex(_contact_line(r))}\par")
    if r.get("summary"):
        out += [r"\sect{Profile}", tex(r["summary"])]
    if r.get("skills"):
        out += [r"\sect{Skills}", tex(" · ".join(r["skills"]))]
    if r.get("experience"):
        out.append(r"\sect{Experience}")
        for e in r["experience"]:
            loc = f" · {e['location']}" if e.get("location") else ""
            out.append(rf"\textbf{{{tex(e.get('role'))}}} --- {tex(e.get('company'))}\\{tex(e.get('dates'))}{tex(loc)}")
            if e.get("bullets"):
                out.append(r"\begin{itemize}[leftmargin=14pt,itemsep=1pt,topsep=2pt]")
                out += [rf"\item {tex(b)}" for b in e["bullets"]]
                out.append(r"\end{itemize}")
    if r.get("education"):
        out.append(r"\sect{Education}")
        for e in r["education"]:
            out.append(rf"{tex(e.get('degree'))} --- {tex(e.get('school'))} ({tex(e.get('dates'))})\\")
    ex = r.get("extras") or {}
    for label, key in (("Languages", "languages"), ("Certifications", "certifications")):
        if ex.get(key):
            out += [rf"\sect{{{label}}}", tex(" · ".join(ex[key]))]
    out.append(r"\end{document}")
    return "\n".join(out)


# ---------- Cover letter (DOCX / PDF / LaTeX) ----------
def _letter_parts(r: dict, job: dict) -> dict:
    from datetime import date

    cl = r.get("cover_letter") or {}
    if isinstance(cl, str):
        cl = {"body": cl}
    d = date.today()
    de = (r.get("language") or "").lower().startswith("de")
    place = (r.get("contact") or {}).get("location")
    when = d.strftime("%d.%m.%Y") if de else d.strftime("%d %B %Y").lstrip("0")
    title = job.get("title") or ""
    subject = cl.get("subject") or ((f"Bewerbung als {title}" if de else f"Application: {title}") if title else "")
    return {
        "name": r.get("name") or "",
        "contact": _contact_line(r),
        "date": f"{place}, {when}" if place else when,
        "recipient": [x for x in (job.get("company"), job.get("city")) if x],
        "subject": subject,
        "salutation": cl.get("salutation") or ("Sehr geehrte Damen und Herren," if de else "Dear Hiring Team,"),
        "paragraphs": [p.strip() for p in (cl.get("body") or "").split("\n\n") if p.strip()],
        "closing": cl.get("closing") or ("Mit freundlichen Grüßen" if de else "Kind regards"),
    }


def cover_letter_docx(r: dict, job: dict) -> bytes:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    L = _letter_parts(r, job)
    d = Document()
    s = d.sections[0]
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(2.5), Cm(2), Cm(2), Cm(2)
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(11)
    run = d.add_paragraph().add_run(L["name"])
    run.bold, run.font.size = True, Pt(14)
    if L["contact"]:
        d.add_paragraph(L["contact"])
    if L["recipient"]:
        d.add_paragraph("\n".join(L["recipient"]))
    d.add_paragraph(L["date"]).alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if L["subject"]:
        d.add_paragraph().add_run(L["subject"]).bold = True
    d.add_paragraph(L["salutation"])
    for p in L["paragraphs"]:
        d.add_paragraph(p)
    d.add_paragraph(L["closing"])
    d.add_paragraph(L["name"])
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def cover_letter_pdf(r: dict, job: dict) -> bytes:
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    L = _letter_parts(r, job)
    ss = getSampleStyleSheet()
    base = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=8)
    e = lambda s: xml_escape(str(s or ""))  # noqa: E731
    story = [Paragraph(f"<b>{e(L['name'])}</b>", ParagraphStyle("n", parent=base, fontSize=14, leading=18, spaceAfter=2))]
    if L["contact"]:
        story.append(Paragraph(e(L["contact"]), base))
    story.append(Spacer(1, 10))
    if L["recipient"]:
        story.append(Paragraph("<br/>".join(e(x) for x in L["recipient"]), base))
    story.append(Paragraph(e(L["date"]), ParagraphStyle("d", parent=base, alignment=TA_RIGHT)))
    if L["subject"]:
        story.append(Paragraph(f"<b>{e(L['subject'])}</b>", base))
    story.append(Paragraph(e(L["salutation"]), base))
    story += [Paragraph(e(p), base) for p in L["paragraphs"]]
    story += [Paragraph(e(L["closing"]), base), Paragraph(e(L["name"]), base)]
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=2.5 * cm, rightMargin=2 * cm, topMargin=2 * cm,
                      bottomMargin=2 * cm, title=f"Cover letter - {L['name']}").build(story)
    return buf.getvalue()


def cover_letter_latex(r: dict, job: dict) -> str:
    L = _letter_parts(r, job)
    out = [
        r"\documentclass[11pt,a4paper]{article}",
        r"\usepackage[left=2.5cm,right=2cm,top=2cm,bottom=2cm]{geometry}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage[utf8]{inputenc}",
        r"\pagestyle{empty}",
        r"\setlength{\parindent}{0pt}",
        r"\setlength{\parskip}{8pt}",
        r"\begin{document}",
        rf"{{\Large\textbf{{{tex(L['name'])}}}}}\\",
        tex(L["contact"]),
        "",
        r"\\".join(tex(x) for x in L["recipient"]),
        "",
        rf"\hfill {tex(L['date'])}",
        "",
    ]
    if L["subject"]:
        out += [rf"\textbf{{{tex(L['subject'])}}}", ""]
    out += [tex(L["salutation"]), ""]
    for p in L["paragraphs"]:
        out += [tex(p), ""]
    out += [tex(L["closing"]), "", tex(L["name"]), r"\end{document}"]
    return "\n".join(out)
