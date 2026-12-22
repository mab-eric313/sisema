import uuid
from datetime import datetime, time
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Column, Text
from sqlmodel import Enum, Field, Relationship, SQLModel

from modules.user.user_model import UserPublic
from modules.utils.utils_service import get_datetime_utc, get_time_utc

if TYPE_CHECKING:
    from modules.user.user_model import User


class PersidanganStatus(StrEnum):
    TERJADWAL = "terjadwal"
    BERLANGSUNG = "berlangsung"
    SELESAI = "selesai"
    DIBATALKAN = "dibatalkan"


class PersidanganBase(SQLModel):
    """
  Jenis: sidang pleno, rapat, dll
    """
    jenis: str = Field(max_length=255, schema_extra={
        "description": "sidang pleno, rapat, dll"
    })
    judul: str = Field(max_length=255)
    agenda: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    tanggal: datetime = Field(default_factory=get_datetime_utc)
    waktu_mulai: time = Field(default_factory=get_time_utc)
    waktu_berakhir: time = Field(default_factory=get_time_utc)
    tempat: str = Field(max_length=255)
    status: PersidanganStatus = Field(
        default=PersidanganStatus.TERJADWAL, 
        sa_column=Column(Enum(PersidanganStatus, name="persidangan_status"), nullable=False)
    )
    id_pimpinan: uuid.UUID = Field(foreign_key="user.id")
    hasil: str | None = Field(default=None, sa_column=Column(Text, nullable=True))


class Persidangan(PersidanganBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    users: list["User"] = Relationship(back_populates="persidangans")


class PersidanganCreate(PersidanganBase):
    pass


class PersidanganUpdate(SQLModel):
    """
  Jenis: sidang pleno, rapat, dll
    """
    jenis: str | None = Field(default=None, max_length=255)
    judul: str | None = Field(default=None, max_length=255)
    agenda: str | None = None
    tanggal: datetime | None = None
    waktu_mulai: time | None = None
    waktu_berakhir: time | None = None
    tempat: str | None = Field(default=None, max_length=255)
    status: PersidanganStatus | None = None
    id_pimpinan: uuid.UUID | None = None
    hasil: str | None = None


class PersidanganResponse(PersidanganBase):
    id: int


class PersidanganResponses(SQLModel):
    data: list[PersidanganResponse]
    count: int


class PersidanganPimpinanOption(SQLModel):
    id: uuid.UUID
    full_name: str | None
    email: str


class PersidanganPimpinanOptions(SQLModel):
    data: list[PersidanganPimpinanOption]
    count: int


class PersidanganDetail(PersidanganResponse):
    users: UserPublic
