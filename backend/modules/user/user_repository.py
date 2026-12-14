from typing import Any
import uuid

from fastapi import HTTPException
from sqlmodel import Session, select

from modules.auth.auth_service import get_password_hash
from modules.role.role_model import Role, RoleResponse
from modules.user.user_model import User, UserCreate, UserPublic, UserUpdate
from modules.user_role.user_role_model import UserRole


def to_user_public(user: User) -> UserPublic:
    role_response: RoleResponse | None = None
    if user.user_roles:
        role_obj = user.user_roles[0].roles
        if role_obj and role_obj.id is not None:
            role_response = RoleResponse.model_validate(role_obj)

    return UserPublic(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        created_at=user.created_at,
        role=role_response,
    )


def _validate_role_assignment(
    *, session: Session, id_role: int, exclude_user_id: uuid.UUID | None = None
) -> Role:
    role = session.get(Role, id_role)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if role.is_unique:
        statement = select(UserRole).where(UserRole.id_role == id_role)
        if exclude_user_id is not None:
            statement = statement.where(UserRole.id_user != exclude_user_id)
        existing_assignment = session.exec(statement).first()
        if existing_assignment:
            raise HTTPException(
                status_code=409,
                detail=f"Role '{role.nama}' is unique and already assigned to another user",
            )
    return role


def _sync_user_role(
    *, session: Session, user_id: uuid.UUID, id_role: int | None
) -> None:
    existing = session.exec(select(UserRole).where(UserRole.id_user == user_id)).first()

    if id_role is None:
        if existing:
            session.delete(existing)
        return

    _validate_role_assignment(session=session, id_role=id_role, exclude_user_id=user_id)
    if existing:
        existing.id_role = id_role
        session.add(existing)
    else:
        session.add(UserRole(id_user=user_id, id_role=id_role))


def create_user(*, session: Session, user_create: UserCreate) -> User:
    if user_create.id_role is not None:
        _validate_role_assignment(session=session, id_role=user_create.id_role)

    user_data = user_create.model_dump(exclude={"id_role", "password"})
    db_obj = User(
        **user_data,
        hashed_password=get_password_hash(user_create.password),
    )
    session.add(db_obj)
    session.flush()

    if user_create.id_role is not None:
        session.add(UserRole(id_user=db_obj.id, id_role=user_create.id_role))

    session.commit()
    session.refresh(db_obj)
    return db_obj


def read_one(*, session: Session, id: uuid.UUID) -> Any:
    data = session.get(User, id)
    if not data:
        raise HTTPException(status_code=404, detail="User not found")

    return data


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> User:
    if "id_role" in user_in.model_fields_set:
        _sync_user_role(session=session, user_id=db_user.id, id_role=user_in.id_role)

    user_data = user_in.model_dump(exclude_unset=True, exclude={"id_role"})
    for non_nullable_field in ("email", "is_active", "is_superuser"):
        if user_data.get(non_nullable_field) is None:
            user_data.pop(non_nullable_field, None)

    extra_data: dict[str, str] = {}
    password = user_data.pop("password", None)
    if password:
        extra_data["hashed_password"] = get_password_hash(password)

    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user
