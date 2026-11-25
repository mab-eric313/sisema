from fastapi import HTTPException
from modules.user_role.user_role_model import UserRoleCreate
from sqlmodel import Session, create_engine, select

from core.config import settings
from modules.role.role_model import RoleEnum, RoleCreate, Role
from modules.user import user_repository as user_crud
from modules.role import role_repository as role_crud
from modules.user.user_model import User, UserCreate
from modules.user_role.user_role_model import UserRole
from modules.user_role import user_role_repository as user_role_crud

engine = create_engine(str(settings.DATABASE_URL), pool_pre_ping=True)

class NotFoundError(Exception):
    def __init__(self, entity: str, message="not found"):
        self.entity = entity
        super().__init__(f"{entity} {message}")

# make sure all SQLModel models are imported (app.models) before initializing DB
# otherwise, SQLModel might fail to initialize relationships properly
# for more details: https://github.com/fastapi/full-stack-fastapi-template/issues/28


def init_db(session: Session) -> None:
    # Tables should be created with Alembic migrations
    # But if you don't want to use migrations, create
    # the tables un-commenting the next lines
    # from sqlmodel import SQLModel

    # This works because the models are already imported and registered from app.models
    # SQLModel.metadata.create_all(engine)

    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    role = session.exec(
        select(Role).where(Role.nama == RoleEnum.ADMIN)
    ).first()

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
        )
        user = user_crud.create_user(session=session, user_create=user_in)

    if not role:
        role_in = RoleCreate(nama=RoleEnum.ADMIN, is_unique=True)
        role = role_crud.create(session=session, role_create=role_in)

    if user and role:
        user_role = session.exec(
            select(UserRole).where(
                UserRole.id_user == user.id and UserRole.id_role == role.id
            )
        ).first()

        if not user_role:
            if type(role.id) == int:
                user_role_in=UserRoleCreate(id_user=user.id, id_role=role.id)
                user_role_crud.create(session=session, user_role_in=user_role_in)
            else:
                raise NotFoundError(entity="UserRole")
