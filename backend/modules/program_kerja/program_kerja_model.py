from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

from modules.periode_kepengurusan.periode_kepengurusan_model import (
    PeriodeKepengurusanResponse,
)
from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.anggaran.anggaran_model import Anggaran
    from modules.evaluasi.evaluasi_model import Evaluasi
    from modules.pengawasan.pengawasan_model import Pengawasan
    from modules.periode_kepengurusan.periode_kepengurusan_model import (
        PeriodeKepengurusan,
    )
    from modules.unit.unit_model import Unit


class StatusEnum(StrEnum):
    RENCANA = "rencana"
    BERJALAN = "berjalan"
    SELESAI = "selesai"
    DIBATALKAN = "dibatalkan"


class ProgramKerjaBase(SQLModel):
    id_unit: int = Field(foreign_key="unit.id", nullable=False)
    nama: str = Field(max_length=255, nullable=False)
    deskripsi: str | None = Field(default=None, sa_column=Column(Text))
    tujuan: str = Field(sa_column=Column(Text, nullable=False))
    tanggal_mulai: datetime = Field(default_factory=get_datetime_utc, nullable=False)
    tanggal_berakhir: datetime = Field(nullable=False)
    status: StatusEnum = Field(default=StatusEnum.RENCANA, nullable=False)
    indikator_keberhasilan: str | None = Field(default=None, sa_column=Column(Text))
    id_periode_kepengurusan: int = Field(
        foreign_key="periode_kepengurusan.id", nullable=False
    )


class ProgramKerja(ProgramKerjaBase, table=True):
    __tablename__ = "program_kerja"

    id: int | None = Field(default=None, primary_key=True)

    unit: "Unit" = Relationship(back_populates="program_kerja")
    periode_kepengurusan: Optional["PeriodeKepengurusan"] = Relationship(
        back_populates="program_kerja"
    )
    anggarans: list["Anggaran"] = Relationship(back_populates="program_kerja")
    evaluasis: list["Evaluasi"] = Relationship(back_populates="program_kerja")
    pengawasans: list["Pengawasan"] = Relationship(back_populates="program_kerjas")


class ProgramKerjaCreate(ProgramKerjaBase):
    pass


class ProgramKerjaUpdate(SQLModel):
    id_unit: int | None = None
    nama: str | None = Field(default=None, max_length=255)
    deskripsi: str | None = None
    tujuan: str | None = None
    tanggal_mulai: datetime | None = None
    tanggal_berakhir: datetime | None = None
    status: StatusEnum | None = None
    indikator_keberhasilan: str | None = None
    id_periode_kepengurusan: int | None = None


class ProgramKerjaResponse(ProgramKerjaBase):
    id: int


class ProgramKerjaResponses(SQLModel):
    data: list[ProgramKerjaResponse]
    count: int


class ProgramKerjaUnitOption(SQLModel):
    id: int
    nama: str


class ProgramKerjaOptions(SQLModel):
    units: list[ProgramKerjaUnitOption]
    periode_kepengurusan: list[PeriodeKepengurusanResponse]
