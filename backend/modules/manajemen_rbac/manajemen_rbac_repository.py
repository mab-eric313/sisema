from typing import Any
from sqlmodel import Session, select, func

from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC, 
    ManajemenRBACCreate, 
    ManajemenRBACUpdate,
    ManajemenRBACResponses,
)
from modules.models import Message


def create(
    *, session: Session, manajemen_rbac_create: ManajemenRBACCreate
) -> ManajemenRBAC:
    data = ManajemenRBAC.model_validate(manajemen_rbac_create)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> ManajemenRBACResponses:
    count_statement = select(func.count()).select_from(ManajemenRBAC)
    count = session.exec(count_statement).one()
    statement = select(ManajemenRBAC)
    st_select_all = session.exec(statement).all()

    manajemen_rbacs = [
        ManajemenRBAC.model_validate(manajemen_rbac) 
        for manajemen_rbac in st_select_all
    ]
    return ManajemenRBACResponses(data=manajemen_rbacs, count=count)


def read_one(*, session: Session, id: int) -> Any:
    return session.get(ManajemenRBAC, id)


def update(
    *, 
    session: Session, 
    db_manajemen_rbac: ManajemenRBAC, 
    manajemen_rbac_update: ManajemenRBACUpdate
) -> ManajemenRBAC:
    data = manajemen_rbac_update.model_dump(exclude_unset=True)

    db_manajemen_rbac.sqlmodel_update(data)

    session.add(db_manajemen_rbac)
    session.commit()
    session.refresh(db_manajemen_rbac)

    return db_manajemen_rbac


def delete(*, session: Session, manajemen_rbac: ManajemenRBAC) -> Message:
    session.delete(manajemen_rbac)
    session.commit()

    return Message(message="Role deleted successfully")

