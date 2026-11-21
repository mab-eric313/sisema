from typing import Any
from sqlmodel import Session, select, func

from modules.models import Message
from modules.role.role_model import Role, RoleCreate, RoleUpdate, RolesResponse


def create(*, session: Session, role_create: RoleCreate) -> Role:
    data = Role.model_validate(role_create)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> RolesResponse:
    count_statement = select(func.count()).select_from(Role)
    count = session.exec(count_statement).one()
    statement = select(Role)
    st_select_all = session.exec(statement).all()

    roles = [Role.model_validate(role) for role in st_select_all]
    return RolesResponse(data=roles, count=count)


def read_one(*, session: Session, id: int) -> Any:
    return session.get(Role, id)


def update(*, session: Session, db_role: Role, role_update: RoleUpdate) -> Role:
    data = role_update.model_dump(exclude_unset=True)

    db_role.sqlmodel_update(data)

    session.add(db_role)
    session.commit()
    session.refresh(db_role)

    return db_role


def delete(*, session: Session, role: Role) -> Message:
    session.delete(role)
    session.commit()

    return Message(message="Role deleted successfully")
