from app.tasks.worker import celery_app
from app.core.config import settings
from app.services.s3 import get_bytes
from app.services import metadata as meta
from app.db.session import async_session_maker
from sqlalchemy import select, update
from app.models.file import File

@celery_app.task(name="extract_metadata")
def extract_metadata_task(file_id: int):
    
    import asyncio
    asyncio.run(_extract(file_id))

async def _extract(file_id: int):
    async with async_session_maker() as session:
        res = await session.execute(select(File).where(File.id == file_id))
        f = res.scalar_one_or_none()
        if not f:
            return
        data = get_bytes(f.s3_key)
        m = {}
        ext = (f.orig_name.rsplit('.', 1)[-1] or '').lower()
        try:
            if ext == "pdf":
                m = meta.extract_pdf(data)
            elif ext == "docx":
                m = meta.extract_docx(data)
            elif ext == "doc":
                m = meta.extract_doc(data)
            else:
                m = {"error": "unsupported_for_metadata"}
        except Exception as e:
            m = {"error": f"{e.__class__.__name__}: {e}"}
        await session.execute(update(File).where(File.id == file_id).values(meta=m))
        await session.commit()
