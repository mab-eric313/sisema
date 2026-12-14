from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.aspirasi.aspirasi_model import Aspirasi


class AspirasiTindakLanjutBase(SQLModel):
    id_aspirasi: int = Field(foreign_key="aspirasi.id", nullable=False, ondelete="CASCADE")
    tanggal: datetime = Field(nullable=False)
    tindakan: str = Field(sa_column=Column(Text, nullable=False))
    hasil: str | None = Field(default=None, sa_column=Column(Text))


class AspirasiTindakLanjut(AspirasiTindakLanjutBase, table=True):
    __tablename__ = "aspirasi_tindak_lanjut"

    id: int | None = Field(default=None, primary_key=True)
    aspirasi: "Aspirasi" = Relationship(back_populates="aspirasi_tindak_lanjuts")


class AspirasiTindakLanjutCreate(SQLModel):
    tanggal: datetime
    tindakan: str
    hasil: str | None = None


class AspirasiTindakLanjutUpdate(SQLModel):
    tanggal: datetime | None = None
    tindakan: str | None = None
    hasil: str | None = None


class AspirasiTindakLanjutResponse(AspirasiTindakLanjutBase):
    id: int


class AspirasiTindakLanjutResponses(SQLModel):
    data: list[AspirasiTindakLanjutResponse]
    count: int
