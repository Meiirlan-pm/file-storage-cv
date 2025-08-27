from app.utils.enums import RoleEnum, VisibilityEnum
from app.models.user import User
from app.models.file import File

def can_create_visibility(user: User, visibility: VisibilityEnum) -> bool:
    if user.role == RoleEnum.USER:
        return visibility == VisibilityEnum.PRIVATE
    if user.role == RoleEnum.MANAGER:
        return visibility in {VisibilityEnum.PRIVATE, VisibilityEnum.DEPARTMENT, VisibilityEnum.PUBLIC}
    if user.role == RoleEnum.ADMIN:
        return True
    return False

def can_view(user: User, file: File) -> bool:
    if user.role == RoleEnum.ADMIN:
        return True
    if file.visibility == VisibilityEnum.PUBLIC:
        return True
    if file.visibility == VisibilityEnum.PRIVATE:
        return file.owner_id == user.id
    if file.visibility == VisibilityEnum.DEPARTMENT:
        if user.department_id is None or file.department_id is None:
            return False
        # Managers of any department can view department files
        if user.role == RoleEnum.MANAGER:
            return True
        return user.department_id == file.department_id
    return False

def can_delete(user: User, file: File) -> bool:
    if user.role == RoleEnum.ADMIN:
        return True
    if file.owner_id == user.id:
        return True
    if user.role == RoleEnum.MANAGER and user.department_id == file.department_id:
        return True
    return False

def max_upload_constraints(user: User) -> tuple[int, set[str]]:
    # returns (max_bytes, allowed_exts)
    if user.role == RoleEnum.USER:
        return 10 * 1024 * 1024, {".pdf"}
    if user.role == RoleEnum.MANAGER:
        return 50 * 1024 * 1024, {".pdf", ".doc", ".docx"}
    if user.role == RoleEnum.ADMIN:
        return 100 * 1024 * 1024, {".pdf", ".doc", ".docx"}
    return 0, set()
