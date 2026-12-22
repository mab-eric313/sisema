from datetime import timedelta

from fastapi.testclient import TestClient
from sqlmodel import Session

from modules.auth.auth_service import create_access_token
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACEnum,
    PermissionEnum,
)
from modules.role.role_model import Role
from modules.user_role.user_role_model import UserRole
from tests.utils.user import create_random_user

BASE = "/api/v1/persidangan"


def test_pimpinan_options_require_persidangan_read(
    client: TestClient, db: Session
) -> None:
    member = create_random_user(db)
    role = Role(nama=f"persidangan-{member.id}", is_unique=False)
    db.add(role)
    db.commit()
    assert role.id is not None
    user_role = UserRole(id_user=member.id, id_role=role.id)
    db.add(user_role)
    db.commit()
    headers = {
        "Authorization": f"Bearer {create_access_token(member.id, timedelta(minutes=5))}"
    }
    endpoint = f"{BASE}/options"

    assert client.get(endpoint, headers=headers).status_code == 403

    rule = ManajemenRBAC(
        nama=ManajemenRBACEnum.PERSIDANGAN,
        id_role=role.id,
        permission=[PermissionEnum.READ],
    )
    db.add(rule)
    db.commit()

    response = client.get(endpoint, headers=headers)
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["count"] == len(payload["data"])
    assert any(user["id"] == str(member.id) for user in payload["data"])
    assert all("hashed_password" not in user for user in payload["data"])

    db.delete(rule)
    db.delete(user_role)
    db.delete(role)
    db.delete(member)
    db.commit()


def test_pimpinan_options_exclude_inactive_users(
    client: TestClient, db: Session
) -> None:
    member = create_random_user(db)
    member.is_active = False
    caller = create_random_user(db)

    role = Role(nama=f"persidangan-read-{caller.id}", is_unique=False)
    db.add(role)
    db.commit()
    assert role.id is not None
    rule = ManajemenRBAC(
        nama=ManajemenRBACEnum.PERSIDANGAN,
        id_role=role.id,
        permission=[PermissionEnum.READ],
    )
    user_role = UserRole(id_user=caller.id, id_role=role.id)
    db.add_all([rule, user_role, member])
    db.commit()
    headers = {
        "Authorization": f"Bearer {create_access_token(caller.id, timedelta(minutes=5))}"
    }

    response = client.get(f"{BASE}/options", headers=headers)
    assert response.status_code == 200, response.text
    assert all(user["id"] != str(member.id) for user in response.json()["data"])

    db.delete(rule)
    db.delete(user_role)
    db.delete(role)
    db.delete(member)
    db.delete(caller)
    db.commit()
