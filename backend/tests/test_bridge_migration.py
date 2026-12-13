import os
import re
import sys
from collections.abc import Iterator
from io import StringIO
from typing import Any

import pytest
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.engine import make_url
from sqlmodel import SQLModel

from alembic import command

REVISION_BASE = "2f45d7adde78"
REVISION_EXISTING = "cfbc77f8bd28"
REVISION_BRIDGE = "bri20261212"
REVISION_ASPIRASI = "8a760bb4e719"
TEST_DATABASES = (
    "sisema_bridge_existing_test",
    "sisema_bridge_fresh_test",
    "sisema_bridge_finance_test",
)


def _database_url(name: str) -> sa.engine.URL:
    value = os.environ.get("DATABASE_URL")
    if not value:
        pytest.skip("DATABASE_URL is required for disposable migration tests")
    url = make_url(value)
    if url.database != "sisema_migration_test":
        pytest.skip(
            "DATABASE_URL must point to the approved sisema_migration_test admin database"
        )
    return url.set(database=name)


def _alembic_config(url: sa.engine.URL, output: StringIO | None = None) -> Config:
    config = Config("alembic.ini", stdout=output or sys.stdout)
    config.set_main_option("sqlalchemy.url", url.render_as_string(hide_password=False))
    return config


def _admin_connection() -> sa.engine.Engine:
    value = os.environ.get("DATABASE_URL")
    if not value or make_url(value).database != "sisema_migration_test":
        pytest.skip(
            "DATABASE_URL must point to the approved sisema_migration_test admin database"
        )
    url = make_url(value).set(database="postgres")
    return sa.create_engine(url, isolation_level="AUTOCOMMIT")


@pytest.fixture
def disposable_databases() -> Iterator[dict[str, sa.engine.Engine]]:
    admin = _admin_connection()
    engines: dict[str, sa.engine.Engine] = {}
    try:
        with admin.connect() as connection:
            for name in TEST_DATABASES:
                if not re.fullmatch(
                    r"sisema_bridge_(existing|fresh|finance)_test", name
                ):
                    raise RuntimeError(
                        "Refusing to create a database outside the migration-test allowlist"
                    )
                connection.exec_driver_sql(
                    f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'
                )
                connection.exec_driver_sql(f'CREATE DATABASE "{name}"')
                engine = sa.create_engine(_database_url(name))
                engines[name] = engine
        yield engines
    finally:
        for engine in engines.values():
            engine.dispose()
        with admin.connect() as connection:
            for name in TEST_DATABASES:
                connection.exec_driver_sql(
                    f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'
                )
        admin.dispose()


def _catalog_snapshot(engine: sa.engine.Engine) -> dict[str, Any]:
    inspector = sa.inspect(engine)
    table_names = sorted(
        name for name in inspector.get_table_names() if name != "alembic_version"
    )
    tables = {}
    for name in table_names:
        columns = tuple(
            sorted(
                (
                    column["name"],
                    str(column["type"]),
                    bool(column["nullable"]),
                    bool(column.get("identity")),
                    bool(
                        column.get("default")
                        and "nextval(" in str(column["default"]).lower()
                    ),
                )
                for column in inspector.get_columns(name)
            )
        )
        primary_key = tuple(
            inspector.get_pk_constraint(name).get("constrained_columns") or []
        )
        foreign_keys = tuple(
            sorted(
                (
                    tuple(fk["constrained_columns"] or []),
                    fk["referred_table"],
                    tuple(fk["referred_columns"] or []),
                    fk.get("options", {}).get("ondelete"),
                    fk.get("options", {}).get("onupdate"),
                )
                for fk in inspector.get_foreign_keys(name)
            )
        )
        indexes = tuple(
            sorted(
                (tuple(index["column_names"] or []), bool(index["unique"]))
                for index in inspector.get_indexes(name)
            )
        )
        unique = tuple(
            sorted(
                tuple(item["column_names"] or [])
                for item in inspector.get_unique_constraints(name)
            )
        )
        checks = tuple(
            sorted(
                str(item["sqltext"]).replace(" ", "")
                for item in inspector.get_check_constraints(name)
            )
        )
        tables[name] = (columns, primary_key, foreign_keys, indexes, unique, checks)

    with engine.connect() as connection:
        enums = tuple(
            sorted(
                (row[0], tuple(row[1]))
                for row in connection.execute(
                    sa.text(
                        "SELECT t.typname, array_agg(e.enumlabel ORDER BY e.enumsortorder) "
                        "FROM pg_type t JOIN pg_enum e ON t.oid = e.enumtypid "
                        "JOIN pg_namespace n ON n.oid = t.typnamespace "
                        "WHERE n.nspname = current_schema() GROUP BY t.typname"
                    )
                )
            )
        )
        sequences = tuple(
            sorted(
                connection.execute(
                    sa.text(
                        "SELECT c.relname, pg_get_serial_sequence(format('%I.%I', n.nspname, t.relname), a.attname) "
                        "FROM pg_class c JOIN pg_depend d ON d.objid=c.oid "
                        "JOIN pg_class t ON d.refobjid=t.oid JOIN pg_namespace n ON n.oid=t.relnamespace "
                        "JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=d.refobjsubid "
                        "WHERE c.relkind='S' AND n.nspname=current_schema()"
                    )
                ).all()
            )
        )
    return {"tables": tables, "enums": enums, "sequences": sequences}


def _run_upgrade(engine: sa.engine.Engine, target: str) -> None:
    command.upgrade(_alembic_config(engine.url), target)


def _assert_metadata_tables(engine: sa.engine.Engine) -> None:
    inspector = sa.inspect(engine)
    metadata_tables = SQLModel.metadata.tables
    assert set(inspector.get_table_names()) - {"alembic_version"} == set(
        metadata_tables
    )
    with engine.connect() as connection:
        for table_name, table in metadata_tables.items():
            reflected_columns = {
                column["name"]: column for column in inspector.get_columns(table_name)
            }
            assert set(reflected_columns) == set(table.columns.keys())
            for name, metadata_column in table.columns.items():
                reflected = reflected_columns[name]
                assert reflected["nullable"] is bool(metadata_column.nullable)
                if metadata_column.server_default is None and name != "id":
                    assert reflected.get("default") is None
                elif metadata_column.server_default is not None:
                    assert reflected.get("default") is not None
            expected_pk = [column.name for column in table.primary_key.columns]
            assert (
                inspector.get_pk_constraint(table_name)["constrained_columns"]
                == expected_pk
            )
            expected_fks = sorted(
                (
                    tuple(element.parent.name for element in constraint.elements),
                    constraint.elements[0].column.table.name,
                    tuple(element.column.name for element in constraint.elements),
                    constraint.ondelete,
                    constraint.onupdate,
                )
                for constraint in table.foreign_key_constraints
            )
            actual_fks = sorted(
                (
                    tuple(fk["constrained_columns"] or []),
                    fk["referred_table"],
                    tuple(fk["referred_columns"] or []),
                    fk.get("options", {}).get("ondelete"),
                    fk.get("options", {}).get("onupdate"),
                )
                for fk in inspector.get_foreign_keys(table_name)
            )
            assert actual_fks == expected_fks
            for column in table.columns:
                if isinstance(column.type, sa.Enum) and column.type.name:
                    labels = (
                        connection.execute(
                            sa.text(
                                "SELECT e.enumlabel FROM pg_type t "
                                "JOIN pg_enum e ON e.enumtypid=t.oid "
                                "JOIN pg_namespace n ON n.oid=t.typnamespace "
                                "WHERE n.nspname='public' AND t.typname=:name "
                                "ORDER BY e.enumsortorder"
                            ),
                            {"name": column.type.name},
                        )
                        .scalars()
                        .all()
                    )
                    assert tuple(labels) == tuple(column.type.enums)


def test_existing_cfbc_revision_is_reconciled_without_data_loss(
    disposable_databases: dict[str, sa.engine.Engine],
) -> None:
    engine = disposable_databases[TEST_DATABASES[0]]
    _run_upgrade(engine, REVISION_BASE)
    _run_upgrade(engine, REVISION_EXISTING)
    with engine.begin() as connection:
        connection.execute(
            sa.text(
                "INSERT INTO unit (id, nama, deskripsi) VALUES (1, 'Test unit', NULL)"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO jabatan (id, nama, deskripsi) VALUES (41, 'Existing', 'retained')"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO periodekepengurusan (id, tahun_mulai, tahun_berakhir) VALUES (51, 2025, 2026)"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO programkerja (id_unit, nama, tujuan, tanggal_mulai, tanggal_berakhir, status, id_periode_kepengurusan, id) "
                "VALUES (1, 'Existing project', 'goal', now(), now(), 'RENCANA', 51, 61)"
            )
        )
    _run_upgrade(engine, REVISION_BRIDGE)
    _run_upgrade(engine, REVISION_BRIDGE)

    inspector = sa.inspect(engine)
    assert inspector.get_columns("jabatan")
    assert inspector.get_columns("periodekepengurusan")
    period_column = next(
        column
        for column in inspector.get_columns("programkerja")
        if column["name"] == "id_periode_kepengurusan"
    )
    assert isinstance(period_column["type"], sa.Integer)
    assert period_column["nullable"] is True
    period_foreign_keys = [
        foreign_key
        for foreign_key in inspector.get_foreign_keys("programkerja")
        if "id_periode_kepengurusan" in foreign_key["constrained_columns"]
    ]
    assert len(period_foreign_keys) == 1
    with engine.connect() as connection:
        assert (
            connection.execute(
                sa.text(
                    "SELECT count(*) FROM jabatan WHERE id=41 AND deskripsi='retained'"
                )
            ).scalar_one()
            == 1
        )
        assert (
            connection.execute(
                sa.text("SELECT count(*) FROM periodekepengurusan WHERE id=51")
            ).scalar_one()
            == 1
        )
        assert (
            connection.execute(
                sa.text(
                    "SELECT count(*) FROM programkerja WHERE id=61 AND id_periode_kepengurusan=51"
                )
            ).scalar_one()
            == 1
        )
        connection.execute(
            sa.text(
                "INSERT INTO programkerja (id_unit, nama, tujuan, tanggal_mulai, tanggal_berakhir, status, id_periode_kepengurusan, id) "
                "VALUES (1, 'Null period project', 'goal', now(), now(), 'RENCANA', NULL, 62)"
            )
        )
        assert (
            connection.execute(
                sa.text(
                    "SELECT count(*) FROM programkerja WHERE id=62 AND id_periode_kepengurusan IS NULL"
                )
            ).scalar_one()
            == 1
        )
        with pytest.raises(sa.exc.IntegrityError), connection.begin_nested():
            connection.execute(
                sa.text(
                    "INSERT INTO programkerja (id_unit, nama, tujuan, tanggal_mulai, "
                    "tanggal_berakhir, status, id_periode_kepengurusan, id) "
                    "VALUES (1, 'Invalid period', 'goal', now(), now(), 'RENCANA', 999, 63)"
                )
            )
        assert (
            connection.execute(
                sa.text("SELECT version_num FROM alembic_version")
            ).scalar_one()
            == REVISION_BRIDGE
        )


def test_fresh_chain_and_existing_revision_converge(
    disposable_databases: dict[str, sa.engine.Engine],
) -> None:
    existing = disposable_databases[TEST_DATABASES[0]]
    fresh = disposable_databases[TEST_DATABASES[1]]
    _run_upgrade(existing, REVISION_EXISTING)
    _run_upgrade(existing, "head")
    _run_upgrade(fresh, "head")

    existing_schema = _catalog_snapshot(existing)
    fresh_schema = _catalog_snapshot(fresh)
    assert existing_schema == fresh_schema
    with fresh.connect() as connection:
        assert (
            connection.execute(
                sa.text("SELECT version_num FROM alembic_version")
            ).scalar_one()
            == REVISION_ASPIRASI
        )
        assert (
            connection.execute(
                sa.text("SELECT count(*) FROM programkerja")
            ).scalar_one()
            == 0
        )
        assert (
            connection.execute(sa.text("SELECT count(*) FROM anggaran")).scalar_one()
            == 0
        )
        assert (
            connection.execute(sa.text("SELECT count(*) FROM evaluasi")).scalar_one()
            == 0
        )

    _assert_metadata_tables(fresh)
    inspector = sa.inspect(fresh)
    expected_tables = set(SQLModel.metadata.tables)
    actual_tables = set(inspector.get_table_names()) - {"alembic_version"}
    assert actual_tables == expected_tables
    assert inspector.get_table_names().count("jabatan") == 1
    assert inspector.get_table_names().count("periodekepengurusan") == 1
    for table_name in ("jabatan", "periodekepengurusan"):
        assert inspector.get_pk_constraint(table_name)["constrained_columns"] == ["id"]
        id_column = next(
            column
            for column in inspector.get_columns(table_name)
            if column["name"] == "id"
        )
        assert id_column.get("identity") is not None or "nextval(" in str(
            id_column.get("default", "")
        )


def test_finance_evaluation_data_survives_later_migrations(
    disposable_databases: dict[str, sa.engine.Engine],
) -> None:
    engine = disposable_databases[TEST_DATABASES[2]]
    _run_upgrade(engine, REVISION_EXISTING)
    user_id = "00000000-0000-0000-0000-000000000071"
    document_id = "00000000-0000-0000-0000-000000000072"
    with engine.begin() as connection:
        connection.execute(
            sa.text("INSERT INTO unit (id, nama) VALUES (71, 'Finance test unit')")
        )
        connection.execute(
            sa.text(
                "INSERT INTO periodekepengurusan (id, tahun_mulai, tahun_berakhir) "
                "VALUES (71, 2025, 2026)"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO programkerja (id, id_unit, nama, tujuan, tanggal_mulai, "
                "tanggal_berakhir, status, id_periode_kepengurusan) "
                "VALUES (71, 71, 'Finance project', 'Goal', now(), now(), 'RENCANA', 71)"
            )
        )
        connection.execute(
            sa.text(
                'INSERT INTO "user" (id, email, is_active, is_superuser, hashed_password) '
                "VALUES (:id, 'migration@example.test', true, false, 'hash')"
            ),
            {"id": user_id},
        )
        connection.execute(
            sa.text(
                "INSERT INTO repositori (id, nama_dokumen, jenis_dokumen) "
                "VALUES (:id, 'receipt', 'receipt')"
            ),
            {"id": document_id},
        )
        connection.execute(
            sa.text(
                "INSERT INTO anggaran (id, id_program_kerja, tahun_anggaran, "
                "total_anggaran, status) VALUES (71, 71, 2026, 1000, 'DIAJUKAN')"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO anggarandetail (id, id_anggaran, uraian, jumlah, "
                "harga_satuan, subtotal) VALUES (71, 71, 'detail', 1, 1000, 1000)"
            )
        )
        connection.execute(
            sa.text(
                "INSERT INTO evaluasi (id, id_program_kerja, id_user, tanggal, nilai, status) "
                "VALUES (71, 71, :user_id, now(), 'BAIK', 'DRAFT')"
            ),
            {"user_id": user_id},
        )
        connection.execute(
            sa.text(
                "INSERT INTO transaksikeuangan (id, id_anggaran, tanggal, jenis, nominal, "
                "id_bukti_dokumen) VALUES (71, 71, now(), 'PEMASUKAN', 1000, :document_id)"
            ),
            {"document_id": document_id},
        )

    finance_tables = ("anggaran", "anggarandetail", "evaluasi", "transaksikeuangan")
    with engine.connect() as connection:
        before_counts = {
            table: connection.execute(
                sa.text(f"SELECT count(*) FROM {table}")
            ).scalar_one()
            for table in finance_tables
        }
        before_enums: dict[str, list[str]] = dict(
            connection.execute(
                sa.text(
                    "SELECT t.typname, array_agg(e.enumlabel ORDER BY e.enumsortorder) "
                    "FROM pg_type t JOIN pg_enum e ON t.oid=e.enumtypid "
                    "JOIN pg_namespace n ON n.oid=t.typnamespace "
                    "WHERE n.nspname='public' GROUP BY t.typname"
                )
            ).all()
        )

    _run_upgrade(engine, "head")

    inspector = sa.inspect(engine)
    for table in finance_tables:
        assert inspector.has_table(table)
    finance_metadata = {
        table_name: SQLModel.metadata.tables[table_name]
        for table_name in finance_tables
    }
    for table_name, metadata_table in finance_metadata.items():
        actual_columns = {
            column["name"]: column for column in inspector.get_columns(table_name)
        }
        assert set(actual_columns) == set(metadata_table.columns.keys())
        assert inspector.get_pk_constraint(table_name)["constrained_columns"] == [
            column.name for column in metadata_table.primary_key.columns
        ]
        assert len(inspector.get_foreign_keys(table_name)) == len(
            metadata_table.foreign_key_constraints
        )
        for column in metadata_table.columns:
            if isinstance(column.type, sa.Enum) and column.type.name:
                with engine.connect() as connection:
                    actual_labels = (
                        connection.execute(
                            sa.text(
                                "SELECT e.enumlabel FROM pg_type t "
                                "JOIN pg_enum e ON e.enumtypid=t.oid "
                                "JOIN pg_namespace n ON n.oid=t.typnamespace "
                                "WHERE n.nspname='public' AND t.typname=:name "
                                "ORDER BY e.enumsortorder"
                            ),
                            {"name": column.type.name},
                        )
                        .scalars()
                        .all()
                    )
                assert tuple(actual_labels) == tuple(column.type.enums)
    with engine.connect() as connection:
        after_counts = {
            table: connection.execute(
                sa.text(f"SELECT count(*) FROM {table}")
            ).scalar_one()
            for table in finance_tables
        }
        after_enums: dict[str, list[str]] = dict(
            connection.execute(
                sa.text(
                    "SELECT t.typname, array_agg(e.enumlabel ORDER BY e.enumsortorder) "
                    "FROM pg_type t JOIN pg_enum e ON t.oid=e.enumtypid "
                    "JOIN pg_namespace n ON n.oid=t.typnamespace "
                    "WHERE n.nspname='public' GROUP BY t.typname"
                )
            ).all()
        )

        current = connection.execute(
            sa.text("SELECT version_num FROM alembic_version")
        ).scalar_one()
    assert before_counts == {table: 1 for table in finance_tables}
    assert after_counts == before_counts
    finance_enum_names = {
        "statusanggaran",
        "nilaievaluasi",
        "statusevaluasi",
        "jenistransaksi",
    }
    assert finance_enum_names <= before_enums.keys()
    for enum_name in finance_enum_names:
        assert after_enums[enum_name] == before_enums[enum_name]
    assert current == REVISION_ASPIRASI


def test_history_and_current_report_complete_graph(
    disposable_databases: dict[str, sa.engine.Engine],
) -> None:
    engine = disposable_databases[TEST_DATABASES[1]]
    history_output = StringIO()
    history_config = _alembic_config(engine.url, history_output)
    command.history(history_config, verbose=True)
    history_text = history_output.getvalue()
    assert REVISION_EXISTING in history_text
    assert REVISION_BRIDGE in history_text
    assert REVISION_ASPIRASI in history_text

    _run_upgrade(engine, "head")
    current_output = StringIO()
    command.current(_alembic_config(engine.url, current_output), verbose=True)
    assert REVISION_ASPIRASI in current_output.getvalue()


def test_bridge_downgrade_is_explicitly_rejected(
    disposable_databases: dict[str, sa.engine.Engine],
) -> None:
    engine = disposable_databases[TEST_DATABASES[1]]
    _run_upgrade(engine, "head")
    with pytest.raises(Exception, match="irreversible"):
        command.downgrade(_alembic_config(engine.url), REVISION_EXISTING)
