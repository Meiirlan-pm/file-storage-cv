from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_session
from app.models.user import User, Department
from app.schemas.user import UserCreate, UserOut
from app.core.dependencies import get_current_user
from app.core.security import get_password_hash
from app.utils.enums import RoleEnum

router = APIRouter(prefix="/users", tags=["users"])

def ensure_manager_or_admin(user: User):
    if user.role not in {RoleEnum.MANAGER, RoleEnum.ADMIN}:
        raise HTTPException(status_code=403, detail="Only managers or admins")

@router.post("/", response_model=UserOut)
async def create_user(payload: UserCreate, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    ensure_manager_or_admin(current)
    # менеджер может создавать только в своем отделе и не может создать администратора

    role = RoleEnum[payload.role.upper()] if isinstance(payload.role, str) else payload.role
    if current.role == RoleEnum.MANAGER:
        if role == RoleEnum.ADMIN:
            raise HTTPException(403, detail="Manager cannot create ADMIN")
        dept_id = current.department_id
    else:
        dept_id = payload.department_id
    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        role=role,
        department_id=dept_id
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

@router.get("/", response_model=list[UserOut])
async def list_users(session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    ensure_manager_or_admin(current)
    if current.role == RoleEnum.MANAGER:
        res = await session.execute(select(User).where(User.department_id == current.department_id))
    else:
        res = await session.execute(select(User))
    return list(res.scalars())

@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: int, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    ensure_manager_or_admin(current)
    res = await session.execute(select(User).where(User.id == user_id))
    u = res.scalar_one_or_none()
    if not u:
        raise HTTPException(404, detail="Not found")
    if current.role == RoleEnum.MANAGER and u.department_id != current.department_id:
        raise HTTPException(403, detail="Not allowed")
    return u

@router.put("/{user_id}/role", response_model=UserOut)
async def change_role(user_id: int, new_role: str, session: AsyncSession = Depends(get_session), current: User = Depends(get_current_user)):
    ensure_manager_or_admin(current)
    res = await session.execute(select(User).where(User.id == user_id))
    u = res.scalar_one_or_none()
    if not u:
        raise HTTPException(404, detail="Not found")
    role = RoleEnum[new_role.upper()]
    if current.role == RoleEnum.MANAGER:
        if u.department_id != current.department_id:
            raise HTTPException(403, detail="Manager can modify only own department")
        if role == RoleEnum.ADMIN:
            raise HTTPException(403, detail="Manager cannot set ADMIN")
    u.role = role
    session.add(u)
    await session.commit()
    await session.refresh(u)
    return u
