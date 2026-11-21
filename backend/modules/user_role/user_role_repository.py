from typing import Any
from sqlmodel import Session, select, func

from modules.models import Message
from modules.user_role.user_role_model import UserRole, UserRoleCreate, UserRolesResponse, UserRoleUpdate


def create(*, session: Session, user_role_create: UserRoleCreate) -> UserRole:
    data = UserRole.model_validate(user_role_create)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> UserRolesResponse:
    count_statement = select(func.count()).select_from(UserRole)
    count = session.exec(count_statement).one()
    statement = select(UserRole)
    st_select_all = session.exec(statement).all()

    roles = [UserRole.model_validate(role) for role in st_select_all]
    return UserRolesResponse(data=roles, count=count)


def read_one(*, session: Session, id: int) -> Any:
    return session.get(UserRole, id)


def update(*, session: Session, db_user_role: UserRole, role_update: UserRoleUpdate) -> UserRole:
    data = role_update.model_dump(exclude_unset=True)

    db_user_role.sqlmodel_update(data)

    session.add(db_user_role)
    session.commit()
    session.refresh(db_user_role)

    return db_user_role


def delete(*, session: Session, user_role: UserRole) -> Message:
    session.delete(user_role)
    session.commit()

    return Message(message="UserRole deleted successfully")
