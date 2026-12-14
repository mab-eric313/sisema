from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "8a760bb4e719"
down_revision: str | Sequence[str] | None = "aspirasi20261213"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("aspirasi")}
    if "id_periode_kepengurusan" not in columns:
        op.add_column(
            "aspirasi",
            sa.Column("id_periode_kepengurusan", sa.Integer(), nullable=True),
        )

    foreign_keys = inspector.get_foreign_keys("aspirasi")
    if not any(
        foreign_key["constrained_columns"] == ["id_periode_kepengurusan"]
        and foreign_key["referred_table"] == "periodekepengurusan"
        for foreign_key in foreign_keys
    ):
        op.create_foreign_key(
            "fk_aspirasi_id_periode_kepengurusan_periodekepengurusan",
            "aspirasi",
            "periodekepengurusan",
            ["id_periode_kepengurusan"],
            ["id"],
        )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "aspirasi" not in inspector.get_table_names():
        return
    foreign_keys = inspector.get_foreign_keys("aspirasi")
    for foreign_key in foreign_keys:
        if foreign_key["constrained_columns"] == ["id_periode_kepengurusan"]:
            op.drop_constraint(foreign_key["name"], "aspirasi", type_="foreignkey")
    columns = {column["name"] for column in inspector.get_columns("aspirasi")}
    if "id_periode_kepengurusan" in columns:
        op.drop_column("aspirasi", "id_periode_kepengurusan")
