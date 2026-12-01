from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy.orm import Session

from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import Generation, User
from ..services import ai, exporters
from ..services.extraction import extract_text, image_media_type, is_image
from ..services.limits import check_resume_limit, record_resume, use_ai
from ..services.plans import check_format, check_quota, for_plan, plan_of
from ..services.standards import STANDARDS, get_standard

router = APIRouter(tags=["jobs"])


@router.get("/standards")
def standards():
    return {code: s["name"] for code, s in STANDARDS.items()}


@router.post("/generate")
def generate(
    job_text: str | None = Form(None),
    job_file: UploadFile | None = File(None),
    country_code: str | None = Form(None),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if not user.profile:
        raise HTTPException(400, "Build your career profile first.")
    check_quota(user)
    check_resume_limit(db, user.id)

    # 1) read the job posting (text, screenshot or file)
    image = None
    text = (job_text or "").strip()
    if job_file and job_file.filename:
        data = job_file.file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        if len(data) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, "Job file is too large.")
        if is_image(job_file.filename):
            image = (data, image_media_type(job_file.filename))
        else:
            text = extract_text(job_file.filename, data)
    if not image and len(text) < 20:
        raise HTTPException(400, "Paste the job description or upload it.")

    # 2) analyze + detect the employer's country
    use_ai(db, user.id)
    job = ai.analyze_job(text=text, image=image)
    code = (country_code or job.get("country_code") or "").upper() or None
    if not code:
        return {"needs_country": True, "job": job, "countries": {c: s["name"] for c, s in STANDARDS.items()}}
    code, standard = get_standard(code)

    # 3) write the resume
    use_ai(db, user.id)
    resume = ai.generate_resume(user.profile.data, job, standard)
    gen = Generation(user_id=user.id, job=job, country_code=code, resume=resume)
    user.generations_used += 1
    db.add(gen)
    db.commit()
    record_resume(db, user.id)

    return {"id": gen.id, "job": job, "country_code": code, "standard": standard,
            "resume": for_plan(user, resume), "formats": sorted(plan_of(user)["formats"])}



@router.get("/generations/{gen_id}/download")
def download(gen_id: int, format: str = "pdf", doc: str = "resume", user: User = Depends(current_user),
             db: Session = Depends(get_db)):
    if format not in ("pdf", "docx", "tex"):
        raise HTTPException(400, "format must be pdf, docx or tex")
    if doc not in ("resume", "cover"):
        raise HTTPException(400, "doc must be resume or cover")
    check_format(user, format)
    gen = db.get(Generation, gen_id)
    if not gen or gen.user_id != user.id:
        raise HTTPException(404, "Not found")
    r = gen.resume
    if doc == "cover":
        r = for_plan(user, r)
        if not r.get("cover_letter"):
            raise HTTPException(403 if not plan_of(user)["cover_letter"] else 404, "No cover letter for this resume.")
        mimes = {"pdf": "application/pdf", "tex": "application/x-tex",
                 "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
        if format == "pdf":
            body = exporters.cover_letter_pdf(r, gen.job)
        elif format == "docx":
            body = exporters.cover_letter_docx(r, gen.job)
        else:
            body = exporters.cover_letter_latex(r, gen.job).encode()
        return Response(body, media_type=mimes[format],
                        headers={"Content-Disposition": f'attachment; filename="cover-letter.{format}"'})
    if format == "pdf":
        body, mime = exporters.to_pdf(r), "application/pdf"
    elif format == "docx":
        body, mime = exporters.to_docx(r), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        body, mime = exporters.to_latex(r).encode(), "application/x-tex"
    return Response(body, media_type=mime, headers={"Content-Disposition": f'attachment; filename="resume.{format}"'})
