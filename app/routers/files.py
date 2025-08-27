import mimetypes, uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File as Upload, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, update, delete
from app.db.session import get_session
from app.models.user import User
from app.models.file import File
from app.schemas.file import FileOut, FileListItem
from app.core.dependencies import get_current_user
from app.services.s3 import upload_bytes, get_bytes
from app.tasks.extract import extract_metadata_task
from app.utils.enums import VisibilityEnum, RoleEnum
from app.utils.filenames import safe_filename, ext
from app.utils.validators import validate_upload, parse_visibility
from app.utils.access import can_create_visibility, can_view, can_delete

router = APIRouter(prefix="/files", tags=["files"])

@router.post("/upload", response_model=FileOut)
async def upload_file(
    visibility: str = Query(..., description="private | department | public"),
    upload: UploadFile = Upload(...),
    session: AsyncSession = Depends(get_session),
    current: User = Depends(get_current_user),
):
    v = parse_visibility(visibility)
    if not can_create_visibility(current, v):
        raise HTTPException(status_code=403, detail="You cannot create file with this visibility")
    data = await upload.read()
    validate_upload(current, upload.filename, len(data))

    stored_name = safe_filename(upload.filename)
    guessed = mimetypes.guess_type(stored_name)[0] or "application/octet-stream"
    key = f"{current.id}/{uuid.uuid4().hex}_{stored_name}"

    upload_bytes(key, data, guessed)
    f = File(
        orig_name=stored_name,
        mime=guessed,
        size=len(data),
        s3_key=key,
        visibility=v,
        owner_id=current.id,
        department_id=current.department_id,
    )
    session.add(f)
    await session.commit()
    await session.refresh(f)

    # kick metadata extraction
    extract_metadata_task.delay(f.id)
    return f

@router.get("/{file_id}", response_model=FileOut)
async def file_info(file_id: int, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    res = await session.execute(select(File).where(File.id == file_id))
    f = res.scalar_one_or_none()
    if not f:
        raise HTTPException(404, detail="Not found")
    if not can_view(current, f):
        raise HTTPException(403, detail="Forbidden")
    return f

@router.get("/", response_model=list[FileListItem])
async def list_files(
    session: AsyncSession = Depends(get_session),
    current: User = Depends(get_current_user),
):
    # Accessible logic:
    # ADMIN -> all
    # else: public OR private(owner==me) OR department(file.dept==my.dept) (+ managers see all dept files of any dept per spec)
    if current.role == RoleEnum.ADMIN:
        res = await session.execute(select(File))
        return list(res.scalars())
    conds = [File.visibility == VisibilityEnum.PUBLIC]
    conds.append(File.owner_id == current.id)
    if current.department_id is not None:
        # same department
        conds.append(File.visibility == VisibilityEnum.DEPARTMENT)
        if current.role == RoleEnum.MANAGER:
            # manager sees department files of all depts -> handled by visibility check only
            pass
        else:
            conds.append(File.department_id == current.department_id)
    res = await session.execute(select(File).where(or_(*conds)))
    files = list(res.scalars())
    if current.role != RoleEnum.ADMIN:
        # filter for department visibility if not manager
        filtered = []
        for f in files:
            if f.visibility == VisibilityEnum.DEPARTMENT and current.role != RoleEnum.MANAGER:
                if current.department_id != f.department_id:
                    continue
            filtered.append(f)
        return filtered
    return files

@router.get("/{file_id}/download")
async def download_file(file_id: int, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    res = await session.execute(select(File).where(File.id == file_id))
    f = res.scalar_one_or_none()
    if not f:
        raise HTTPException(404, detail="Not found")
    if not can_view(current, f):
        raise HTTPException(403, detail="Forbidden")
    data = get_bytes(f.s3_key)
    # bump downloads
    await session.execute(update(File).where(File.id == file_id).values(downloads=f.downloads + 1))
    await session.commit()
    from fastapi.responses import StreamingResponse
    import io
    return StreamingResponse(io.BytesIO(data), media_type=f.mime, headers={"Content-Disposition": f"attachment; filename={f.orig_name}"} )

@router.delete("/{file_id}", status_code=204)
async def delete_file(file_id: int, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    res = await session.execute(select(File).where(File.id == file_id))
    f = res.scalar_one_or_none()
    if not f:
        raise HTTPException(404, detail="Not found")
    if not can_delete(current, f):
        raise HTTPException(403, detail="Forbidden")
    await session.execute(delete(File).where(File.id == file_id))
    await session.commit()
    return
