from typing import TYPE_CHECKING
from sqlalchemy import Column, Text
from enum import StrEnum
from modules.utils.utils_service import get_datetime_utc
from datetime import datetime
import uuid
from sqlmodel import Field, SQLModel, Relationship


if TYPE_CHECKING:
    from modules.pengawasan.pengawasan_model import Pengawasan


class TemuanTingkatEnum(StrEnum):
    RENDAH = "rendah"
    SEDANG = "sedang"
    TINGGI = "tinggi"


class StatusTindakLanjutEnum(StrEnum):
    BELUM = "belum",
    PROSES = "proses"
    SELESAI = "selesai"


class PengawasanTemuanBase(SQLModel):
    id_pengawasan: int = Field(foreign_key="pengawasan.id", nullable=False)
    uraian: str = Field(sa_column=Column(Text))
    tingkat: TemuanTingkatEnum = Field(default=TemuanTingkatEnum.RENDAH, nullable=False)
    rekomendasi: str | None = Field(default=None, sa_column=Column(Text))
    status_tindak_lanjut: StatusTindakLanjutEnum = Field(
        default=StatusTindakLanjutEnum.BELUM, nullable=False
    )
    tindak_lanjut: str | None = Field(default=None, sa_column=Column(Text))


class PengawasanTemuan(PengawasanTemuanBase, table=True):
    __tablename__ = "pengawasan_temuan"

    id: int | None = Field(default=None, primary_key=True)

    pengawasans: list["Pengawasan"] = Relationship(back_populates="pengawasan_temuans")


class PengawasanTemuanCreate(PengawasanTemuanBase):
    pass


class PengawasanTemuanUpdate(SQLModel):
    id_pengawasan: int | None = None
    uraian: str | None = None
    tingkat: TemuanTingkatEnum | None = None
    rekomendasi: str | None = None
    status_tindak_lanjut: StatusTindakLanjutEnum | None = None
    tindak_lanjut: str | None = None


class PengawasanTemuanResponse(PengawasanTemuanBase):
    id: int


class PengawasanTemuanResponses(SQLModel):
    data: list[PengawasanTemuanResponse]
    count: int

