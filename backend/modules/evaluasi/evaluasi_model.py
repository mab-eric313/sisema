from enum import StrEnum
from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import Column, Text
from sqlmodel import SQLModel, Field, Relationship

from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.user.user_model import User
    from modules.program_kerja.program_kerja_model import ProgramKerja


class StatusEvaluasi(StrEnum):
    DRAFT = "draft"
    FINAL = "final"


class NilaiEvaluasi(StrEnum):
    SANGAT_BAIK = "sangat_baik"
    BAIK = "baik"
    CUKUP = "cukup"
    KURANG = "kurang"
    SANGAT_KURANG = "sangat_kurang"


class EvaluasiBase(SQLModel):
    id_program_kerja: int = Field(foreign_key="program_kerja.id", nullable=False)
    id_user: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    tanggal: datetime = Field(nullable=False)
    capaian: str = Field(sa_column=Column(Text))
    kendala: str | None = Field(default=None, sa_column=Column(Text))
    rekomendasi: str | None = Field(default=None, sa_column=Column(Text))
    nilai: NilaiEvaluasi = Field(nullable=False)
    status: StatusEvaluasi = Field(default=StatusEvaluasi.DRAFT, nullable=False)


class Evaluasi(EvaluasiBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    user: "User" = Relationship()
    program_kerja: "ProgramKerja" = Relationship(back_populates="evaluasis")


class EvaluasiCreate(EvaluasiBase):
    pass


class EvaluasiUpdate(SQLModel):
    capaian: str | None = Field(default=None, sa_column=Column(Text))
    kendala: str | None = Field(default=None, sa_column=Column(Text))
    rekomendasi: str | None = Field(default=None, sa_column=Column(Text))
    nilai: NilaiEvaluasi | None = None
    status: StatusEvaluasi | None = None


class EvaluasiResponse(EvaluasiBase):
    id: int
    created_at: datetime


class EvaluasiResponses(SQLModel):
    data: list[EvaluasiResponse]
    count: int
