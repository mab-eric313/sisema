from sqlmodel import Session, create_engine, select

from core.config import settings
from modules.role.role_model import RoleEnum as re, RoleCreate, Role
from modules.user import user_repository as user_crud
from modules.role import role_repository as role_crud
from modules.user.user_model import User, UserCreate
from modules.user_role.user_role_model import UserRole
from modules.user_role import user_role_repository as user_role_crud
from modules.user_role.user_role_model import UserRoleCreate
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC, 
    ManajemenRBACCreate, 
    ManajemenRBACEnum as mre,
    PermissionEnum as pe
)
from modules.manajemen_rbac import manajemen_rbac_repository as manajemen_rbac_crud

engine = create_engine(str(settings.DATABASE_URL), pool_pre_ping=True)

class NotFoundError(Exception):
    def __init__(self, entity: str, message="not found"):
        self.entity = entity
        super().__init__(f"{entity} {message}")

# make sure all SQLModel models are imported (app.models) before initializing DB
# otherwise, SQLModel might fail to initialize relationships properly
# for more details: https://github.com/fastapi/full-stack-fastapi-template/issues/28


def init_roles(session: Session) -> None:
    for role in re:
        select_role = session.exec(select(Role).where(Role.nama == role)).first()
        if not select_role:
            role_in = RoleCreate(
                nama=role, 
                is_unique=True
            )
            if role_crud.create(session=session, role_create=role_in):
                print(f"Create {role} role")
            else:
                print(f"Failed to create {role} role")


def init_manajemen_rbac(session: Session) -> None:
    roles_dict = {}
    for role in re:
        query = session.exec(select(Role).where(Role.nama == role)).first()
        if query and query.id is not None:
            roles_dict.update({role: query})

    crud = [pe.CREATE, pe.READ, pe.UPDATE, pe.DELETE]
    for manajemen in mre:
        if manajemen == mre.AKUN:
            continue

        admin = ManajemenRBACCreate(
                nama=manajemen, 
                id_role=roles_dict[re.ADMIN].id, # type: ignore
                permission = crud
        )
        create_manajemen = manajemen_rbac_crud.create(
            session=session, manajemen_rbac_create=admin
        )
        if create_manajemen:
            print(f"Create {manajemen} manajemen")
    # manajemen_rbac_in = ManajemenRBACCreate(
    #     nama=mre.AKUN, id_role=role.id, permission=[
    #         pe.CREATE, pe.READ, pe.UPDATE, pe.DELETE
    #     ]
    # )
    # manajemen_rbac_crud.create(
    #     session=session, manajemen_rbac_create=manajemen_rbac_in
    # )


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
        select(Role).where(Role.nama == re.ADMIN)
    ).first()
    manajemen_rbac = session.exec(
        select(ManajemenRBAC).where(ManajemenRBAC.nama == mre.AKUN)
    ).first()

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
        )
        user = user_crud.create_user(session=session, user_create=user_in)

    if not role:
        role_in = RoleCreate(
            nama=re.ADMIN, 
            is_unique=True
        )
        role = role_crud.create(session=session, role_create=role_in)

    if user and role:
        user_role = session.exec(
            select(UserRole).where(
                UserRole.id_user == user.id, UserRole.id_role == role.id
            )
        ).first()

        if not user_role:
            if type(role.id) == int:
                user_role_in=UserRoleCreate(id_user=user.id, id_role=role.id)
                user_role_crud.create(session=session, user_role_in=user_role_in)
            else:
                raise NotFoundError(entity="UserRole")

    if not manajemen_rbac:
        if type(role.id) == int:
            manajemen_rbac_in = ManajemenRBACCreate(
                nama=mre.AKUN, id_role=role.id, permission=[
                    pe.CREATE, pe.READ, pe.UPDATE, pe.DELETE
                ]
            )
            manajemen_rbac_crud.create(
                session=session, manajemen_rbac_create=manajemen_rbac_in
            )
        else:
            raise NotFoundError(entity="ManajemenRBAC")

    init_roles(session)
    init_manajemen_rbac(session)
