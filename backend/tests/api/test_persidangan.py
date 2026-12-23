from datetime import datetime, timedelta, timezone
from datetime import time as time_value
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlmodel import Session

from modules.auth.auth_service import create_access_token
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACEnum,
    PermissionEnum,
)
from modules.persidangan.persidangan_model import Persidangan, PersidanganUpdate
from modules.persidangan.persidangan_repository import (
    _validate_pimpinan,
    _validate_schedule,
    update,
)
from modules.role.role_model import Role
from modules.user_role.user_role_model import UserRole
from tests.utils.user import create_random_user

BASE = "/api/v1/persidangan"


def test_schedule_requires_end_after_start() -> None:
    _validate_schedule(waktu_mulai=time_value(9, 0), waktu_berakhir=time_value(10, 0))
    with pytest.raises(HTTPException) as error:
        _validate_schedule(
            waktu_mulai=time_value(10, 0), waktu_berakhir=time_value(9, 0)
        )
    assert error.value.status_code == 422


def test_pimpinan_must_be_active() -> None:
    session = Mock()
    session.get.return_value = SimpleNamespace(is_active=True)
    _validate_pimpinan(session=session, id_pimpinan=uuid4())

    for user in (None, SimpleNamespace(is_active=False)):
        session.get.return_value = user
        with pytest.raises(HTTPException) as error:
            _validate_pimpinan(session=session, id_pimpinan=uuid4())
        assert error.value.status_code == 422


def test_update_can_clear_optional_text() -> None:
    session = Mock()
    persidangan = Persidangan(
        jenis="Sidang uji",
        judul="Sidang uji",
        tempat="Ruang uji",
        id_pimpinan=uuid4(),
        agenda="Agenda lama",
        hasil="Hasil lama",
    )
    persidangan.id = 1
    session.get.return_value = persidangan

    update(
        session=session,
        id=1,
        data_in=PersidanganUpdate(agenda=None, hasil=None),
    )

    assert persidangan.agenda is None
    assert persidangan.hasil is None


def test_pimpinan_options_require_persidangan_read(
    client: TestClient, db: Session
) -> None:
    member = create_random_user(db)
    role = Role(nama=f"p-{member.id}", is_unique=False)
    db.add(role)
    db.commit()
    assert role.id is not None
    user_role = UserRole(id_user=member.id, id_role=role.id)
    persidangan = Persidangan(
        jenis="Sidang uji",
        judul="Sidang uji pimpinan",
        tempat="Ruang uji",
        id_pimpinan=member.id,
    )
    db.add_all([user_role, persidangan])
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

    persidangans = client.get(f"{BASE}/", headers=headers)
    assert persidangans.status_code == 200, persidangans.text
    listed = next(
        item
        for item in persidangans.json()["data"]
        if item["id"] == persidangan.id
    )
    assert listed["users"]["id"] == str(member.id)

    db.delete(persidangan)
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

    role = Role(nama=f"pr-{caller.id}", is_unique=False)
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


def test_persidangan_api_create_read_update_delete(
    client: TestClient, db: Session
) -> None:
    member = create_random_user(db)
    role = Role(nama=f"pc-{member.id}", is_unique=False)
    db.add(role)
    db.commit()
    assert role.id is not None

    user_role = UserRole(id_user=member.id, id_role=role.id)
    rule = ManajemenRBAC(
        nama=ManajemenRBACEnum.PERSIDANGAN,
        id_role=role.id,
        permission=[
            PermissionEnum.CREATE,
            PermissionEnum.READ,
            PermissionEnum.UPDATE,
            PermissionEnum.DELETE,
        ],
    )
    db.add_all([user_role, rule])
    db.commit()
    headers = {
        "Authorization": f"Bearer {create_access_token(member.id, timedelta(minutes=5))}"
    }
    timestamp = datetime(2026, 12, 23, tzinfo=timezone(timedelta(hours=7)))
    body = {
        "jenis": "Sidang Integrasi",
        "judul": "Verifikasi CRUD Persidangan",
        "agenda": "Agenda awal",
        "tanggal": timestamp.isoformat(),
        "waktu_mulai": "09:00:00",
        "waktu_berakhir": "11:00:00",
        "tempat": "Ruang Uji",
        "status": "terjadwal",
        "id_pimpinan": str(member.id),
        "hasil": "Hasil awal",
    }

    created = client.post(f"{BASE}/", headers=headers, json=body)
    assert created.status_code == 200, created.text
    created_data = created.json()
    persidangan_id = created_data["id"]
    assert created_data["users"]["id"] == str(member.id)

    listed = client.get(f"{BASE}/", headers=headers)
    assert listed.status_code == 200, listed.text
    assert listed.json()["count"] >= 1
    assert any(item["id"] == persidangan_id for item in listed.json()["data"])

    detail = client.get(f"{BASE}/{persidangan_id}", headers=headers)
    assert detail.status_code == 200, detail.text
    assert detail.json()["judul"] == body["judul"]

    updated = client.patch(
        f"{BASE}/{persidangan_id}",
        headers=headers,
        json={"agenda": None, "hasil": None, "tempat": "Ruang Sidang"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["agenda"] is None
    assert updated.json()["hasil"] is None
    assert updated.json()["tempat"] == "Ruang Sidang"

    deleted = client.delete(f"{BASE}/{persidangan_id}", headers=headers)
    assert deleted.status_code == 200, deleted.text
    assert client.get(f"{BASE}/{persidangan_id}", headers=headers).status_code == 404

    db.delete(rule)
    db.delete(user_role)
    db.delete(role)
    db.delete(member)
    db.commit()
