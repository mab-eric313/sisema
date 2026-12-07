from sqlmodel import Session, create_engine, select

from core.config import settings
from modules.manajemen_rbac import manajemen_rbac_repository as manajemen_rbac_crud
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACCreate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.role import role_repository as role_crud
from modules.role.role_model import Role, RoleCreate
from modules.role.role_model import RoleEnum as re
from modules.user import user_repository as user_crud
from modules.user.user_model import User, UserCreate
from modules.user_role import user_role_repository as user_role_crud
from modules.user_role.user_role_model import UserRole, UserRoleCreate

engine = create_engine(str(settings.DATABASE_URL), pool_pre_ping=True)

UNIQUE_ROLES: set[re] = {
    re.KASEMA,
    re.SEKJ,
    re.ASSEKJ1,
    re.ASSEKJ2,
    re.KOORLEG,
    re.KOORYUD,
}

_CRUD = [pe.CREATE, pe.READ, pe.UPDATE, pe.DELETE]
_R = [pe.READ]
_RU = [pe.READ, pe.UPDATE]
_NONE: list[pe] = []

DEFAULT_RBAC_MATRIX: dict[re, dict[mre, list[pe]]] = {
    re.ADMIN: {m: list(_CRUD) for m in mre},
    re.KASEMA: {
        mre.AKUN: list(_R),
        mre.PROKER: list(_RU),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_RU),
        mre.EVALUASI: list(_R),
        mre.PENGAWASAN: list(_R),
        mre.ASPIRASI: list(_R),
        mre.PERSIDANGAN: list(_R),
    },
    re.SEKJ: {
        mre.AKUN: list(_R),
        mre.PROKER: list(_CRUD),
        mre.REPOSITORI: list(_CRUD),
        mre.KEUANGAN: list(_CRUD),
        mre.EVALUASI: list(_R),
        mre.PENGAWASAN: list(_R),
        mre.ASPIRASI: list(_R),
        mre.PERSIDANGAN: list(_R),
    },
    re.ASSEKJ1: {
        mre.AKUN: list(_R),
        mre.PROKER: list(_CRUD),
        mre.REPOSITORI: list(_CRUD),
        mre.KEUANGAN: list(_CRUD),
        mre.EVALUASI: list(_R),
        mre.PENGAWASAN: list(_R),
        mre.ASPIRASI: list(_R),
        mre.PERSIDANGAN: list(_R),
    },
    re.ASSEKJ2: {
        mre.AKUN: list(_R),
        mre.PROKER: list(_CRUD),
        mre.REPOSITORI: list(_CRUD),
        mre.KEUANGAN: list(_CRUD),
        mre.EVALUASI: list(_R),
        mre.PENGAWASAN: list(_R),
        mre.ASPIRASI: list(_R),
        mre.PERSIDANGAN: list(_R),
    },
    re.BPI: {
        mre.AKUN: list(_R),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_CRUD),
        mre.PENGAWASAN: list(_R),
        mre.ASPIRASI: list(_R),
        mre.PERSIDANGAN: list(_R),
    },
    re.KOORLEG: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_RU),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_RU),
        mre.ASPIRASI: list(_RU),
        mre.PERSIDANGAN: list(_RU),
    },
    re.KOORYUD: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_RU),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_RU),
        mre.ASPIRASI: list(_RU),
        mre.PERSIDANGAN: list(_RU),
    },
    re.KOM1: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_CRUD),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_NONE),
        mre.ASPIRASI: list(_NONE),
        mre.PERSIDANGAN: list(_R),
    },
    re.KOM2: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_CRUD),
        mre.ASPIRASI: list(_NONE),
        mre.PERSIDANGAN: list(_NONE),
    },
    re.KOM3: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_NONE),
        mre.ASPIRASI: list(_CRUD),
        mre.PERSIDANGAN: list(_NONE),
    },
    re.KOM4: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_NONE),
        mre.ASPIRASI: list(_NONE),
        mre.PERSIDANGAN: list(_CRUD),
    },
    re.BMIP: {
        mre.AKUN: list(_NONE),
        mre.PROKER: list(_R),
        mre.REPOSITORI: list(_R),
        mre.KEUANGAN: list(_R),
        mre.EVALUASI: list(_NONE),
        mre.PENGAWASAN: list(_NONE),
        mre.ASPIRASI: list(_NONE),
        mre.PERSIDANGAN: list(_NONE),
    },
}


class NotFoundError(Exception):
    def __init__(self, entity: str, message: str = "not found") -> None:
        self.entity = entity
        super().__init__(f"{entity} {message}")


def init_roles(session: Session) -> dict[re, Role]:
    roles_dict: dict[re, Role] = {}
    for role_enum in re:
        is_unique = role_enum in UNIQUE_ROLES
        existing_role = session.exec(
            select(Role).where(Role.nama == role_enum.value)
        ).first()
        if not existing_role:
            role_in = RoleCreate(nama=role_enum.value, is_unique=is_unique)
            existing_role = role_crud.create(session=session, role_create=role_in)
        elif existing_role.is_unique != is_unique:
            existing_role.is_unique = is_unique
            session.add(existing_role)
            session.commit()
            session.refresh(existing_role)
        roles_dict[role_enum] = existing_role
    return roles_dict


def init_manajemen_rbac(session: Session, roles_dict: dict[re, Role]) -> None:
    for role_enum, modules_map in DEFAULT_RBAC_MATRIX.items():
        role_obj = roles_dict.get(role_enum)
        if not role_obj or role_obj.id is None:
            continue

        for manajemen, permissions in modules_map.items():
            existing = session.exec(
                select(ManajemenRBAC).where(
                    ManajemenRBAC.id_role == role_obj.id,
                    ManajemenRBAC.nama == manajemen.value,
                )
            ).first()
            if existing:
                continue

            manajemen_rbac_in = ManajemenRBACCreate(
                nama=manajemen,
                id_role=role_obj.id,
                permission=permissions,
            )
            manajemen_rbac_crud.create(
                session=session, manajemen_rbac_create=manajemen_rbac_in
            )


def init_db(session: Session) -> None:
    roles_dict = init_roles(session)
    init_manajemen_rbac(session, roles_dict)

    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    admin_role = roles_dict.get(re.ADMIN)

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
            id_role=admin_role.id if admin_role else None,
        )
        user = user_crud.create_user(session=session, user_create=user_in)
    elif admin_role and admin_role.id is not None:
        user_role = session.exec(
            select(UserRole).where(
                UserRole.id_user == user.id,
                UserRole.id_role == admin_role.id,
            )
        ).first()
        if not user_role:
            user_role_crud.create(
                session=session,
                user_role_in=UserRoleCreate(id_user=user.id, id_role=admin_role.id),
            )
