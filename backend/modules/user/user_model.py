import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, EmailStr
from sqlmodel import Field, Relationship, SQLModel

from modules.role.role_model import RoleResponse
from modules.utils.utils_service import get_datetime_utc

if TYPE_CHECKING:
    from modules.anggaran.anggaran_model import Anggaran
    from modules.evaluasi.evaluasi_model import Evaluasi
    from modules.item.item_model import Item
    from modules.keanggotaan.keanggotaan_model import Keanggotaan
    from modules.pengawasan.pengawasan_model import Pengawasan
    from modules.persidangan.persidangan_model import Persidangan
    from modules.repositori_versi.repositori_versi_model import RepositoriVersi
    from modules.user_role.user_role_model import UserRole


class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    full_name: str | None = Field(default=None, max_length=255)
    is_active: bool = True
    is_superuser: bool = False


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)
    id_role: int | None = None


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    id_role: int | None = None


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Database model, database table inferred from class name
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(default_factory=get_datetime_utc)

    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)
    repositori_versis: list["RepositoriVersi"] = Relationship(back_populates="user")
    user_roles: list["UserRole"] = Relationship(
        back_populates="users", cascade_delete=True
    )
    keanggotaan: list["Keanggotaan"] = Relationship(back_populates="user")
    anggarans: list["Anggaran"] = Relationship(back_populates="user")  # type: ignore
    evaluasis: list["Evaluasi"] = Relationship(back_populates="user")  # type: ignore
    pengawasans: list["Pengawasan"] = Relationship(back_populates="users")
    persidangans: list["Persidangan"] = Relationship(back_populates="users")


# Properties to return via API, id is always required
class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None
    role: RoleResponse | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


class PrivateUserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    is_verified: bool = False
