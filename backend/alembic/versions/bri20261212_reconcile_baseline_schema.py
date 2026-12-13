from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from sqlalchemy import Connection, Table
from sqlmodel import SQLModel

from alembic import op
from modules import models

revision: str = "bri20261212"
down_revision: str | Sequence[str] | None = "cfbc77f8bd28"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


class BridgeMigrationError(RuntimeError):
    pass


type ReflectedColumn = dict[str, Any]
type ForeignKeySignature = tuple[
    tuple[str, ...], str, tuple[str, ...], str | None, str | None
]


def _table_metadata(table_name: str) -> Table:
    _ = models
    try:
        return SQLModel.metadata.tables[table_name]
    except KeyError as error:
        raise BridgeMigrationError(
            f"Bridge migration cannot find SQLModel metadata for {table_name!r}."
        ) from error


def _column_map(inspector: sa.Inspector, table_name: str) -> dict[str, ReflectedColumn]:
    return {
        column["name"]: dict(column) for column in inspector.get_columns(table_name)
    }


def _type_matches(
    actual: sa.types.TypeEngine[Any], expected: sa.types.TypeEngine[Any]
) -> bool:
    if actual._type_affinity is not expected._type_affinity:
        return False
    if isinstance(expected, sa.String):
        return isinstance(actual, sa.String) and actual.length == expected.length
    if isinstance(expected, sa.Enum):
        return (
            isinstance(actual, sa.Enum)
            and actual.name == expected.name
            and tuple(actual.enums) == tuple(expected.enums)
        )
    return True


def _foreign_key_signature(
    constraint: sa.ForeignKeyConstraint,
) -> ForeignKeySignature:
    return (
        tuple(element.parent.name for element in constraint.elements),
        constraint.elements[0].column.table.name,
        tuple(element.column.name for element in constraint.elements),
        constraint.ondelete,
        constraint.onupdate,
    )


def _validate_table(inspector: sa.Inspector, table_name: str) -> None:
    target = _table_metadata(table_name)
    actual_columns = _column_map(inspector, table_name)
    if set(actual_columns) != set(target.columns.keys()):
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} columns differ from SQLModel metadata. "
            f"Expected {sorted(target.columns.keys())}, found {sorted(actual_columns)}."
        )
    for name, expected in target.columns.items():
        actual = actual_columns[name]
        if not _type_matches(actual["type"], expected.type):
            raise BridgeMigrationError(
                f"Bridge migration stopped: {table_name}.{name} has type "
                f"{actual['type']}; expected {expected.type} from SQLModel metadata."
            )
        if actual["nullable"] is not bool(expected.nullable):
            raise BridgeMigrationError(
                f"Bridge migration stopped: {table_name}.{name} nullable is "
                f"{actual['nullable']}; expected {bool(expected.nullable)}."
            )
        if name != "id" and actual.get("default") is not None:
            expected_default = expected.server_default
            if (
                expected_default is None
                or not isinstance(expected_default, sa.schema.DefaultClause)
                or str(actual["default"]) != str(expected_default.arg)
            ):
                raise BridgeMigrationError(
                    f"Bridge migration stopped: unexpected server default on {table_name}.{name}."
                )

    actual_pk = inspector.get_pk_constraint(table_name).get("constrained_columns") or []
    expected_pk = [column.name for column in target.primary_key.columns]
    if actual_pk != expected_pk:
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} primary key is {actual_pk}; expected {expected_pk}."
        )

    expected_fks = sorted(
        _foreign_key_signature(fk) for fk in target.foreign_key_constraints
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
    if actual_fks != expected_fks:
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} foreign keys differ from SQLModel metadata."
        )

    expected_indexes = sorted(
        (tuple(index.columns.keys()), bool(index.unique)) for index in target.indexes
    )
    actual_indexes = sorted(
        (tuple(index["column_names"] or []), bool(index["unique"]))
        for index in inspector.get_indexes(table_name)
    )
    if actual_indexes != expected_indexes:
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} indexes differ from SQLModel metadata."
        )

    expected_unique = sorted(
        tuple(constraint.columns.keys())
        for constraint in target.constraints
        if isinstance(constraint, sa.UniqueConstraint)
    )
    actual_unique = sorted(
        tuple(constraint["column_names"] or [])
        for constraint in inspector.get_unique_constraints(table_name)
    )
    if actual_unique != expected_unique:
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} unique constraints differ from SQLModel metadata."
        )

    expected_checks = sorted(
        str(constraint.sqltext).replace(" ", "")
        for constraint in target.constraints
        if isinstance(constraint, sa.CheckConstraint)
    )
    actual_checks = sorted(
        str(constraint["sqltext"]).replace(" ", "")
        for constraint in inspector.get_check_constraints(table_name)
    )
    if actual_checks != expected_checks:
        raise BridgeMigrationError(
            f"Bridge migration stopped: {table_name!r} check constraints differ from SQLModel metadata."
        )

    for name, expected in target.columns.items():
        if isinstance(expected.type, sa.Enum):
            actual_type = actual_columns[name]["type"]
            if not isinstance(actual_type, sa.Enum) or not _type_matches(
                actual_type, expected.type
            ):
                raise BridgeMigrationError(
                    f"Bridge migration stopped: {table_name}.{name} enum name or labels differ from metadata."
                )

    id_column = target.columns.get("id")
    if id_column is not None and id_column.autoincrement is True:
        connection: Connection = op.get_bind()
        sequence_name = connection.scalar(
            sa.text("SELECT pg_get_serial_sequence(:table_name, 'id')"),
            {"table_name": table_name},
        )
        actual_id = actual_columns["id"]
        default = (actual_id.get("default") or "").lower()
        if (
            not default.startswith("nextval(")
            and actual_id.get("identity") is None
            and actual_id.get("sequence") is None
        ):
            raise BridgeMigrationError(
                f"Bridge migration stopped: {table_name}.id has no generated sequence/identity."
            )
        if "nextval(" in default and sequence_name is None:
            raise BridgeMigrationError(
                f"Bridge migration stopped: {table_name}.id sequence is not owned by its column."
            )


def _create_or_validate_table(inspector: sa.Inspector, table_name: str) -> None:
    if table_name not in inspector.get_table_names():
        _table_metadata(table_name).create(op.get_bind(), checkfirst=False)
        inspector.clear_cache()
    _validate_table(inspector, table_name)


def _period_foreign_key_signature(
    inspector: sa.Inspector,
) -> list[ForeignKeySignature]:
    return [
        (
            tuple(fk["constrained_columns"] or []),
            fk["referred_table"],
            tuple(fk["referred_columns"] or []),
            fk.get("options", {}).get("ondelete"),
            fk.get("options", {}).get("onupdate"),
        )
        for fk in inspector.get_foreign_keys("programkerja")
        if "id_periode_kepengurusan" in (fk["constrained_columns"] or [])
    ]


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    _create_or_validate_table(inspector, "jabatan")
    _create_or_validate_table(inspector, "periodekepengurusan")

    if "programkerja" not in inspector.get_table_names():
        raise BridgeMigrationError(
            "Bridge migration stopped: required table 'programkerja' is missing."
        )

    target_program = _table_metadata("programkerja")
    target_period = target_program.columns["id_periode_kepengurusan"]
    program_columns = _column_map(inspector, "programkerja")
    period_column = program_columns.get(target_period.name)
    if period_column is None:
        op.add_column(
            "programkerja",
            sa.Column(
                target_period.name,
                target_period.type,
                nullable=bool(target_period.nullable),
            ),
        )
        inspector.clear_cache()
        op.create_foreign_key(
            "fk_programkerja_periodekepengurusan",
            "programkerja",
            "periodekepengurusan",
            [target_period.name],
            ["id"],
        )
        inspector.clear_cache()
        period_column = _column_map(inspector, "programkerja")[target_period.name]

    if not _type_matches(period_column["type"], target_period.type):
        raise BridgeMigrationError(
            f"Bridge migration stopped: programkerja.{target_period.name} has type "
            f"{period_column['type']}; expected {target_period.type}."
        )
    if period_column.get("default") is not None:
        raise BridgeMigrationError(
            f"Bridge migration stopped: programkerja.{target_period.name} has an unexpected default."
        )

    expected_fk = (
        (target_period.name,),
        "periodekepengurusan",
        ("id",),
        None,
        None,
    )
    actual_fks = _period_foreign_key_signature(inspector)
    if actual_fks and actual_fks != [expected_fk]:
        raise BridgeMigrationError(
            f"Bridge migration stopped: programkerja.{target_period.name} foreign key "
            f"does not match SQLModel metadata: {actual_fks}."
        )
    if not actual_fks:
        op.create_foreign_key(
            "fk_programkerja_periodekepengurusan",
            "programkerja",
            "periodekepengurusan",
            [target_period.name],
            ["id"],
        )

    if period_column["nullable"] != bool(target_period.nullable):
        op.alter_column(
            "programkerja",
            target_period.name,
            existing_type=target_period.type,
            nullable=bool(target_period.nullable),
        )

    inspector.clear_cache()
    final_column = _column_map(inspector, "programkerja")[target_period.name]
    final_fks = _period_foreign_key_signature(inspector)
    if not _type_matches(final_column["type"], target_period.type):
        raise BridgeMigrationError(
            "Bridge migration validation failed: period column type differs from metadata."
        )
    if final_column["nullable"] != bool(target_period.nullable):
        raise BridgeMigrationError(
            "Bridge migration validation failed: period column nullability differs from metadata."
        )
    if final_fks != [expected_fk]:
        raise BridgeMigrationError(
            "Bridge migration validation failed: period foreign key differs from metadata."
        )


def downgrade() -> None:
    raise BridgeMigrationError(
        "This bridge migration is irreversible. Downgrade is disabled because reversing it "
        "could damage existing data or leave the schema inconsistent; restore a verified "
        "backup or use a separately reviewed forward migration."
    )
