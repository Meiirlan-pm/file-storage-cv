import asyncio
from sqlalchemy import select
from app.db.session import async_session_maker
from app.models.user import User, Department
from app.utils.enums import RoleEnum
from app.core.config import settings
from app.core.security import get_password_hash

async def ensure_seed():
    async with async_session_maker() as session:
        res = await session.execute(select(Department).where(Department.name == settings.init_department))
        dept = res.scalar_one_or_none()
        if not dept:
            dept = Department(name=settings.init_department)
            session.add(dept)
            await session.flush()

        res = await session.execute(select(User).where(User.email == settings.init_admin_email))
        user = res.scalar_one_or_none()
        if not user:
            user = User(
                email=settings.init_admin_email,
                hashed_password=get_password_hash(settings.init_admin_password),
                role=RoleEnum.ADMIN,
                department_id=dept.id
            )
            session.add(user)
        await session.commit()

if __name__ == "__main__":
    asyncio.run(ensure_seed())
