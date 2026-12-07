from enum import StrEnum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBAC
    from modules.user_role.user_role_model import UserRole


class RoleEnum(StrEnum):
    ADMIN = "ADMIN"
    KASEMA = "KASEMA"
    SEKJ = "SEKJ"
    ASSEKJ1 = "ASSEKJ1"
    ASSEKJ2 = "ASSEKJ2"
    BPI = "BPI"
    KOORLEG = "KOORLEG"
    KOORYUD = "KOORYUD"
    KOM1 = "KOM1"
    KOM2 = "KOM2"
    KOM3 = "KOM3"
    KOM4 = "KOM4"
    BMIP = "BMIP"


class RoleBase(SQLModel):
    nama: str = Field(min_length=1, max_length=45)
    is_unique: bool = False


class Role(RoleBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    user_roles: list["UserRole"] = Relationship(back_populates="roles")
    manajemen_rbacs: list["ManajemenRBAC"] = Relationship(back_populates="role")


class RoleCreate(RoleBase):
    pass


class RoleUpdate(SQLModel):
    nama: str | None = Field(default=None, min_length=1, max_length=45)
    is_unique: bool | None = None


class RoleResponse(RoleBase):
    id: int


class RolesResponse(SQLModel):
    data: list[RoleResponse]
    count: int
