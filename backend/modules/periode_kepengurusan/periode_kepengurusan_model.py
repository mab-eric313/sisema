from modules.utils.utils_service import get_current_year, get_next_year
from datetime import datetime, UTC
from typing import TYPE_CHECKING
from sqlalchemy import Column, Text
from sqlmodel import SQLModel, Field, Relationship


if TYPE_CHECKING:
    from modules.keanggotaan.keanggotaan_model import Keanggotaan
    from modules.program_kerja.program_kerja_model import ProgramKerja


class PeriodeKepengurusanBase(SQLModel):
    tahun_mulai: int = Field(default_factory=get_current_year)
    tahun_berakhir: int = Field(default_factory=get_next_year)


class PeriodeKepengurusan(PeriodeKepengurusanBase, table=True):
    __tablename__ = "periode_kepengurusan"

    id: int = Field(default=None, primary_key=True)

    program_kerja: list["ProgramKerja"] = Relationship(
        back_populates="periode_kepengurusan"
    )
    keanggotaan: list["Keanggotaan"] = Relationship(
        back_populates="periode_kepengurusan"
    )


class PeriodeKepengurusanCreate(PeriodeKepengurusanBase):
    pass


class PeriodeKepengurusanUpdate(SQLModel):
    tahun_mulai: int | None = Field(default=None)
    tahun_berakhir: int = Field(default=None)


class PeriodeKepengurusanResponse(PeriodeKepengurusanBase):
    id: int


class PeriodeKepengurusanResponses(SQLModel):
    data: list[PeriodeKepengurusanResponse]
    count: int
