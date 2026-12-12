from typing import TYPE_CHECKING
from sqlalchemy import Column, Text
from sqlmodel import SQLModel, Field, Relationship


# if TYPE_CHECKING:
#     from modules.keanggotaan.keanggotaan_model import Keanggotaan


class JabatanBase(SQLModel):
    nama: str = Field(max_length=100, nullable=False)
    deskripsi: str | None = Field(default=None, sa_column=Column(Text, nullable=True))


class Jabatan(JabatanBase, table=True):
    id: int = Field(default=None, primary_key=True)

    # keanggotaan: "Keanggotaan" = Relationship(back_populates="jabatan")


class JabatanCreate(JabatanBase):
    pass


class JabatanUpdate(SQLModel):
    nama: str | None = Field(default=None, max_length=100)
    deskripsi: str | None = None


class JabatanResponse(JabatanBase):
    id: int


class JabatanResponses(SQLModel):
    data: list[JabatanResponse]
    count: int

