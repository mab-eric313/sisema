from enum import StrEnum
from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import Column, Text
from sqlmodel import SQLModel, Field, Relationship

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.user.user_model import User
    from modules.repositori.repositori_model import Repositori
    from modules.program_kerja.program_kerja_model import ProgramKerja


class StatusAnggaran(StrEnum):
    DIAJUKAN = "diajukan"
    DISETUJUI = "disetujui"
    DITOLAK = "ditolak"


class JenisTransaksi(StrEnum):
    PEMASUKAN = "pemasukan"
    PENGELUARAN = "pengeluaran"


class AnggaranBase(SQLModel):
    id_program_kerja: int = Field(foreign_key="programkerja.id", nullable=False)
    tahun_anggaran: int = Field(nullable=False)
    total_anggaran: float = Field(nullable=False)
    status: StatusAnggaran = Field(default=StatusAnggaran.DIAJUKAN, nullable=False)
    approved_by: uuid.UUID | None = Field(default=None, foreign_key="user.id", nullable=True)
    approved_at: datetime | None = None


class Anggaran(AnggaranBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    user: "User" = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[Anggaran.approved_by]"}
    )
    program_kerja: "ProgramKerja" = Relationship(back_populates="anggarans")
    anggaran_details: list["AnggaranDetail"] = Relationship(
        back_populates="anggaran", cascade_delete=True
    )
    transaksi_keuangans: list["TransaksiKeuangan"] = Relationship(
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


class AnggaranDetailBase(SQLModel):
    id_anggaran: int = Field(foreign_key="anggaran.id", nullable=False, ondelete="CASCADE")
    uraian: str = Field(sa_column=Column(Text))
    jumlah: int = Field(nullable=False)
    harga_satuan: float = Field(nullable=False)
    subtotal: float = Field(nullable=False)


class AnggaranDetail(AnggaranDetailBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    anggaran: "Anggaran" = Relationship(back_populates="anggaran_details")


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


class TransaksiKeuanganBase(SQLModel):
    id_anggaran: int = Field(foreign_key="anggaran.id", nullable=False)
    tanggal: datetime = Field(nullable=False)
    jenis: JenisTransaksi = Field(nullable=False)
    nominal: float = Field(nullable=False)
    keterangan: str | None = Field(default=None, sa_column=Column(Text))
    id_bukti_dokumen: uuid.UUID = Field(foreign_key="repositori.id", nullable=False)


class TransaksiKeuangan(TransaksiKeuanganBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    anggaran: "Anggaran" = Relationship(back_populates="transaksi_keuangans")
    bukti_dokumen: "Repositori" = Relationship(back_populates="transaksi_keuangans")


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
