from pydantic import BaseModel, ConfigDict
from typing import Optional

class FileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    orig_name: str
    mime: str
    size: int
    visibility: str
    owner_id: int
    department_id: int | None
    downloads: int
    meta: dict | None

class FileListItem(FileOut):
    pass
