import uuid

from sqlmodel import Field, Relationship, SQLModel

from modules.role.role_model import Role
from modules.user.user_model import User


class UserRoleBase(SQLModel):
    id_user: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    id_role: int = Field(foreign_key="role.id", nullable=False)


class UserRole(UserRoleBase, table=True):
    __tablename__ = "user_role"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    users: "User" = Relationship(back_populates="user_roles")
    roles: "Role" = Relationship(back_populates="user_roles")


class UserRoleCreate(UserRoleBase):
    pass


class UserRoleUpdate(SQLModel):
    id_user: uuid.UUID | None = None
    id_role: int | None = None


class UserRoleResponse(UserRoleBase):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class UserRolesResponse(SQLModel):
    data: list[UserRoleResponse]
    count: int
