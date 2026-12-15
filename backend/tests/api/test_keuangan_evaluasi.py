from collections.abc import Generator
from datetime import UTC, datetime, timedelta

import pytest
from sqlmodel import Session, delete

from api.deps import get_db
from core.db import engine, init_db
from modules.anggaran.anggaran_model import Anggaran
from modules.anggaran_detail.anggaran_detail_model import AnggaranDetail
from modules.evaluasi.evaluasi_model import (
    Evaluasi,
    NilaiEvaluasi,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACEnum,
    PermissionEnum,
)
from modules.periode_kepengurusan.periode_kepengurusan_model import PeriodeKepengurusan
from modules.program_kerja.program_kerja_model import ProgramKerja
from modules.role.role_model import Role
from modules.transaksi.transaksi_model import TransaksiKeuangan
from modules.unit.unit_model import Unit
from modules.user.user_model import User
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


def _user_with_permissions(
    db: Session,
    modules: list[ManajemenRBACEnum],
    permissions: list[PermissionEnum],
) -> User:
    user = create_random_user(db)
    role = Role(nama=f"test-{user.id}", is_unique=False)
    db.add(role)
    db.commit()
    db.refresh(role)
    db.add(UserRole(id_user=user.id, id_role=role.id))
    for module in modules:
        db.add(
            ManajemenRBAC(
                nama=module,
                id_role=role.id,
                permission=permissions,
            )
        )
    db.commit()
    return user


def _create_program_kerja(db: Session) -> ProgramKerja:
    unit = Unit(nama=f"Unit-{datetime.now(UTC).timestamp()}")
    period = PeriodeKepengurusan(tahun_mulai=2026, tahun_berakhir=2027)
    db.add_all([unit, period])
    db.commit()
    db.refresh(unit)

    program = ProgramKerja(
        id_unit=unit.id,
        id_periode_kepengurusan=period.id,
        nama="Program Kerja Uji",
        tujuan="Tujuan uji",
        tanggal_mulai=datetime.now(UTC),
        tanggal_berakhir=datetime.now(UTC) + timedelta(days=30),
    )
    db.add(program)
    db.commit()
    db.refresh(program)
    return program


def _clear_keuangan_evaluasi(db: Session) -> None:
    db.execute(delete(TransaksiKeuangan))
    db.execute(delete(AnggaranDetail))
    db.execute(delete(Evaluasi))
    db.execute(delete(Anggaran))
    db.commit()


def test_keuangan_and_evaluasi_counts_when_empty(client, db: Session):
    user = _user_with_permissions(
        db,
        [ManajemenRBACEnum.KEUANGAN, ManajemenRBACEnum.EVALUASI],
        [PermissionEnum.READ],
    )
    headers = authentication_token_from_email(client=client, email=user.email, db=db)
    _clear_keuangan_evaluasi(db)

    keuangan = client.get("/api/v1/anggaran/", headers=headers)
    assert keuangan.status_code == 200
    assert keuangan.json()["count"] == 0
    assert keuangan.json()["data"] == []

    evaluasi = client.get("/api/v1/evaluasi/", headers=headers)
    assert evaluasi.status_code == 200
    assert evaluasi.json()["count"] == 0
    assert evaluasi.json()["data"] == []


def test_keuangan_and_evaluasi_counts_with_multiple_rows(client, db: Session):
    user = _user_with_permissions(
        db,
        [ManajemenRBACEnum.KEUANGAN, ManajemenRBACEnum.EVALUASI],
        [PermissionEnum.READ],
    )
    headers = authentication_token_from_email(client=client, email=user.email, db=db)
    _clear_keuangan_evaluasi(db)

    program = _create_program_kerja(db)

    with db.no_autoflush:
        for tahun in (2025, 2026):
            db.add(
                Anggaran(
                    id_program_kerja=program.id,
                    tahun_anggaran=tahun,
                    total_anggaran=1000.0 + tahun,
                )
            )
        for _ in range(2):
            db.add(
                Evaluasi(
                    id_program_kerja=program.id,
                    id_user=user.id,
                    tanggal=datetime.now(UTC),
                    capaian="Capaian uji",
                    nilai=NilaiEvaluasi.BAIK,
                )
            )
    db.commit()

    keuangan = client.get("/api/v1/anggaran/", headers=headers)
    assert keuangan.status_code == 200
    assert keuangan.json()["count"] == 2
    assert len(keuangan.json()["data"]) == 2

    evaluasi = client.get("/api/v1/evaluasi/", headers=headers)
    assert evaluasi.status_code == 200
    assert evaluasi.json()["count"] == 2
    assert len(evaluasi.json()["data"]) == 2

    filtered = client.get(
        f"/api/v1/anggaran/?id_program_kerja={program.id}", headers=headers
    )
    assert filtered.status_code == 200
    assert filtered.json()["count"] == 2
