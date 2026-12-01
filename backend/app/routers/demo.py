"""Public demo: fixed sample data and downloads. No login, no AI call, no database writes."""
from fastapi import APIRouter, HTTPException, Response

from ..services import demo, exporters

router = APIRouter(tags=["demo"])

MIMES = {"pdf": "application/pdf", "tex": "application/x-tex",
         "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@router.get("/demo")
def demo_data():
    return demo.sample()


@router.get("/demo/download")
def demo_download(format: str = "pdf", doc: str = "resume"):
    if format not in MIMES or doc not in ("resume", "cover"):
        raise HTTPException(400, "Unknown format or document.")
    r, job = demo.RESUME, demo.JOB
    if doc == "cover":
        body = {"pdf": exporters.cover_letter_pdf, "docx": exporters.cover_letter_docx}.get(format)
        data = body(r, job) if body else exporters.cover_letter_latex(r, job).encode()
    else:
        body = {"pdf": exporters.to_pdf, "docx": exporters.to_docx}.get(format)
        data = body(r) if body else exporters.to_latex(r).encode()
    name = f"demo-{'cover-letter' if doc == 'cover' else 'resume'}.{format}"
    return Response(data, media_type=MIMES[format], headers={"Content-Disposition": f'attachment; filename="{name}"'})
