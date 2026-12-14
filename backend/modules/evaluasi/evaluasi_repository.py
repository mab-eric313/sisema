from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, col, select

from modules.evaluasi.evaluasi_model import (
    Evaluasi,
    EvaluasiCreate,
    EvaluasiResponse,
    EvaluasiResponses,
    EvaluasiUpdate,
    StatusEvaluasi,
)
from modules.models import Message


def _get_evaluasi_or_404(session: Session, id: int) -> Evaluasi:
    evaluasi = session.get(Evaluasi, id)
    if not evaluasi:
        raise HTTPException(status_code=404, detail="Evaluasi tidak ditemukan")
    return evaluasi


def create_evaluasi(
    *, session: Session, data_in: EvaluasiCreate
) -> Evaluasi:
    data = Evaluasi.model_validate(data_in)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


def read_evaluasies(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 200,
    id_program_kerja: int | None = None,
    status_filter: str | None = None,
) -> EvaluasiResponses:
    count_statement = select(func.count()).select_from(Evaluasi)
    statement = select(Evaluasi).order_by(col(Evaluasi.id).asc())

    if id_program_kerja is not None:
        count_statement = count_statement.where(Evaluasi.id_program_kerja == id_program_kerja)
        statement = statement.where(Evaluasi.id_program_kerja == id_program_kerja)

    if status_filter:
        count_statement = count_statement.where(Evaluasi.status == status_filter)
        statement = statement.where(Evaluasi.status == status_filter)

    count = session.exec(count_statement).one()
    rows = session.exec(statement.offset(skip).limit(limit)).all()

    evaluasies = [Evaluasi.model_validate(e) for e in rows]
    return EvaluasiResponses(data=evaluasies, count=count or 0)


def read_evaluasi(
    *, session: Session, id: int
) -> EvaluasiResponse:
    evaluasi = _get_evaluasi_or_404(session, id)
    return EvaluasiResponse(**{c.name: getattr(evaluasi, c.name) for c in Evaluasi.__table__.columns})


def update_evaluasi(
    *,
    session: Session,
    id: int,
    data_in: EvaluasiUpdate,
    updated_by_role: str | None = None,
    updated_by_user_id: str | None = None,
) -> Evaluasi:
    evaluasi = _get_evaluasi_or_404(session, id)
    data = data_in.model_dump(exclude_unset=True, exclude_none=True)

    # Validasi publish: hanya bisa dari DRAFT ke FINAL
    target_status = data.get("status")
    if target_status:
        if target_status == StatusEvaluasi.FINAL.value:
            if evaluasi.status != StatusEvaluasi.DRAFT:
                raise HTTPException(
                    status_code=400,
                    detail="Hanya evaluasi dengan status 'draft' yang dapat dipublikasikan"
                )
        elif target_status == StatusEvaluasi.DRAFT.value:
            pass  # boleh revert ke draft

    data.pop("id_user", None)
    data.pop("created_at", None)

    for key, value in data.items():
        setattr(evaluasi, key, value)

    session.add(evaluasi)
    session.commit()
    session.refresh(evaluasi)
    return evaluasi


def delete_evaluasi(*, session: Session, id: int) -> Message:
    evaluasi = _get_evaluasi_or_404(session, id)
    session.delete(evaluasi)
    session.commit()
    return Message(message="Evaluasi berhasil dihapus")
