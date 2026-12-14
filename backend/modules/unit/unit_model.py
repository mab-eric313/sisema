from typing import TYPE_CHECKING
from sqlalchemy import Column, Text
from sqlmodel import SQLModel, Field, Relationship


if TYPE_CHECKING:
    from modules.program_kerja.program_kerja_model import ProgramKerja
    from modules.keanggotaan.keanggotaan_model import Keanggotaan


class UnitBase(SQLModel):
    nama: str = Field(max_length=100, nullable=False)
    deskripsi: str | None = Field(default=None, sa_column=Column(Text, nullable=True))


class Unit(UnitBase, table=True):
    id: int = Field(default=None, primary_key=True)

    program_kerja: list["ProgramKerja"] = Relationship(back_populates="unit")
    keanggotaan: list["Keanggotaan"] = Relationship(back_populates="unit")


class UnitCreate(UnitBase):
    pass


class UnitUpdate(SQLModel):
    nama: str | None = Field(default=None, max_length=100)
    deskripsi: str | None = None


class UnitResponse(UnitBase):
    id: int


class UnitResponses(SQLModel):
    data: list[UnitResponse]
    count: int
