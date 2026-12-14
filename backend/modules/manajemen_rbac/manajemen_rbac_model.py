from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import ENUM as PG_ENUM
from sqlmodel import Column, Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.role.role_model import Role


class ManajemenRBACEnum(StrEnum):
    AKUN = "AKUN"
    PROKER = "PROGRAM_KERJA"
    REPOSITORI = "REPOSITORI_DOKUMEN"
    KEUANGAN = "KEUANGAN"
    EVALUASI = "EVALUASI"
    PENGAWASAN = "PENGAWASAN"
    ASPIRASI = "ASPIRASI"
    PERSIDANGAN = "PERSIDANGAN"


class PermissionEnum(StrEnum):
    CREATE = "CREATE"
    READ = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"


class ManajemenRBACBase(SQLModel):
    nama: str = Field(max_length=45)
    id_role: int
    permission: list[PermissionEnum] = Field(default_factory=list)


class ManajemenRBAC(ManajemenRBACBase, table=True):
    __tablename__ = "manajemen_rbac"

    id: int | None = Field(default=None, primary_key=True)
    id_role: int = Field(foreign_key="role.id", nullable=False)
    permission: list[PermissionEnum] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(PG_ENUM(PermissionEnum, name="permission_enum", create_type=True)),
            nullable=False,
            server_default="{}",
        ),
    )

    role: "Role" = Relationship(back_populates="manajemen_rbacs")


class ManajemenRBACCreate(SQLModel):
    nama: ManajemenRBACEnum
    id_role: int
    permission: list[PermissionEnum] = Field(default_factory=list)


class ManajemenRBACUpdate(SQLModel):
    nama: ManajemenRBACEnum | None = None
    id_role: int | None = None
    permission: list[PermissionEnum] | None = None


class ManajemenRBACResponse(ManajemenRBACBase):
    id: int
    role_nama: str | None = None


class ManajemenRBACResponses(SQLModel):
    data: list[ManajemenRBACResponse]
    count: int
