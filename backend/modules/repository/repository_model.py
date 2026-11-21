from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlmodel import SQLModel, Field, Relationship

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.user.user_model import User


class RepositoryBase(SQLModel):
    nama_dokumen: str = Field(max_length=255)
    jenis_dokumen: str = Field(max_length=255)
    nama_file: str = Field(max_length=255)
    link_file: str = Field(max_length=255)


class Repository(RepositoryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    uploaded_by_id: uuid.UUID = Field(foreign_key="user.id")

    uploaded_by: "User" = Relationship(back_populates="repositories")


class RepositoryCreate(RepositoryBase):
    pass


class RepositoryUpdate(SQLModel):
    nama_dokumen: str | None = Field(max_length=255)
    jenis_dokumen: str | None = Field(max_length=255)
    nama_file: str | None = Field(max_length=255)
    link_file: str | None = Field(max_length=255)

    
class RepositoryResponse(RepositoryBase):
    id: uuid.UUID
    created_at: datetime
    uploaded_by_id: uuid.UUID
