from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import Document, Profile, User
from ..schemas import ProfileUpdate
from ..services import ai
from ..services.limits import use_ai
from ..services.extraction import ALLOWED, ext_of, extract_text, image_media_type, is_image

router = APIRouter(tags=["profile"])


@router.post("/documents")
def upload_documents(files: list[UploadFile] = File(...), user: User = Depends(current_user),
                     db: Session = Depends(get_db)):
    if len(files) > settings.max_files_per_upload:
        raise HTTPException(413, f"Max {settings.max_files_per_upload} files per upload.")
    existing = db.query(Document).filter(Document.user_id == user.id).count()
    if existing + len(files) > 30:
        raise HTTPException(413, "You can store up to 30 documents. Delete your account data or contact support.")
    saved = []
    for f in files:
        if ext_of(f.filename or "") not in ALLOWED:
            raise HTTPException(415, f"Unsupported file type: {f.filename}")
        data = f.file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        if len(data) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, f"{f.filename} is larger than {settings.max_upload_mb} MB.")
        if is_image(f.filename):
            use_ai(db, user.id)
        text = ai.transcribe_image(data, image_media_type(f.filename)) if is_image(f.filename) \
            else extract_text(f.filename, data)
        if not text.strip():
            raise HTTPException(422, f"No readable text found in {f.filename} (scanned PDF? upload it as an image).")
        doc = Document(user_id=user.id, filename=(f.filename or "file")[:255], text=text)
        db.add(doc)
        saved.append(doc)
    db.commit()
    return {"saved": [{"id": d.id, "filename": d.filename, "chars": len(d.text)} for d in saved]}


@router.post("/profile/build")
def build_profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.user_id == user.id).all()
    if not docs:
        raise HTTPException(400, "Upload at least one document first.")
    use_ai(db, user.id)
    data = ai.build_profile([(d.filename, d.text) for d in docs])
    p = user.profile or Profile(user_id=user.id, data={})
    p.data, p.source_count = data, len(docs)
    db.add(p)
    db.commit()
    return {"profile": p.data, "source_count": p.source_count}


@router.get("/profile")
def get_profile(user: User = Depends(current_user)):
    if not user.profile:
        raise HTTPException(404, "No profile yet.")
    return {"profile": user.profile.data, "source_count": user.profile.source_count}


@router.put("/profile")
def update_profile(body: ProfileUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.profile:
        raise HTTPException(404, "No profile yet.")
    data = dict(user.profile.data)
    if body.headline is not None:
        data["headline"] = body.headline
    if body.summary is not None:
        data["summary"] = body.summary
    if body.skills is not None:
        data["skills"] = [s.strip() for s in body.skills if s.strip()][:60]
    if body.voice_notes is not None:
        data["voice"] = {**(data.get("voice") or {}), "notes": body.voice_notes}
    user.profile.data = data  # reassign so SQLAlchemy detects the JSON change
    db.commit()
    return {"profile": data, "source_count": user.profile.source_count}
