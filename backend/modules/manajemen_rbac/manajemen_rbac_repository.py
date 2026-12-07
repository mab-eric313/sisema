from sqlmodel import Session, col, func, select

from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
    ManajemenRBACCreate,
    ManajemenRBACResponse,
    ManajemenRBACResponses,
    ManajemenRBACUpdate,
)
from modules.models import Message


def to_response(item: ManajemenRBAC) -> ManajemenRBACResponse:
    assert item.id is not None
    return ManajemenRBACResponse(
        id=item.id,
        nama=item.nama,
        id_role=item.id_role,
        permission=list(item.permission),
        role_nama=item.role.nama if item.role else None,
    )


def create(
    *, session: Session, manajemen_rbac_create: ManajemenRBACCreate
) -> ManajemenRBAC:
    data = ManajemenRBAC.model_validate(manajemen_rbac_create)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(
    *,
    session: Session,
    id_role: int | None = None,
    nama: str | None = None,
    skip: int = 0,
    limit: int = 200,
) -> ManajemenRBACResponses:
    count_statement = select(func.count()).select_from(ManajemenRBAC)
    statement = select(ManajemenRBAC)

    if id_role is not None:
        count_statement = count_statement.where(ManajemenRBAC.id_role == id_role)
        statement = statement.where(ManajemenRBAC.id_role == id_role)
    if nama is not None:
        count_statement = count_statement.where(ManajemenRBAC.nama == nama)
        statement = statement.where(ManajemenRBAC.nama == nama)

    count = session.exec(count_statement).one()
    rows = session.exec(
        statement.order_by(
            col(ManajemenRBAC.id_role).asc(), col(ManajemenRBAC.id).asc()
        )
        .offset(skip)
        .limit(limit)
    ).all()

    manajemen_rbacs = [to_response(item) for item in rows]
    return ManajemenRBACResponses(data=manajemen_rbacs, count=count)


def read_one(*, session: Session, id: int) -> ManajemenRBAC | None:
    return session.get(ManajemenRBAC, id)


def get_by_role_and_nama(
    *, session: Session, id_role: int, nama: str
) -> ManajemenRBAC | None:
    statement = select(ManajemenRBAC).where(
        ManajemenRBAC.id_role == id_role,
        ManajemenRBAC.nama == nama,
    )
    return session.exec(statement).first()


def update(
    *,
    session: Session,
    db_manajemen_rbac: ManajemenRBAC,
    manajemen_rbac_update: ManajemenRBACUpdate,
) -> ManajemenRBAC:
    data = manajemen_rbac_update.model_dump(exclude_unset=True, exclude_none=True)

    db_manajemen_rbac.sqlmodel_update(data)

    session.add(db_manajemen_rbac)
    session.commit()
    session.refresh(db_manajemen_rbac)

    return db_manajemen_rbac


def delete(*, session: Session, manajemen_rbac: ManajemenRBAC) -> Message:
    session.delete(manajemen_rbac)
    session.commit()

    return Message(message="ManajemenRBAC deleted successfully")
