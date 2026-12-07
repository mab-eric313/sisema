from sqlmodel import Session, col, func, select

from modules.models import Message
from modules.role.role_model import (
    Role,
    RoleCreate,
    RoleResponse,
    RolesResponse,
    RoleUpdate,
)


def create(*, session: Session, role_create: RoleCreate) -> Role:
    data = Role.model_validate(role_create)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session, skip: int = 0, limit: int = 100) -> RolesResponse:
    count_statement = select(func.count()).select_from(Role)
    count = session.exec(count_statement).one()
    statement = select(Role).order_by(col(Role.id).asc()).offset(skip).limit(limit)
    rows = session.exec(statement).all()

    roles = [RoleResponse.model_validate(role) for role in rows]
    return RolesResponse(data=roles, count=count)


def read_one(*, session: Session, id: int) -> Role | None:
    return session.get(Role, id)


def get_by_nama(*, session: Session, nama: str) -> Role | None:
    statement = select(Role).where(func.lower(Role.nama) == nama.strip().lower())
    return session.exec(statement).first()


def update(*, session: Session, db_role: Role, role_update: RoleUpdate) -> Role:
    data = role_update.model_dump(exclude_unset=True, exclude_none=True)

    db_role.sqlmodel_update(data)

    session.add(db_role)
    session.commit()
    session.refresh(db_role)

    return db_role


def delete(*, session: Session, role: Role) -> Message:
    session.delete(role)
    session.commit()

    return Message(message="Role deleted successfully")
