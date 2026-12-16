from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlmodel import Session

from modules.auth.auth_service import create_access_token
from modules.evaluasi.evaluasi_model import Evaluasi, NilaiEvaluasi
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACEnum,
    PermissionEnum,
)
from modules.periode_kepengurusan.periode_kepengurusan_model import PeriodeKepengurusan
from modules.role.role_model import Role
from modules.unit.unit_model import Unit
from modules.user_role.user_role_model import UserRole
from tests.utils.user import create_random_user

BASE = "/api/v1/program-kerja"


def test_program_kerja_options_and_crud(client: TestClient, db: Session) -> None:
    member = create_random_user(db)
    role = Role(nama=f"proker-{member.id}", is_unique=False)
    unit = Unit(nama="Sekretariat Uji", deskripsi="Tidak muncul di pilihan")
    period = PeriodeKepengurusan(tahun_mulai=2026, tahun_berakhir=2027)
    db.add_all([role, unit, period])
    db.commit()
    assert role.id is not None
    db.add(UserRole(id_user=member.id, id_role=role.id))
    db.commit()
    token = create_access_token(member.id, timedelta(minutes=5))
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get(f"{BASE}/options", headers=headers).status_code == 403

    rule = ManajemenRBAC(
        nama=ManajemenRBACEnum.PROKER,
        id_role=role.id,
        permission=[PermissionEnum.READ],
    )
    db.add(rule)
    db.commit()
    assert client.get("/api/v1/unit/", headers=headers).status_code == 403
    assert (
        client.get("/api/v1/periode_kepengurusan/", headers=headers).status_code == 403
    )
    response = client.get(f"{BASE}/options", headers=headers)
    assert response.status_code == 200, response.text
    assert {"id": unit.id, "nama": unit.nama} in response.json()["units"]
    assert {
        "id": period.id,
        "tahun_mulai": 2026,
        "tahun_berakhir": 2027,
    } in response.json()["periode_kepengurusan"]

    body = {
        "id_unit": unit.id,
        "nama": "Rapat Kerja Uji",
        "tujuan": "Merencanakan agenda tahunan",
        "tanggal_mulai": "2026-12-15T08:00:00Z",
        "tanggal_berakhir": "2026-12-15T10:00:00Z",
    }
    assert client.post(f"{BASE}/", json=body, headers=headers).status_code == 403
    rule.permission = list(PermissionEnum)
    db.add(rule)
    db.commit()
    assert client.post(f"{BASE}/", json=body, headers=headers).status_code == 422
    body["id_periode_kepengurusan"] = period.id
    created = client.post(f"{BASE}/", json=body, headers=headers)
    assert created.status_code == 200, created.text
    assert created.json()["status"] == "rencana"
    program_id = created.json()["id"]

    updated = client.patch(
        f"{BASE}/{program_id}", json={"status": "berjalan"}, headers=headers
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["status"] == "berjalan"
    assert updated.json()["id_periode_kepengurusan"] == period.id

    evaluation = Evaluasi(
        id_program_kerja=program_id,
        id_user=member.id,
        tanggal=datetime.now(UTC),
        capaian="Agenda selesai disusun",
        nilai=NilaiEvaluasi.BAIK,
    )
    db.add(evaluation)
    db.commit()
    assert client.delete(f"{BASE}/{program_id}", headers=headers).status_code == 409
    assert client.get(f"{BASE}/{program_id}", headers=headers).status_code == 200

    db.delete(evaluation)
    db.commit()
    assert client.delete(f"{BASE}/{program_id}", headers=headers).status_code == 200
    assert client.get(f"{BASE}/{program_id}", headers=headers).status_code == 404
    db.delete(rule)
    db.delete(unit)
    db.delete(period)
    db.commit()
