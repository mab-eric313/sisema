from sqlmodel import Session

from modules.role import role_repository as role_crud
from modules.role.role_model import RoleEnum as re, RoleCreate


def create_roles(session: Session):
    roles = [
        RoleCreate(nama=re.ADMIN  , is_unique=True),
        RoleCreate(nama=re.KASEMA , is_unique=True),
        RoleCreate(nama=re.SEKJ   , is_unique=True),
        RoleCreate(nama=re.ASSEKJ1, is_unique=True),
        RoleCreate(nama=re.ASSEKJ2, is_unique=True),
        RoleCreate(nama=re.BPI    , is_unique=True),
        RoleCreate(nama=re.KOORLEG, is_unique=True),
        RoleCreate(nama=re.KOM1   , is_unique=True),
        RoleCreate(nama=re.KOM2   , is_unique=True),
        RoleCreate(nama=re.KOM3   , is_unique=True),
        RoleCreate(nama=re.KOM4   , is_unique=True),
        RoleCreate(nama=re.BMIP   , is_unique=True),
    ]

    for role in roles:
        role_crud.create(session=session, role_create=role)


def create_manajemen_rbacs(session: Session):
    # manajemen_rbacs = [
    #     ManajemenRBACCreate(nama=mre.AKUN, id_role= , permission=
    # ]
    pass

