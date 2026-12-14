from modules.user.user_model import UserPublic
from modules.unit.unit_model import UnitResponse
from modules.jabatan.jabatan_model import JabatanResponse
from modules.periode_kepengurusan.periode_kepengurusan_model import PeriodeKepengurusanResponse
from enum import StrEnum
import uuid
from sqlalchemy import Column, Text
from sqlmodel import Field, SQLModel, Relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.jabatan.jabatan_model import Jabatan
    from modules.periode_kepengurusan.periode_kepengurusan_model import (
        PeriodeKepengurusan
    )
    from modules.unit.unit_model import Unit
    from modules.user.user_model import User


class KeanggotaanStatusEnum(StrEnum):
    AKTIF = "aktif"
    NONAKTIF = "nonaktif"
    DIBERHENTIKAN = "diberhentikan"


class KeanggotaanBase(SQLModel):
    id_user: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    id_unit: int = Field(foreign_key="unit.id", nullable=False)
    id_jabatan: int = Field(foreign_key="jabatan.id", nullable=False)
    id_periode_kepengurusan: int = Field(
        foreign_key="periode_kepengurusan.id", nullable=False
    )
    status: KeanggotaanStatusEnum = Field(
        default=KeanggotaanStatusEnum.AKTIF, max_length=20, nullable=False
    )


class Keanggotaan(KeanggotaanBase, table=True):
    id: int = Field(default=None, primary_key=True)

    user: "User" = Relationship(back_populates="keanggotaan")
    unit: "Unit" = Relationship(back_populates="keanggotaan")
    jabatan: "Jabatan" = Relationship(back_populates="keanggotaan")
    periode_kepengurusan: "PeriodeKepengurusan" = Relationship(
        back_populates="keanggotaan"
    )


class KeanggotaanCreate(KeanggotaanBase):
    pass


class KeanggotaanUpdate(SQLModel):
    id_user: uuid.UUID | None = None
    id_unit: int | None = None
    id_jabatan: int | None = None
    id_periode_kepengurusan: int | None = None
    status: str | None = Field(default=None, max_length=20)


class KeanggotaanResponse(KeanggotaanBase):
    id: int


class KeanggotaanResponses(SQLModel):
    data: list[KeanggotaanResponse]
    count: int


class KeanggotaanDetail(KeanggotaanResponse):
    user: UserPublic
    unit: UnitResponse
    jabatan: JabatanResponse
    periode_kepengurusan: PeriodeKepengurusanResponse
