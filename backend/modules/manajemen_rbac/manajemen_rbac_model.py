from typing import TYPE_CHECKING
from sqlalchemy.dialects.postgresql import ARRAY, ENUM as PG_ENUM
from sqlmodel import SQLModel, Field, Column, Relationship
from enum import StrEnum

if TYPE_CHECKING:
    from modules.role.role_model import Role


class ManajemenRBACEnum(StrEnum):
    AKUN        = "AKUN"
    PROKER      = "PROGRAM_KERJA"
    REPOSITORI  = "REPOSITORI_DOKUMEN"
    KEUANGAN    = "KEUANGAN"
    EVALUASI    = "EVALUASI"
    PENGAWASAN  = "PENGAWASAN"
    ASPIRASI    = "ASPIRASI"
    PERSIDANGAN = "PERSIDANGAN"


class PermissionEnum(StrEnum):
    CREATE = "CREATE"
    READ   = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"


class ManajemenRBACBase(SQLModel):
    nama: str = Field(max_length=45)
    id_role: int = Field(foreign_key="role.id", nullable=False)
    permission: list[PermissionEnum] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(
                PG_ENUM(PermissionEnum, name="permission_enum", create_type=True)
            ), 
            nullable=False,
            server_default="{}",
        )
    )


class ManajemenRBAC(ManajemenRBACBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    role: "Role" = Relationship(back_populates="manajemen_rbacs")


class ManajemenRBACCreate(ManajemenRBACBase):
    pass


class ManajemenRBACUpdate(SQLModel):
    nama: str = Field(max_length=45)
    id_role: int = Field(foreign_key="role.id", nullable=False)
    permission: list[PermissionEnum] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(PG_ENUM(PermissionEnum, name="permission_enum", create_type=True)), 
            nullable=False,
            server_default="{}",
        )
    )


class ManajemenRBACResponse(ManajemenRBACBase):
    id: int | None = Field(default=None, primary_key=True)


class ManajemenRBACResponses(SQLModel):
    data: list[ManajemenRBACResponse]
    count: int
