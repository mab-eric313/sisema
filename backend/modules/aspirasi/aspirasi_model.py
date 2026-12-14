from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import AspirasiTindakLanjut


class ProdiAspirasi(StrEnum):
    MAGISTER_MANAJEMEN = "magister_manajemen"
    AKUNTANSI = "akuntansi"
    MANAJEMEN_BISNIS_ISLAM = "manajemen_bisnis_islam"
    MANAJEMEN = "manajemen"
    MANAJEMEN_REKAYASA = "manajemen_rekayasa"
    TEKNIK_KIMIA = "teknik_kimia"
    TEKNIK_LOGISTIK = "teknik_logistik"
    TEKNOLOGI_AGROINDUSTRI = "teknologi_agroindustri"
    DKV = "dkv"
    INFORMATIKA = "informatika"
    SISTEM_INFORMASI = "sistem_informasi"


class StatusAspirasi(StrEnum):
    MASUK = "masuk"
    DIVERIFIKASI = "diverifikasi"
    DIPROSES = "diproses"
    SELESAI = "selesai"
    DITOLAK = "ditolak"


class PrioritasAspirasi(StrEnum):
    RENDAH = "rendah"
    SEDANG = "sedang"
    TINGGI = "tinggi"


class AspirasiBase(SQLModel):
    judul: str = Field(max_length=255, nullable=False)
    link_form: str | None = Field(default=None, sa_column=Column(Text))
    nama_lengkap: str | None = Field(default=None, max_length=45)
    prodi: ProdiAspirasi | None = None
    nim: str | None = Field(default=None, max_length=30)
    anonim: bool = Field(default=True, nullable=False)
    kategori: str | None = Field(default=None, max_length=255)
    tanggal_masuk: datetime = Field(default_factory=get_datetime_utc, nullable=False)
    status: StatusAspirasi = Field(default=StatusAspirasi.MASUK, nullable=False)
    prioritas: PrioritasAspirasi = Field(default=PrioritasAspirasi.SEDANG, nullable=False)
    id_periode_kepengurusan: int | None = Field(default=None, nullable=True)


class Aspirasi(AspirasiBase, table=True):
    __tablename__ = "aspirasi"

    id: int | None = Field(default=None, primary_key=True)
    id_periode_kepengurusan: int | None = Field(
        default=None, foreign_key="periode_kepengurusan.id", nullable=True
    )
    aspirasi_tindak_lanjuts: list["AspirasiTindakLanjut"] = Relationship(
        back_populates="aspirasi", cascade_delete=True
    )


class AspirasiCreate(AspirasiBase):
    pass


class AspirasiUpdate(SQLModel):
    judul: str | None = Field(default=None, max_length=255)
    link_form: str | None = Field(default=None, sa_column=Column(Text))
    nama_lengkap: str | None = Field(default=None, max_length=45)
    prodi: ProdiAspirasi | None = None
    nim: str | None = Field(default=None, max_length=30)
    anonim: bool | None = None
    kategori: str | None = Field(default=None, max_length=255)
    status: StatusAspirasi | None = None
    prioritas: PrioritasAspirasi | None = None
    id_periode_kepengurusan: int | None = None


class AspirasiResponse(SQLModel):
    id: int
    judul: str
    link_form: str | None
    nama_lengkap: str | None
    prodi: ProdiAspirasi | None
    nim: str | None
    anonim: bool
    kategori: str | None
    tanggal_masuk: datetime
    status: StatusAspirasi
    prioritas: PrioritasAspirasi
    id_periode_kepengurusan: int | None

    @classmethod
    def from_aspirasi(cls, aspirasi: Aspirasi) -> "AspirasiResponse":
        data = aspirasi.model_dump()
        if aspirasi.anonim:
            data["nama_lengkap"] = None
            data["prodi"] = None
            data["nim"] = None
        return cls.model_validate(data)


class AspirasiResponses(SQLModel):
    data: list[AspirasiResponse]
    count: int
