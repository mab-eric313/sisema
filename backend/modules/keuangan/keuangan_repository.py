from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, col, select

from modules.keuangan.keuangan_model import (
    Anggaran,
    AnggaranCreate,
    AnggaranResponse,
    AnggaranResponses,
    AnggaranUpdate,
    StatusAnggaran,
    TransaksiKeuangan,
    TransaksiKeuanganCreate,
    TransaksiKeuanganResponse,
    TransaksiKeuanganResponses,
    TransaksiKeuanganUpdate,
)
from modules.models import Message


def _get_anggaran_or_404(session: Session, id: int) -> Anggaran:
    anggaran = session.get(Anggaran, id)
    if not anggaran:
        raise HTTPException(status_code=404, detail="Anggaran tidak ditemukan")
    return anggaran


def create_anggaran(
    *, session: Session, data_in: AnggaranCreate
) -> Anggaran:
    data = Anggaran.model_validate(data_in)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


def read_anggarans(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 200,
    id_program_kerja: int | None = None,
) -> AnggaranResponses:
    count_statement = select(func.count()).select_from(Anggaran)
    statement = select(Anggaran).order_by(col(Anggaran.id).asc())

    if id_program_kerja is not None:
        count_statement = count_statement.where(Anggaran.id_program_kerja == id_program_kerja)
        statement = statement.where(Anggaran.id_program_kerja == id_program_kerja)

    count = session.exec(count_statement).one()
    rows = session.exec(statement.offset(skip).limit(limit)).all()

    anggarans = [Anggaran.model_validate(a) for a in rows]
    return AnggaranResponses(data=anggarans, count=count or 0)


def read_anggaran(
    *, session: Session, id: int
) -> AnggaranResponse:
    anggaran = _get_anggaran_or_404(session, id)
    return AnggaranResponse(**{c.name: getattr(anggaran, c.name) for c in Anggaran.__table__.columns})


def update_anggaran(
    *,
    session: Session,
    id: int,
    data_in: AnggaranUpdate,
    updated_by_role: str | None = None,
    updated_by_user_id: str | None = None,
) -> Anggaran:
    anggaran = _get_anggaran_or_404(session, id)
    data = data_in.model_dump(exclude_unset=True, exclude_none=True)

    # KASEMA boleh approve/reject hanya jika status masih "diajukan"
    if updated_by_role == "KASEMA":
        target_status = data.get("status")
        if target_status:
            current_status = anggaran.status
            if current_status != StatusAnggaran.DIAJUKAN:
                raise HTTPException(
                    status_code=400,
                    detail="Hanya anggaran dengan status 'diajukan' yang dapat disetujui/ditolak"
                )
            if target_status not in (StatusAnggaran.DISETUJUI, StatusAnggaran.DITOLAK):
                raise HTTPException(
                    status_code=400,
                    detail="KASEMA hanya dapat mengubah status menjadi 'disetujui' atau 'ditolak'"
                )
            anggaran.approved_at = anggaran.approved_at or None
            anggaran.approved_by = None

    data.pop("approved_by", None)
    data.pop("approved_at", None)

    for key, value in data.items():
        setattr(anggaran, key, value)

    session.add(anggaran)
    session.commit()
    session.refresh(anggaran)
    return anggaran


def delete_anggaran(*, session: Session, id: int) -> Message:
    anggaran = _get_anggaran_or_404(session, id)
    session.delete(anggaran)
    session.commit()
    return Message(message="Anggaran berhasil dihapus")


# --- Transaksi Keuangan CRUD ---


def _get_transaksi_or_404(session: Session, id: int) -> TransaksiKeuangan:
    transaksi = session.get(TransaksiKeuangan, id)
    if not transaksi:
        raise HTTPException(status_code=404, detail="Transaksi keuangan tidak ditemukan")
    return transaksi


def create_transaksi(
    *, session: Session, anggaran_id: int, data_in: TransaksiKeuanganCreate
) -> TransaksiKeuangan:
    anggaran = _get_anggaran_or_404(session, anggaran_id)

    # Validasi bukti dokumen exist
    from modules.repositori.repositori_model import Repositori
    bukti = session.get(Repositori, data_in.id_bukti_dokumen)
    if not bukti:
        raise HTTPException(
            status_code=400,
            detail=f"Dokumen bukti dengan ID {data_in.id_bukti_dokumen} tidak ditemukan"
        )

    data = TransaksiKeuangan.model_validate(data_in)
    anggaran.transaksi_keuangans.append(data)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


def read_transaksi(
    *,
    session: Session,
    anggaran_id: int,
    skip: int = 0,
    limit: int = 200,
    jenis: str | None = None,
) -> TransaksiKeuanganResponses:
    base_where = TransaksiKeuangan.id_anggaran == anggaran_id
    if jenis:
        base_where = base_where.and_(TransaksiKeuangan.jenis == jenis)

    count_statement = select(func.count()).select_from(TransaksiKeuangan).where(base_where)
    statement = select(TransaksiKeuangan).where(base_where).order_by(col(TransaksiKeuangan.id).asc())

    count = session.exec(count_statement).one()
    rows = session.exec(statement.offset(skip).limit(limit)).all()

    transaksis = [TransaksiKeuangan.model_validate(t) for t in rows]
    return TransaksiKeuanganResponses(data=transaksis, count=count or 0)


def read_transaksi_one(
    *, session: Session, anggaran_id: int, id: int
) -> TransaksiKeuanganResponse:
    transaksi = _get_transaksi_or_404(session, id)
    if transaksi.id_anggaran != anggaran_id:
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan untuk anggaran ini")
    return TransaksiKeuanganResponse(**{c.name: getattr(transaksi, c.name) for c in TransaksiKeuangan.__table__.columns})


def update_transaksi(
    *,
    session: Session,
    anggaran_id: int,
    id: int,
    data_in: TransaksiKeuanganUpdate,
) -> TransaksiKeuangan:
    transaksi = _get_transaksi_or_404(session, id)
    if transaksi.id_anggaran != anggaran_id:
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan untuk anggaran ini")

    data = data_in.model_dump(exclude_unset=True, exclude_none=True)

    # Validasi bukti dokumen jika diubah
    if "id_bukti_dokumen" in data:
        from modules.repositori.repositori_model import Repositori
        bukti = session.get(Repositori, data["id_bukti_dokumen"])
        if not bukti:
            raise HTTPException(
                status_code=400,
                detail=f"Dokumen bukti dengan ID {data['id_bukti_dokumen']} tidak ditemukan"
            )

    for key, value in data.items():
        setattr(transaksi, key, value)

    session.add(transaksi)
    session.commit()
    session.refresh(transaksi)
    return transaksi


def delete_transaksi(
    *, session: Session, anggaran_id: int, id: int
) -> Message:
    transaksi = _get_transaksi_or_404(session, id)
    if transaksi.id_anggaran != anggaran_id:
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan untuk anggaran ini")
    session.delete(transaksi)
    session.commit()
    return Message(message="Transaksi keuangan berhasil dihapus")
