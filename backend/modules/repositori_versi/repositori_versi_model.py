from sqlalchemy import Column, Text
from enum import StrEnum
from modules.utils.utils_service import get_datetime_utc
from datetime import datetime
from typing import TYPE_CHECKING
import uuid
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from modules.repositori.repositori_model import Repositori
    from modules.user.user_model import User


class ResourceType(StrEnum):
    RAW = "raw"
    IMAGE = "image"


class RepositoriVersiBase(SQLModel):
    id_repositori: uuid.UUID = Field(foreign_key="repositori.id", nullable=False)
    id_public: str = Field(sa_column=Column(Text))
    nama_file: str = Field(default=None, max_length=255, nullable=False)
    link_file: str = Field(default=None, max_length=255, nullable=False)
    versi: int = Field(default=1, nullable=False)
    resource_type: ResourceType = Field(
        default=ResourceType.RAW, max_length=20, nullable=False
    )
    id_uploaded_by: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )


class RepositoriVersi(RepositoriVersiBase, table=True):
    __tablename__ = "repositori_versi"

    id: int = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=get_datetime_utc)

    repositori: "Repositori" = Relationship(back_populates="repositori_versis")
    user: "User" = Relationship(back_populates="repositori_versis")


class RepositoriVersiCreate(RepositoriVersiBase):
    pass


class RepositoriVersiUpdate(SQLModel):
    id_public: str | None = None
    nama_file: str | None = Field(default=None, max_length=255)
    link_file: str | None = Field(default=None, max_length=255)
    versi: int | None = None
    resource_type: str | None = Field(default=None, max_length=20)
    id_uploaded_by: uuid.UUID | None = None


class RepositoriVersiPublic(SQLModel):
    id: int
    id_public: str
    nama_file: str
    link_file: str
    versi: int
    id_uploaded_by: uuid.UUID
    created_at: datetime


class RepositoriVersiResponse(RepositoriVersiBase):
    id: int
    created_at: datetime


class RepositoriVersiResponses(SQLModel):
    data: list[RepositoriVersiResponse]
    count: int
