from datetime import timedelta, datetime

from sqlmodel import Session, select
from sqlmodel.sql.expression import SelectOfScalar

from core.config import settings
from core.db import engine, init_db
from modules.anggaran.anggaran_model import Anggaran, StatusAnggaran
from modules.anggaran_detail.anggaran_detail_model import AnggaranDetail
from modules.aspirasi.aspirasi_model import (
    Aspirasi,
    PrioritasAspirasi,
    ProdiAspirasi,
    StatusAspirasi,
)
from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import (
    AspirasiTindakLanjut,
)
from modules.evaluasi.evaluasi_model import Evaluasi, NilaiEvaluasi, StatusEvaluasi
from modules.jabatan.jabatan_model import Jabatan
from modules.keanggotaan.keanggotaan_model import Keanggotaan, KeanggotaanStatusEnum
from modules.pengawasan.pengawasan_model import Pengawasan, PengawasanStatusEnum
from modules.pengawasan_temuan.pengawasan_temuan_model import (
    PengawasanTemuan, 
    TemuanTingkatEnum,
    StatusTindakLanjutEnum,
)
from modules.persidangan.persidangan_model import (
    Persidangan, PersidanganStatus
)
from modules.periode_kepengurusan.periode_kepengurusan_model import (
    PeriodeKepengurusan,
)
from modules.program_kerja.program_kerja_model import ProgramKerja, StatusEnum
from modules.repositori.repositori_model import Repositori
from modules.repositori_versi.repositori_versi_model import (
    RepositoriVersi,
    ResourceType,
)
from modules.role.role_model import Role, RoleEnum
from modules.transaksi.transaksi_model import JenisTransaksi, TransaksiKeuangan
from modules.unit.unit_model import Unit
from modules.user import user_repository as user_crud
from modules.user.user_model import User, UserCreate
from modules.utils.utils_service import get_datetime_utc, get_time_wib

DEFAULT_SEED_PASSWORD = "Password123!"

ROLE_METADATA: dict[RoleEnum, tuple[str, str]] = {
    RoleEnum.ADMIN: ("Admin Sistem", "Kesekretariatan"),
    RoleEnum.KASEMA: ("Ketua Senat Mahasiswa", "Pimpinan"),
    RoleEnum.SEKJ: ("Sekretaris Jenderal", "Kesekretariatan"),
    RoleEnum.ASSEKJ1: ("Asisten Sekretaris Jenderal I", "Kesekretariatan"),
    RoleEnum.ASSEKJ2: ("Asisten Sekretaris Jenderal II", "Kesekretariatan"),
    RoleEnum.BPI: ("Badan Pengawas Internal", "Badan Pengawas Internal"),
    RoleEnum.KOORLEG: ("Koordinator Legislasi", "Pimpinan"),
    RoleEnum.KOORYUD: ("Koordinator Yudikatif", "Pimpinan"),
    RoleEnum.KOM1: ("Komisi I (Legislasi)", "Komisi I (Legislasi)"),
    RoleEnum.KOM2: ("Komisi II (Pengawasan)", "Komisi II (Pengawasan)"),
    RoleEnum.KOM3: ("Komisi III (Aspirasi)", "Komisi III (Aspirasi)"),
    RoleEnum.KOM4: ("Komisi IV (Kepaniteraan)", "Komisi IV (Kepaniteraan)"),
    RoleEnum.BMIP: ("BMIP (Media & Publikasi)", "BMIP (Media & Publikasi)"),
}


def _get_or_create[T](session: Session, statement: SelectOfScalar[T], instance: T) -> T:
    existing = session.exec(statement).first()
    if existing is not None:
        return existing
    session.add(instance)
    session.commit()
    session.refresh(instance)
    return instance


def seed_users_and_jabatan(
    session: Session,
) -> tuple[dict[RoleEnum, User], dict[RoleEnum, Jabatan], dict[str, Unit]]:
    users_by_role: dict[RoleEnum, User] = {}
    jabatans_by_role: dict[RoleEnum, Jabatan] = {}
    units_by_name: dict[str, Unit] = {}

    for role_enum, (jabatan_nama, unit_nama) in ROLE_METADATA.items():
        role_obj = session.exec(
            select(Role).where(Role.nama == role_enum.value)
        ).first()

        if role_enum == RoleEnum.ADMIN:
            user = session.exec(
                select(User).where(User.email == settings.FIRST_SUPERUSER)
            ).first()
            if user is None:
                user = user_crud.create_user(
                    session=session,
                    user_create=UserCreate(
                        email=settings.FIRST_SUPERUSER,
                        full_name=jabatan_nama,
                        password=settings.FIRST_SUPERUSER_PASSWORD,
                        is_superuser=True,
                        id_role=role_obj.id if role_obj else None,
                    ),
                )
        else:
            email = f"{role_enum.value.lower()}@example.com"
            user = user_crud.get_user_by_email(session=session, email=email)
            if user is None:
                user = user_crud.create_user(
                    session=session,
                    user_create=UserCreate(
                        email=email,
                        full_name=jabatan_nama,
                        password=DEFAULT_SEED_PASSWORD,
                        is_active=True,
                        is_superuser=False,
                        id_role=role_obj.id if role_obj else None,
                    ),
                )
        users_by_role[role_enum] = user

        jabatans_by_role[role_enum] = _get_or_create(
            session,
            select(Jabatan).where(Jabatan.nama == jabatan_nama),
            Jabatan(nama=jabatan_nama, deskripsi=f"Jabatan {jabatan_nama}"),
        )

        if unit_nama not in units_by_name:
            units_by_name[unit_nama] = _get_or_create(
                session,
                select(Unit).where(Unit.nama == unit_nama),
                Unit(nama=unit_nama, deskripsi=f"Unit kerja {unit_nama}"),
            )

    return users_by_role, jabatans_by_role, units_by_name


def seed_all(session: Session) -> None:
    init_db(session)

    users_by_role, jabatans_by_role, units_by_name = seed_users_and_jabatan(session)

    # Periode Kepengurusan (2 data)
    periode_aktif = _get_or_create(
        session,
        select(PeriodeKepengurusan).where(
            PeriodeKepengurusan.tahun_mulai == 2025,
            PeriodeKepengurusan.tahun_berakhir == 2026,
        ),
        PeriodeKepengurusan(tahun_mulai=2025, tahun_berakhir=2026),
    )
    _get_or_create(
        session,
        select(PeriodeKepengurusan).where(
            PeriodeKepengurusan.tahun_mulai == 2026,
            PeriodeKepengurusan.tahun_berakhir == 2027,
        ),
        PeriodeKepengurusan(tahun_mulai=2026, tahun_berakhir=2027),
    )
    assert periode_aktif.id is not None

    # Keanggotaan untuk setiap User yang dibuat
    for role_enum, user in users_by_role.items():
        _, unit_nama = ROLE_METADATA[role_enum]
        jabatan = jabatans_by_role[role_enum]
        unit = units_by_name[unit_nama]
        assert jabatan.id is not None and unit.id is not None

        _get_or_create(
            session,
            select(Keanggotaan).where(
                Keanggotaan.id_user == user.id,
                Keanggotaan.id_periode_kepengurusan == periode_aktif.id,
            ),
            Keanggotaan(
                id_user=user.id,
                id_unit=unit.id,
                id_jabatan=jabatan.id,
                id_periode_kepengurusan=periode_aktif.id,
                status=KeanggotaanStatusEnum.AKTIF,
            ),
        )

    now = get_datetime_utc()
    unit_kom1 = units_by_name["Komisi I (Legislasi)"]
    unit_sekj = units_by_name["Kesekretariatan"]
    assert unit_kom1.id is not None and unit_sekj.id is not None

    # Program Kerja (2 data)
    proker_1 = _get_or_create(
        session,
        select(ProgramKerja).where(ProgramKerja.nama == "Sidang Pleno KDKM"),
        ProgramKerja(
            id_unit=unit_kom1.id,
            nama="Sidang Pleno KDKM",
            deskripsi="Pembahasan dan pengesahan KDKM organisasi mahasiswa.",
            tujuan="Menetapkan landasan hukum organisasi mahasiswa UISI.",
            tanggal_mulai=now,
            tanggal_berakhir=now + timedelta(days=14),
            status=StatusEnum.BERJALAN,
            indikator_keberhasilan="KDKM disahkan tepat waktu.",
            id_periode_kepengurusan=periode_aktif.id,
        ),
    )
    proker_2 = _get_or_create(
        session,
        select(ProgramKerja).where(ProgramKerja.nama == "Rapat Koordinasi Senat"),
        ProgramKerja(
            id_unit=unit_sekj.id,
            nama="Rapat Koordinasi Senat",
            deskripsi="Sinkronisasi agenda kerja antar komisi dan BPI.",
            tujuan="Menjaga keselarasan program kerja sepanjang periode.",
            tanggal_mulai=now + timedelta(days=7),
            tanggal_berakhir=now + timedelta(days=21),
            status=StatusEnum.RENCANA,
            indikator_keberhasilan="Seluruh komisi melaporkan progres.",
            id_periode_kepengurusan=periode_aktif.id,
        ),
    )
    assert proker_1.id is not None and proker_2.id is not None

    admin_user = users_by_role[RoleEnum.ADMIN]
    kom1_user = users_by_role[RoleEnum.KOM1]

    # Repositori & RepositoriVersi (2 data masing-masing)
    repo_1 = _get_or_create(
        session,
        select(Repositori).where(Repositori.nama_dokumen == "Dokumen KDKM UISI"),
        Repositori(nama_dokumen="Dokumen KDKM UISI", jenis_dokumen="TAP"),
    )
    repo_2 = _get_or_create(
        session,
        select(Repositori).where(Repositori.nama_dokumen == "Bukti Nota Konsumsi"),
        Repositori(nama_dokumen="Bukti Nota Konsumsi", jenis_dokumen="BUKTI_KEUANGAN"),
    )

    _get_or_create(
        session,
        select(RepositoriVersi).where(
            RepositoriVersi.id_repositori == repo_1.id, RepositoriVersi.versi == 1
        ),
        RepositoriVersi(
            id_repositori=repo_1.id,
            id_public="sisema/dokumen/seed_kdkm_v1",
            nama_file="kdkm_uisi_v1.pdf",
            link_file="https://res.cloudinary.com/demo/raw/upload/seed_kdkm_v1.pdf",
            versi=1,
            resource_type=ResourceType.RAW,
            id_uploaded_by=kom1_user.id,
        ),
    )
    _get_or_create(
        session,
        select(RepositoriVersi).where(
            RepositoriVersi.id_repositori == repo_2.id, RepositoriVersi.versi == 1
        ),
        RepositoriVersi(
            id_repositori=repo_2.id,
            id_public="sisema/keuangan/seed_nota_v1",
            nama_file="nota_konsumsi_v1.jpg",
            link_file="https://res.cloudinary.com/demo/image/upload/seed_nota_v1.jpg",
            versi=1,
            resource_type=ResourceType.IMAGE,
            id_uploaded_by=admin_user.id,
        ),
    )

    # Aspirasi & AspirasiTindakLanjut (2 data masing-masing)
    aspirasi_1 = _get_or_create(
        session,
        select(Aspirasi).where(Aspirasi.judul == "Perbaikan WiFi Gedung Kuliah"),
        Aspirasi(
            judul="Perbaikan WiFi Gedung Kuliah",
            nama_lengkap="Mahasiswa Informatika",
            prodi=ProdiAspirasi.INFORMATIKA,
            nim="3012210001",
            anonim=False,
            kategori="Fasilitas",
            tanggal_masuk=now,
            status=StatusAspirasi.DIPROSES,
            prioritas=PrioritasAspirasi.TINGGI,
            id_periode_kepengurusan=periode_aktif.id,
        ),
    )
    aspirasi_2 = _get_or_create(
        session,
        select(Aspirasi).where(Aspirasi.judul == "Penambahan Jam Buka Perpustakaan"),
        Aspirasi(
            judul="Penambahan Jam Buka Perpustakaan",
            anonim=True,
            kategori="Akademik",
            tanggal_masuk=now,
            status=StatusAspirasi.MASUK,
            prioritas=PrioritasAspirasi.SEDANG,
            id_periode_kepengurusan=periode_aktif.id,
        ),
    )
    assert aspirasi_1.id is not None and aspirasi_2.id is not None

    _get_or_create(
        session,
        select(AspirasiTindakLanjut).where(
            AspirasiTindakLanjut.id_aspirasi == aspirasi_1.id,
            AspirasiTindakLanjut.tindakan == "Audiensi dengan pihak sarana prasarana",
        ),
        AspirasiTindakLanjut(
            id_aspirasi=aspirasi_1.id,
            tanggal=now,
            tindakan="Audiensi dengan pihak sarana prasarana",
            hasil="Dijadwalkan pengecekan access point minggu ini.",
        ),
    )
    _get_or_create(
        session,
        select(AspirasiTindakLanjut).where(
            AspirasiTindakLanjut.id_aspirasi == aspirasi_2.id,
            AspirasiTindakLanjut.tindakan == "Verifikasi usulan ke Komisi III",
        ),
        AspirasiTindakLanjut(
            id_aspirasi=aspirasi_2.id,
            tanggal=now,
            tindakan="Verifikasi usulan ke Komisi III",
            hasil="Menunggu rekapitulasi survei mahasiswa.",
        ),
    )

    # Anggaran, AnggaranDetail & TransaksiKeuangan (2 data masing-masing)
    anggaran_1 = _get_or_create(
        session,
        select(Anggaran).where(Anggaran.id_program_kerja == proker_1.id),
        Anggaran(
            id_program_kerja=proker_1.id,
            tahun_anggaran=2026,
            total_anggaran=1500000.0,
            status=StatusAnggaran.DISETUJUI,
            approved_by=users_by_role[RoleEnum.KASEMA].id,
            approved_at=now,
        ),
    )
    anggaran_2 = _get_or_create(
        session,
        select(Anggaran).where(Anggaran.id_program_kerja == proker_2.id),
        Anggaran(
            id_program_kerja=proker_2.id,
            tahun_anggaran=2026,
            total_anggaran=500000.0,
            status=StatusAnggaran.DIAJUKAN,
        ),
    )
    assert anggaran_1.id is not None and anggaran_2.id is not None

    _get_or_create(
        session,
        select(AnggaranDetail).where(
            AnggaranDetail.id_anggaran == anggaran_1.id,
            AnggaranDetail.uraian == "Konsumsi Peserta Sidang",
        ),
        AnggaranDetail(
            id_anggaran=anggaran_1.id,
            uraian="Konsumsi Peserta Sidang",
            jumlah=50,
            harga_satuan=20000.0,
            subtotal=1000000.0,
        ),
    )
    _get_or_create(
        session,
        select(AnggaranDetail).where(
            AnggaranDetail.id_anggaran == anggaran_1.id,
            AnggaranDetail.uraian == "Cetak Berkas & ATK",
        ),
        AnggaranDetail(
            id_anggaran=anggaran_1.id,
            uraian="Cetak Berkas & ATK",
            jumlah=10,
            harga_satuan=50000.0,
            subtotal=500000.0,
        ),
    )

    _get_or_create(
        session,
        select(TransaksiKeuangan).where(
            TransaksiKeuangan.id_anggaran == anggaran_1.id,
            TransaksiKeuangan.jenis == JenisTransaksi.PEMASUKAN,
        ),
        TransaksiKeuangan(
            id_anggaran=anggaran_1.id,
            tanggal=now,
            jenis=JenisTransaksi.PEMASUKAN,
            nominal=1500000.0,
            keterangan="Pencairan dana kemahasiswaan tahap 1",
            id_bukti_dokumen=repo_2.id,
        ),
    )
    _get_or_create(
        session,
        select(TransaksiKeuangan).where(
            TransaksiKeuangan.id_anggaran == anggaran_1.id,
            TransaksiKeuangan.jenis == JenisTransaksi.PENGELUARAN,
        ),
        TransaksiKeuangan(
            id_anggaran=anggaran_1.id,
            tanggal=now,
            jenis=JenisTransaksi.PENGELUARAN,
            nominal=1000000.0,
            keterangan="Pembayaran konsumsi sidang pleno",
            id_bukti_dokumen=repo_2.id,
        ),
    )

    # Evaluasi & Pengawasan (2 data masing-masing)
    bpi_user = users_by_role[RoleEnum.BPI]
    kom2_user = users_by_role[RoleEnum.KOM2]

    _get_or_create(
        session,
        select(Evaluasi).where(Evaluasi.id_program_kerja == proker_1.id),
        Evaluasi(
            id_program_kerja=proker_1.id,
            id_user=bpi_user.id,
            tanggal=now,
            capaian="Pembahasan draft awal berjalan 80%.",
            kendala="Keterlambatan pengumpulan draf dari beberapa komisi.",
            rekomendasi="Tetapkan batas H-3 sebelum sidang.",
            nilai=NilaiEvaluasi.BAIK,
            status=StatusEvaluasi.FINAL,
        ),
    )
    _get_or_create(
        session,
        select(Evaluasi).where(Evaluasi.id_program_kerja == proker_2.id),
        Evaluasi(
            id_program_kerja=proker_2.id,
            id_user=bpi_user.id,
            tanggal=now,
            capaian="Persiapan agenda dan undangan rapat selesai.",
            nilai=NilaiEvaluasi.SANGAT_BAIK,
            status=StatusEvaluasi.DRAFT,
        ),
    )

    pengawasan_1 = _get_or_create(
        session,
        select(Pengawasan).where(Pengawasan.id_program_kerja == proker_1.id),
        Pengawasan(
            id_program_kerja=proker_1.id,
            id_user=kom2_user.id,
            tanggal=now,
            jenis="Administratif",
            status=PengawasanStatusEnum.PROSES,
            kesimpulan="Kelengkapan berkas persidangan masih dalam pemeriksaan.",
        ),
    )
    _get_or_create(
        session,
        select(Pengawasan).where(Pengawasan.id_program_kerja == proker_2.id),
        Pengawasan(
            id_program_kerja=proker_2.id,
            id_user=kom2_user.id,
            tanggal=now,
            jenis="Lapangan",
            status=PengawasanStatusEnum.TERBUKA,
            kesimpulan="Menunggu pelaksanaan rapat koordinasi.",
        ),
    )
    assert pengawasan_1.id is not None

    _get_or_create(
        session,
        select(PengawasanTemuan).where(
            PengawasanTemuan.id_pengawasan == pengawasan_1.id,
            PengawasanTemuan.uraian.like("%Data tata tertib%"), # type: ignore
        ),
        PengawasanTemuan(
            id_pengawasan=pengawasan_1.id,
            uraian="Data tata tertib persidangan belum dilampirkan pada berkas pengajuan",
            tingkat=TemuanTingkatEnum.SEDANG,
            rekomendasi="Sekretariat segera melengkapi draf data tata tertib maksimal H-2 sebelum sidang.",
            status_tindak_lanjut=StatusTindakLanjutEnum.PROSES,
            tindak_lanjut="Sedang dalam tahap penyusunan dan pengecekan ulang oleh staf sekretariat.",
        ),
    ),
    _get_or_create(
        session,
        select(PengawasanTemuan).where(
            PengawasanTemuan.id_pengawasan == pengawasan_1.id,
            PengawasanTemuan.uraian.like("%Format penomoran surat%"), # type: ignore
        ),
        PengawasanTemuan(
            id_pengawasan=pengawasan_1.id,
            uraian="Format penomoran surat undangan belum sesuai dengan pedoman administrasi terbaru.",
            tingkat=TemuanTingkatEnum.RENDAH,
            rekomendasi="Revisi format nomor surat pada template undangan resmi.",
            status_tindak_lanjut=StatusTindakLanjutEnum.SELESAI,
            tindak_lanjut="Template surat sudah diperbarui dan disahkan.",
        ),
    )

    get_time = get_time_wib()
    _get_or_create(
        session,
        select(Persidangan).where(
            Persidangan.id_pimpinan == admin_user.id,
            Persidangan.judul.like("%KPU 2026%"), # type: ignore
        ),
        Persidangan(
            jenis="KPU",
            judul="KPU 2026",
            agenda="",
            tanggal=now,
            waktu_mulai=get_time,
            waktu_berakhir=get_time,
            tempat="Auditorium Kampus B",
            status=PersidanganStatus.BERLANGSUNG,
            id_pimpinan=admin_user.id,
            hasil="",
        )
    )



def main() -> None:
    with Session(engine) as session:
        seed_all(session)
    print("Seeding selesai.")


if __name__ == "__main__":
    main()
