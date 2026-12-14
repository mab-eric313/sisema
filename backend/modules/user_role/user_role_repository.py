import uuid
from typing import Any

from fastapi import HTTPException
from sqlmodel import Session, func, select

from modules.models import Message
from modules.user_role.user_role_model import (
    UserRole,
    UserRoleCreate,
    UserRoleResponse,
    UserRolesResponse,
    UserRoleUpdate,
)


def create(*, session: Session, user_role_in: UserRoleCreate) -> UserRole:
    data = UserRole.model_validate(user_role_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> UserRolesResponse:
    count_statement = select(func.count()).select_from(UserRole)
    count = session.exec(count_statement).one()
    statement = select(UserRole)
    st_select_all = session.exec(statement).all()

    roles = [UserRoleResponse.model_validate(role) for role in st_select_all]
    return UserRolesResponse(data=roles, count=count)


def read_one(*, session: Session, id: uuid.UUID) -> Any:
    user_role = session.get(UserRole, id)
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")

    return user_role


def update(
    *,
    session: Session,
    id: uuid.UUID,
    user_role_in: UserRoleUpdate,
) -> UserRole:
    user_role = read_one(session=session, id=id)
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")

    update_data = user_role_in.model_dump(exclude_unset=True)
    user_role.sqlmodel_update(update_data)

    session.add(user_role)
    session.commit()
    session.refresh(user_role)

    return user_role


def delete(*, session: Session, id: uuid.UUID) -> Message:
    user_role = read_one(session=session, id=id)
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")

    session.delete(user_role)
    session.commit()

    return Message(message="UserRole deleted successfully")
