from typing import TYPE_CHECKING

from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.anggaran.anggaran_model import Anggaran


class AnggaranDetailBase(SQLModel):
    id_anggaran: int = Field(foreign_key="anggaran.id", nullable=False, ondelete="CASCADE")
    uraian: str = Field(sa_column=Column(Text))
    jumlah: int = Field(nullable=False)
    harga_satuan: float = Field(nullable=False)
    subtotal: float = Field(nullable=False)


class AnggaranDetail(AnggaranDetailBase, table=True):
    __tablename__ = "anggaran_detail"

    id: int | None = Field(default=None, primary_key=True)

    anggaran: Anggaran = Relationship(back_populates="anggaran_details")


class AnggaranDetailCreate(AnggaranDetailBase):
    pass


class AnggaranDetailUpdate(SQLModel):
    uraian: str | None = Field(default=None, sa_column=Column(Text))
    jumlah: int | None = None
    harga_satuan: float | None = None
    subtotal: float | None = None


class AnggaranDetailResponse(AnggaranDetailBase):
    id: int


class AnggaranDetailResponses(SQLModel):
    data: list[AnggaranDetailResponse]
    count: int
