from modules.user.user_model import UserPublic
from modules.program_kerja.program_kerja_model import ProgramKerjaResponse
from typing import TYPE_CHECKING
from sqlalchemy import Column, Text
from enum import StrEnum
from modules.utils.utils_service import get_datetime_utc
from datetime import datetime
import uuid
from sqlmodel import Field, SQLModel, Relationship


if TYPE_CHECKING:
    from modules.program_kerja.program_kerja_model import ProgramKerja
    from modules.user.user_model import User
    from modules.pengawasan_temuan.pengawasan_temuan_model import PengawasanTemuan


class PengawasanStatusEnum(StrEnum):
    TERBUKA = "terbuka"
    PROSES = "proses"
    SELESAI = "selesai"


class PengawasanBase(SQLModel):
    """
    Jenis: Administratif/lapangan/keuangan
    """
    id_program_kerja: int = Field(foreign_key="program_kerja.id", nullable=False)
    id_user: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    tanggal: datetime = Field(default_factory=get_datetime_utc)
    jenis: str | None = Field(max_length=255)
    status: PengawasanStatusEnum = Field(
        default=PengawasanStatusEnum.TERBUKA, nullable=False
    )
    kesimpulan: str | None = Field(default=None, sa_column=Column(Text))


class Pengawasan(PengawasanBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    program_kerjas: list["ProgramKerja"] = Relationship(back_populates="pengawasans")
    users: list["User"] = Relationship(back_populates="pengawasans")
    pengawasan_temuans: list["PengawasanTemuan"] = Relationship(
        back_populates="pengawasans"
    )


class PengawasanCreate(PengawasanBase):
    pass


class PengawasanUpdate(SQLModel):
    """
    Jenis: Administratif/lapangan/keuangan
    """
    id_program_kerja: int | None = None
    id_user: uuid.UUID | None = None
    tanggal: datetime | None = None
    jenis: str | None = Field(max_length=255)
    status: PengawasanStatusEnum | None = None
    kesimpulan: str | None = None


class PengawasanResponse(PengawasanBase):
    id: int


class PengawasanResponses(SQLModel):
    data: list[PengawasanResponse]
    count: int


class PengawasanDetail(PengawasanResponse):
    program_kerja: ProgramKerjaResponse
    user: UserPublic
