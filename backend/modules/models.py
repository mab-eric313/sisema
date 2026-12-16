from sqlmodel import SQLModel

from modules.anggaran.anggaran_model import Anggaran
from modules.aspirasi.aspirasi_model import Aspirasi
from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import AspirasiTindakLanjut
from modules.auth.auth_model import *
from modules.evaluasi.evaluasi_model import Evaluasi
from modules.item.item_model import Item
from modules.jabatan.jabatan_model import Jabatan
from modules.keanggotaan.keanggotaan_model import Keanggotaan
from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBAC
from modules.pengawasan.pengawasan_model import Pengawasan
from modules.pengawasan_temuan.pengawasan_temuan_model import PengawasanTemuan
from modules.periode_kepengurusan.periode_kepengurusan_model import PeriodeKepengurusan
from modules.persidangan.persidangan_model import Persidangan
from modules.program_kerja.program_kerja_model import ProgramKerja
from modules.repositori.repositori_model import Repositori
from modules.repositori_versi.repositori_versi_model import RepositoriVersi
from modules.role.role_model import Role
from modules.transaksi.transaksi_model import TransaksiKeuangan
from modules.unit.unit_model import Unit
from modules.user.user_model import User
from modules.user_role.user_role_model import UserRole


class Message(SQLModel):
    message: str
