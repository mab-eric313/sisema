import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.anggaran_detail.anggaran_detail_model import AnggaranDetail
    from modules.keuangan.keuangan_model import TransaksiKeuangan
    from modules.program_kerja.program_kerja_model import ProgramKerja
    from modules.user.user_model import User


class StatusAnggaran(StrEnum):
    DIAJUKAN = "diajukan"
    DISETUJUI = "disetujui"
    DITOLAK = "ditolak"


class AnggaranBase(SQLModel):
    id_program_kerja: int = Field(foreign_key="program_kerja.id", nullable=False)
    tahun_anggaran: int = Field(nullable=False)
    total_anggaran: float = Field(nullable=False)
    status: StatusAnggaran = Field(default=StatusAnggaran.DIAJUKAN, nullable=False)
    approved_by: uuid.UUID | None = Field(default=None, foreign_key="user.id", nullable=True)
    approved_at: datetime | None = None


class Anggaran(AnggaranBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    user: User = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[Anggaran.approved_by]"}
    )
    program_kerja: ProgramKerja = Relationship(back_populates="anggarans")
    anggaran_details: list[AnggaranDetail] = Relationship(
        back_populates="anggaran", cascade_delete=True
    )
    transaksi_keuangans: list[TransaksiKeuangan] = Relationship(
        back_populates="anggaran"
    )


class AnggaranCreate(AnggaranBase):
    pass


class AnggaranUpdate(SQLModel):
    id_program_kerja: int | None = None
    tahun_anggaran: int | None = None
    total_anggaran: float | None = None
    status: StatusAnggaran | None = None
    approved_by: uuid.UUID | None = None
    approved_at: datetime | None = None


class AnggaranResponse(AnggaranBase):
    id: int
    created_at: datetime


class AnggaranResponses(SQLModel):
    data: list[AnggaranResponse]
    count: int
