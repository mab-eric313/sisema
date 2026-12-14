from collections.abc import Generator
from datetime import UTC, datetime

import pytest
from sqlmodel import Session, select

from api.deps import get_db
from core.db import engine, init_db
from modules.aspirasi.aspirasi_model import Aspirasi, AspirasiCreate, AspirasiResponse
from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import (
    AspirasiTindakLanjut,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACEnum,
    PermissionEnum,
)
from modules.role.role_model import Role
from modules.user_role.user_role_model import UserRole
from tests.utils.user import authentication_token_from_email, create_random_user


@pytest.fixture
def db() -> Generator[Session]:
    with Session(engine) as setup_session:
        init_db(setup_session)
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    def override_get_db():
        yield session

    from main import app

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield session
    finally:
        app.dependency_overrides.pop(get_db, None)
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()


def _user_with_permissions(db: Session, permissions: list[PermissionEnum]):
    user = create_random_user(db)
    role = Role(nama=f"test-{user.id}", is_unique=False)
    db.add(role)
    db.commit()
    db.refresh(role)
    db.add(UserRole(id_user=user.id, id_role=role.id))
    db.add(
        ManajemenRBAC(
            nama=ManajemenRBACEnum.ASPIRASI,
            id_role=role.id,
            permission=permissions,
        )
    )
    db.commit()
    return user


def test_aspirasi_crud_and_anonymous_serialization(client, db: Session):
    user = _user_with_permissions(
        db,
        [
            PermissionEnum.CREATE,
            PermissionEnum.READ,
            PermissionEnum.UPDATE,
            PermissionEnum.DELETE,
        ],
    )
    headers = authentication_token_from_email(client=client, email=user.email, db=db)
    base = "/api/v1/aspirasi/"
    payload = {
        "judul": "Test aspirasi integration",
        "nama_lengkap": "Pelapor Internal",
        "nim": "123456",
        "prodi": "informatika",
        "anonim": True,
    }
    created = client.post(base, headers=headers, json=payload)
    assert created.status_code == 200
    aspirasi_id = created.json()["id"]
    assert created.json()["nama_lengkap"] is None
    assert created.json()["nim"] is None
    assert created.json()["prodi"] is None

    stored = db.get(Aspirasi, aspirasi_id)
    assert stored is not None
    assert stored.nama_lengkap == "Pelapor Internal"
    assert stored.nim == "123456"

    for response in (
        client.get(base, headers=headers),
        client.get(f"{base}{aspirasi_id}", headers=headers),
    ):
        assert response.status_code == 200
        body = response.json()
        record = (
            next((item for item in body["data"] if item["id"] == aspirasi_id), None)
            if "data" in body
            else body
        )
        assert record["nama_lengkap"] is None
        assert record["nim"] is None
        assert record["prodi"] is None

    assert (
        client.patch(
            f"{base}{aspirasi_id}", headers=headers, json={"status": "diproses"}
        ).json()["status"]
        == "diproses"
    )
    assert (
        client.patch(f"{base}999999", headers=headers, json={"judul": "x"}).status_code
        == 404
    )
    assert (
        client.post(base, headers=headers, json={"judul": "x" * 256}).status_code == 422
    )
    assert client.delete(f"{base}{aspirasi_id}", headers=headers).status_code == 200
    assert client.get(f"{base}{aspirasi_id}", headers=headers).status_code == 404


def test_aspirasi_rbac_denies_missing_permission(client, db: Session):
    user = _user_with_permissions(db, [PermissionEnum.READ])
    headers = authentication_token_from_email(client=client, email=user.email, db=db)
    assert (
        client.post(
            "/api/v1/aspirasi/", headers=headers, json={"judul": "Denied"}
        ).status_code
        == 403
    )


def test_aspirasi_and_follow_up_models_and_cascade(db: Session):
    data = AspirasiCreate(judul="Cascade integration", anonim=False)
    assert (
        AspirasiResponse.model_validate({"id": 1, **data.model_dump()}).anonim is False
    )
    aspirasi = Aspirasi.model_validate(data)
    db.add(aspirasi)
    db.commit()
    db.refresh(aspirasi)
    follow_up = AspirasiTindakLanjut(
        id_aspirasi=aspirasi.id,
        tanggal=datetime.now(UTC),
        tindakan="Ditinjau",
    )
    db.add(follow_up)
    db.commit()
    follow_up_id = follow_up.id
    db.delete(aspirasi)
    db.commit()
    assert (
        db.exec(
            select(AspirasiTindakLanjut).where(AspirasiTindakLanjut.id == follow_up_id)
        ).first()
        is None
    )


def test_anonymous_response_schema_masks_identity():
    aspirasi = Aspirasi(
        judul="Schema check",
        nama_lengkap="Tersimpan",
        nim="987",
        anonim=True,
    )
    response = AspirasiResponse.from_aspirasi(aspirasi.model_copy(update={"id": 7}))
    assert response.nama_lengkap is None
    assert response.nim is None
