import os
import re
from collections.abc import Iterator
from typing import cast

import pytest
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.engine import make_url
from sqlmodel import SQLModel

from alembic import command

REVISION_BRIDGE = "bri20261212"
REVISION_ASPIRASI = "8a760bb4e719"
TEST_DATABASE = "sisema_aspirasi_test"


def _admin_engine() -> sa.engine.Engine:
    value = os.environ.get("DATABASE_URL")
    if not value or make_url(value).database != "sisema_migration_test":
        pytest.skip(
            "DATABASE_URL must target the approved disposable-test admin database"
        )
    return sa.create_engine(
        make_url(value).set(database="postgres"), isolation_level="AUTOCOMMIT"
    )


def _test_url() -> sa.engine.URL:
    value = os.environ.get("DATABASE_URL")
    if not value or make_url(value).database != "sisema_migration_test":
        pytest.skip(
            "DATABASE_URL must target the approved disposable-test admin database"
        )
    return make_url(value).set(database=TEST_DATABASE)


def _config(url: sa.engine.URL) -> Config:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", url.render_as_string(hide_password=False))
    return config


@pytest.fixture
def aspirasi_database() -> Iterator[sa.engine.Engine]:
    admin = _admin_engine()
    if not re.fullmatch(r"sisema_aspirasi_test", TEST_DATABASE):
        raise RuntimeError(
            "Refusing to create a database outside the aspirasi test allowlist"
        )
    engine: sa.engine.Engine | None = None
    try:
        with admin.connect() as connection:
            connection.exec_driver_sql(
                f'DROP DATABASE IF EXISTS "{TEST_DATABASE}" WITH (FORCE)'
            )
            connection.exec_driver_sql(f'CREATE DATABASE "{TEST_DATABASE}"')
        engine = sa.create_engine(_test_url())
        command.upgrade(_config(engine.url), REVISION_BRIDGE)
        yield engine
    finally:
        if engine is not None:
            engine.dispose()
        with admin.connect() as connection:
            connection.exec_driver_sql(
                f'DROP DATABASE IF EXISTS "{TEST_DATABASE}" WITH (FORCE)'
            )
        admin.dispose()


def test_upgrade_creates_aspirasi_tables_and_metadata_consistent_enums(
    aspirasi_database: sa.engine.Engine,
) -> None:
    command.upgrade(_config(aspirasi_database.url), "head")
    inspector = sa.inspect(aspirasi_database)
    aspirasi, follow_up = (
        SQLModel.metadata.tables["aspirasi"],
        SQLModel.metadata.tables["aspirasi_tindak_lanjut"],
    )
    assert "aspirasi" in inspector.get_table_names()
    assert "aspirasi_tindak_lanjut" in inspector.get_table_names()

    for table in (aspirasi, follow_up):
        actual_columns = {
            column["name"]: column for column in inspector.get_columns(table.name)
        }
        assert set(actual_columns) == set(table.columns.keys())
        for name, expected in table.columns.items():
            actual = actual_columns[name]
            assert actual["nullable"] is bool(expected.nullable)
            if isinstance(expected.type, sa.Enum):
                actual_enum = cast(sa.Enum, actual["type"])
                assert actual_enum.name == expected.type.name
                assert tuple(actual_enum.enums) == tuple(expected.type.enums)
            else:
                assert actual["type"]._type_affinity is expected.type._type_affinity
            if name != "id":
                assert actual.get("default") is None

        assert inspector.get_pk_constraint(table.name)["constrained_columns"] == ["id"]

    enum_columns = [
        column for column in aspirasi.columns if isinstance(column.type, sa.Enum)
    ]
    with aspirasi_database.connect() as connection:
        for column in enum_columns:
            enum_type = cast(sa.Enum, column.type)
            actual_labels = (
                connection.execute(
                    sa.text(
                        "SELECT e.enumlabel FROM pg_type t "
                        "JOIN pg_enum e ON e.enumtypid=t.oid "
                        "JOIN pg_namespace n ON n.oid=t.typnamespace "
                        "WHERE n.nspname='public' AND t.typname=:name "
                        "ORDER BY e.enumsortorder"
                    ),
                    {"name": enum_type.name},
                )
                .scalars()
                .all()
            )
            assert tuple(actual_labels) == tuple(enum_type.enums)

    period_column = inspector.get_columns("aspirasi")
    period_column = next(
        column for column in period_column if column["name"] == "id_periode_kepengurusan"
    )
    assert period_column["nullable"] is True
    period_foreign_keys = inspector.get_foreign_keys("aspirasi")
    assert any(
        foreign_key["constrained_columns"] == ["id_periode_kepengurusan"]
        and foreign_key["referred_table"] == "periodekepengurusan"
        and foreign_key["referred_columns"] == ["id"]
        for foreign_key in period_foreign_keys
    )

    foreign_keys = inspector.get_foreign_keys("aspirasi_tindak_lanjut")
    assert len(foreign_keys) == 1
    assert foreign_keys[0]["constrained_columns"] == ["id_aspirasi"]
    assert foreign_keys[0]["referred_table"] == "aspirasi"
    assert foreign_keys[0]["referred_columns"] == ["id"]
    assert foreign_keys[0]["options"]["ondelete"] == "CASCADE"

    with aspirasi_database.begin() as connection:
        connection.execute(
            sa.text(
                "INSERT INTO aspirasi (id, judul, anonim, tanggal_masuk, status, prioritas, prodi) "
                "VALUES (1, 'Migration test', true, now(), :status, :prioritas, :prodi)"
            ),
            {
                "status": "MASUK",
                "prioritas": "SEDANG",
                "prodi": "AKUNTANSI",
            },
        )
        connection.execute(
            sa.text(
                "INSERT INTO aspirasi_tindak_lanjut (id, id_aspirasi, tanggal, tindakan) "
                "VALUES (1, 1, now(), 'review')"
            )
        )
        assert (
            connection.execute(sa.text("SELECT count(*) FROM aspirasi")).scalar_one()
            == 1
        )
        assert (
            connection.execute(
                sa.text("SELECT count(*) FROM aspirasi_tindak_lanjut")
            ).scalar_one()
            == 1
        )
        connection.execute(sa.text("DELETE FROM aspirasi WHERE id=1"))
        assert (
            connection.execute(
                sa.text("SELECT count(*) FROM aspirasi_tindak_lanjut")
            ).scalar_one()
            == 0
        )


def test_downgrade_refuses_to_drop_tables_with_data(
    aspirasi_database: sa.engine.Engine,
) -> None:
    command.upgrade(_config(aspirasi_database.url), "head")
    with aspirasi_database.begin() as connection:
        connection.execute(
            sa.text(
                "INSERT INTO aspirasi (judul, anonim, tanggal_masuk, status, prioritas) "
                "VALUES ('Retained data', true, now(), 'MASUK', 'SEDANG')"
            )
        )
    with pytest.raises(Exception, match="contains 1 row"):
        command.downgrade(_config(aspirasi_database.url), REVISION_BRIDGE)
    assert sa.inspect(aspirasi_database).has_table("aspirasi")
    assert sa.inspect(aspirasi_database).has_table("aspirasi_tindak_lanjut")


def test_empty_downgrade_drops_child_parent_and_enums(
    aspirasi_database: sa.engine.Engine,
) -> None:
    command.upgrade(_config(aspirasi_database.url), "head")
    command.downgrade(_config(aspirasi_database.url), REVISION_BRIDGE)
    inspector = sa.inspect(aspirasi_database)
    assert not inspector.has_table("aspirasi_tindak_lanjut")
    assert not inspector.has_table("aspirasi")
    with aspirasi_database.connect() as connection:
        enum_names = set(
            connection.execute(
                sa.text(
                    "SELECT typname FROM pg_type t JOIN pg_namespace n ON n.oid=t.typnamespace "
                    "WHERE n.nspname='public' AND typtype='e'"
                )
            ).scalars()
        )
    aspirasi = SQLModel.metadata.tables["aspirasi"]
    expected = {
        column.type.name
        for column in aspirasi.columns
        if isinstance(column.type, sa.Enum)
    }
    assert not enum_names.intersection(expected)
