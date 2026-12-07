import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import col, delete, func, select

from api.deps import (
    CurrentUser,
    RequireManajemenAccess,
    SessionDep,
)
from core.config import settings
from modules.auth.auth_service import (
    get_password_hash,
    verify_password,
)
from modules.item.item_model import Item
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message
from modules.user import user_repository as crud
from modules.user.user_model import (
    PrivateUserCreate,
    UpdatePassword,
    User,
    UserCreate,
    UserPublic,
    UsersPublic,
    UserUpdate,
    UserUpdateMe,
)
from modules.user_role.user_role_model import UserRole
from modules.utils.utils_service import generate_new_account_email, send_email

router = APIRouter(prefix="/user", tags=["User"])


@router.post(
    "/private-user/",
    operation_id="create_private_user",
    response_model=UserPublic,
)
def create_private_user(user_in: PrivateUserCreate, session: SessionDep) -> Any:
    """
    Create a new private user
    """
    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return crud.to_user_public(user)


@router.get(
    "/",
    operation_id="read_users",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=UsersPublic,
)
def read_users(session: SessionDep, skip: int = 0, limit: int = 100) -> Any:
    """
    Retrieve users
    """
    count_statement = select(func.count()).select_from(User)
    count = session.exec(count_statement).one()

    statement = (
        select(User).order_by(col(User.created_at).desc()).offset(skip).limit(limit)
    )
    users = session.exec(statement).all()

    users_public = [crud.to_user_public(user) for user in users]
    return UsersPublic(data=users_public, count=count)


@router.post(
    "/",
    operation_id="create_user",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=UserPublic,
)
def create_user(*, user_in: UserCreate, session: SessionDep) -> Any:
    """
    Create new user
    """
    user = crud.get_user_by_email(session=session, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )

    user = crud.create_user(session=session, user_create=user_in)
    if settings.emails_enabled and user_in.email:
        email_data = generate_new_account_email(
            email_to=user_in.email,
            username=user_in.email,
            password=user_in.password,
        )
        send_email(
            email_to=user_in.email,
            subject=email_data.subject,
            html_content=email_data.html_content,
        )

    return crud.to_user_public(user)


@router.post(
    "/me",
    operation_id="update_user_me",
    response_model=UserPublic,
)
def update_user_me(
    *, session: SessionDep, user_in: UserUpdateMe, current_user: CurrentUser
) -> Any:
    """
    Update own user
    """
    if user_in.email:
        existing_user = crud.get_user_by_email(session=session, email=user_in.email)
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=400, detail="User with this email already exists"
            )

    user_data = user_in.model_dump(exclude_unset=True)
    current_user.sqlmodel_update(user_data)

    session.add(current_user)
    session.commit()
    session.refresh(current_user)

    return crud.to_user_public(current_user)


@router.patch(
    "/me/password",
    operation_id="update_password_me",
    response_model=Message,
)
def update_password_me(
    *, session: SessionDep, body: UpdatePassword, current_user: CurrentUser
) -> Any:
    """
    Update own password
    """
    verified, _ = verify_password(body.current_password, current_user.hashed_password)
    if not verified:
        raise HTTPException(status_code=400, detail="Incorrect password")
    if body.current_password == body.new_password:
        raise HTTPException(
            status_code=400, detail="New password cannot be the same as the current one"
        )

    hashed_password = get_password_hash(body.new_password)
    current_user.hashed_password = hashed_password

    session.add(current_user)
    session.commit()

    return Message(message="Password updated succesfully")


@router.get(
    "/me",
    operation_id="read_user_me",
    response_model=UserPublic,
)
def read_user_me(current_user: CurrentUser) -> Any:
    """
    Get current user
    """
    return crud.to_user_public(current_user)


@router.delete(
    "/me",
    operation_id="delete_user_me",
    response_model=Message,
)
def delete_user_me(session: SessionDep, current_user: CurrentUser) -> Any:
    """
    Delete own user
    """
    if current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )

    session.exec(delete(UserRole).where(col(UserRole.id_user) == current_user.id))
    session.delete(current_user)
    session.commit()
    return Message(message="User deleted successfully")


@router.get(
    "/{user_id}",
    operation_id="read_user_by_id",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=UserPublic,
)
def read_user_by_id(user_id: uuid.UUID, session: SessionDep) -> Any:
    """
    Get a specific user by id
    """
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return crud.to_user_public(user)


@router.patch(
    "/{user_id}",
    operation_id="update_user",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.UPDATE))
    ],
    response_model=UserPublic,
)
def update_user(
    *,
    session: SessionDep,
    user_id: uuid.UUID,
    user_in: UserUpdate,
) -> Any:
    """
    Update a user
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this id does not exist in the system",
        )
    if user_in.email:
        existing_user = crud.get_user_by_email(session=session, email=user_in.email)
        if existing_user and existing_user.id != user.id:
            raise HTTPException(
                status_code=409, detail="User with this email already exists"
            )

    user = crud.update_user(session=session, db_user=user, user_in=user_in)

    return crud.to_user_public(user)


@router.delete(
    "/{user_id}",
    operation_id="delete_user",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.DELETE))
    ],
)
def delete_user(
    session: SessionDep, current_user: CurrentUser, user_id: uuid.UUID
) -> Message:
    """
    Delete a user
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user == current_user:
        raise HTTPException(
            status_code=403, detail="Super users are not allowed to delete themselves"
        )
    session.exec(delete(Item).where(col(Item.owner_id) == user_id))
    session.exec(delete(UserRole).where(col(UserRole.id_user) == user_id))
    session.delete(user)
    session.commit()

    return Message(message="User deleted successfully")
