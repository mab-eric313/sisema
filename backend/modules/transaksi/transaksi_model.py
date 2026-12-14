import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.anggaran.anggaran_model import Anggaran
    from modules.repositori.repositori_model import Repositori


class JenisTransaksi(StrEnum):
    PEMASUKAN = "pemasukan"
    PENGELUARAN = "pengeluaran"


class TransaksiKeuanganBase(SQLModel):
    id_anggaran: int = Field(foreign_key="anggaran.id", nullable=False)
    tanggal: datetime = Field(nullable=False)
    jenis: JenisTransaksi = Field(nullable=False)
    nominal: float = Field(nullable=False)
    keterangan: str | None = Field(default=None, sa_column=Column(Text))
    id_bukti_dokumen: uuid.UUID = Field(foreign_key="repositori.id", nullable=False)


class TransaksiKeuangan(TransaksiKeuanganBase, table=True):
    __tablename__ = "transaksi_keuangan"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    anggaran: Anggaran = Relationship(back_populates="transaksi_keuangans")
    bukti_dokumen: Repositori = Relationship(back_populates="transaksi_keuangans")


class TransaksiKeuanganCreate(TransaksiKeuanganBase):
    pass


class TransaksiKeuanganUpdate(SQLModel):
    tanggal: datetime | None = None
    jenis: JenisTransaksi | None = None
    nominal: float | None = None
    keterangan: str | None = None
    id_bukti_dokumen: uuid.UUID | None = None


class TransaksiKeuanganResponse(TransaksiKeuanganBase):
    id: int
    created_at: datetime


class TransaksiKeuanganResponses(SQLModel):
    data: list[TransaksiKeuanganResponse]
    count: int
