from modules.repositori_versi.repositori_versi_model import RepositoriVersiPublic
from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlmodel import SQLModel, Field, Relationship

from modules.utils.utils_service import get_datetime_utc


if TYPE_CHECKING:
    from modules.repositori_versi.repositori_versi_model import RepositoriVersi
    from modules.keuangan.keuangan_model import TransaksiKeuangan


class RepositoriForm(SQLModel):
    nama_dokumen: str
    jenis_dokumen: str

    nama_file: str
    versi: int


class RepositoriFormUpdate(SQLModel):
    nama_dokumen: str | None = None
    jenis_dokumen: str | None = None

    nama_file: str | None = None
    versi: int | None = None


class RepositoriFormResponse(RepositoriForm):
    link_file: str
    id_uploaded_by: uuid.UUID


class RepositoriBase(SQLModel):
    nama_dokumen: str = Field(max_length=255)
    jenis_dokumen: str = Field(max_length=255)


class Repositori(RepositoriBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    repositori_versis: list["RepositoriVersi"] = Relationship(
        back_populates="repositori", cascade_delete=True
    )
    transaksi_keuangans: list["TransaksiKeuangan"] = Relationship(
        back_populates="bukti_dokumen"
    )


class RepositoriCreate(RepositoriBase):
    # TODO(LOW): Add created_at
    pass


class RepositoriUpdate(SQLModel):
    nama_dokumen: str | None = Field(default=None, max_length=255)
    jenis_dokumen: str | None = Field(default=None, max_length=255)

    
class RepositoriResponse(RepositoriBase):
    id: uuid.UUID
    created_at: datetime


class RepositoriResponses(SQLModel):
    data: list[RepositoriResponse]
    count: int


class RepositoriWithVersiResponse(RepositoriBase):
    id: uuid.UUID
    data: list[RepositoriVersiPublic]
