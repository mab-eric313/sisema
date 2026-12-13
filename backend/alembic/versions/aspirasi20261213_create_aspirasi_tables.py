from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlmodel import SQLModel

from alembic import op
from modules import models

revision: str = "aspirasi20261213"
down_revision: str | Sequence[str] | None = "bri20261212"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


class AspirasiMigrationError(RuntimeError):
    pass


def _tables() -> tuple[sa.Table, sa.Table]:
    _ = models
    return (
        SQLModel.metadata.tables["aspirasi"],
        SQLModel.metadata.tables["aspirasi_tindak_lanjut"],
    )


def _enum_types(tables: tuple[sa.Table, sa.Table]) -> list[postgresql.ENUM]:
    enum_types: dict[str, postgresql.ENUM] = {}
    for table in tables:
        for column in table.columns:
            if isinstance(column.type, sa.Enum) and column.type.name is not None:
                enum_types[column.type.name] = postgresql.ENUM(
                    *column.type.enums,
                    name=column.type.name,
                    create_type=False,
                )
    return list(enum_types.values())


def upgrade() -> None:
    aspirasi, tindak_lanjut = _tables()
    bind = op.get_bind()
    aspirasi.create(bind, checkfirst=True)
    tindak_lanjut.create(bind, checkfirst=True)


def downgrade() -> None:
    aspirasi, tindak_lanjut = _tables()
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())

    for table in (tindak_lanjut, aspirasi):
        if table.name in table_names:
            count = bind.scalar(sa.select(sa.func.count()).select_from(table))
            if count:
                raise AspirasiMigrationError(
                    f"Downgrade refused: {table.name!r} contains {count} row(s). "
                    "Remove or archive the data explicitly before retrying."
                )

    if tindak_lanjut.name in table_names:
        tindak_lanjut.drop(bind, checkfirst=False)
    if aspirasi.name in table_names:
        aspirasi.drop(bind, checkfirst=False)
    for enum_type in _enum_types((aspirasi, tindak_lanjut)):
        enum_type.drop(bind, checkfirst=True)
