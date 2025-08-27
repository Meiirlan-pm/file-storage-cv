from fastapi import HTTPException, status
from app.utils.filenames import ext
from app.utils.access import max_upload_constraints
from app.utils.enums import VisibilityEnum
from app.models.user import User

def validate_upload(user: User, filename: str, size: int):
    max_bytes, allowed_exts = max_upload_constraints(user)
    if size > max_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=f"File too large. Limit is {max_bytes//1024//1024}MB for your role.")
    if ext(filename) not in allowed_exts:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                            detail=f"Unsupported file type for your role. Allowed: {', '.join(sorted(allowed_exts))}")

def parse_visibility(v: str) -> VisibilityEnum:
    v = v.upper()
    try:
        return VisibilityEnum[v]
    except KeyError:
        raise HTTPException(status_code=400, detail="Invalid visibility. Use private/department/public")
