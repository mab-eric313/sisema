import uuid
from sqlmodel import SQLModel, Field, Relationship

from modules.user.user_model import User
from modules.role.role_model import Role


class UserRoleBase(SQLModel):
    id_user: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    id_role: int = Field(foreign_key="role.id", nullable=False)
    

class UserRole(UserRoleBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    users: list["User"] = Relationship(back_populates="user_roles")
    roles: list["Role"] = Relationship(back_populates="user_roles")


class UserRoleCreate(UserRoleBase):
    pass


class UserRoleUpdate(SQLModel):
    id_user: uuid.UUID | None = Field(foreign_key="user.id", nullable=False)
    id_role: int | None = Field(foreign_key="role.id", nullable=False)


class UserRoleResponse(UserRoleBase):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class UserRolesResponse(SQLModel):
    data: list[UserRoleResponse]
    count: int
