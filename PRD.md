# PRD — Product Requirements Document

**SISEMA (*Sistem Informasi Senat Mahasiswa UISI*)** — Single Source of Truth untuk pengembangan fitur backend & frontend.

---

## 1. Ringkasan Produk (Product Overview)

### 1.1 Tujuan

SISEMA adalah sistem informasi internal Senat Mahasiswa Universitas Islam Industri (UISI) yang mengelola siklus hidup Program Kerja—dari perencanaan, pelaksanaan, dokumentasi, hingga evaluasi—serta menyediakan mekanisme pengawasan berstruktur dengan temuan dan tindak lanjut. Sistem ini juga menangani keanggotaan senate, aspirasi mahasiswa, persidangan/perkara, dan basis RBAC dinamis berbasis database.

### 1.2 Pengguna & Scope

| Kelompok User | Deskripsi |
|---|---|
| **Pengurus Senat** | ADMIN, KASEMA, SEKJ, ASSEKJ1/2, BPI, KOORLEG, KOORYUD, KOM1–4, BMIP |
| **Mahasiswa** | Mengirimkan aspirasi melalui form publik (anonim/dikenal) |
| **Superuser / Admin Sistem** | Mengelola akun, role, dan matriks izin RBAC |

Scope mencakup 8 domain manajemen bisnis (`AKUN`, `PROGRAM_KERJA`, `REPOSITORI_DOKUMEN`, `KEUANGAN`, `EVALUASI`, `PENGAWASAN`, `ASPIRASI`, `PERSIDANGAN`) plus modul inti template (`auth`, `user`, `role`, `user_role`).

### 1.3 Arsitektur Teknis Singkat

```
┌─────────────────┐        ┌──────────────────┐        ┌───────────────┐
│   Frontend      │◄──────►│    Backend       │◄──────►│ PostgreSQL    │
│ React 19 + TS   │ HTTP   │ FastAPI + SQLModel │ DB     │ :5432/sisema  │
│ Tailwind v4     │        │ Alembic migrasi   │        └───────────────┘
│ shadcn/ui       │        │ JWT auth (Bearer) │
│ TanStack Router │        │ Cloudinary upload │
│                 │        │ SMTP email        │
└─────────────────┘        └──────────────────┘
```

- **Backend**: Python ≥3.14, `uv` package manager, folder `backend/modules/<domain>/`.
- **Frontend**: Bun runtime, Biome linter, `@hey-api/openapi-ts` generate client SDK dari OpenAPI spec.
- **Styling**: Semantic token Tailwind v4 (`bg-background`, `bg-card`, dll.), dua warna utama Light/Dark mode via class `.dark`. Aksen brand: FastAPI Teal `#009485`.

---

## 2. Daftar Role & Matriks Hak Akses (RBAC)

### 2.1 Role Organisasi

| Enum Code | Nama Lengkap | Peran dalam Senate |
|---|---|---|
| `ADMIN` | Admin Sistem | Superuser teknis; mengelola seluruh fitur termasuk CRUD akun & RBAC |
| `KASEMA` | Ketua Senat Mahasiswa | Pimpinan utama; approve proker & anggaran |
| `SEKJ` | Sekretaris Jenderal | Administrasi harian; read-only ke most modules |
| `ASSEKJ1` | Asisten Sekretaris I | Support sekretaris |
| `ASSEKJ2` | Asisten Sekretaris II | Support sekretaris |
| `BPI` | Badan Pengawasan Internal | Pembina semua kegiatan; CRUD penuh di Evaluasi & Pengawasan |
| `KOORLEG` | Koordinator Legislasi/Yudisial | Oversight lintas komisi; R+U di Pengawasan, Aspirasi, Persidangan |
| `KOORYUD` | Koordinator Yudisial | Judicial oversight |
| `KOM1` | Komisi I (Legislasi) | Oversight legislatif; R di Proker; CRUD di Repositori (khusus KDKM/Tap) |
| `KOM2` | Komisi II (Pengawasan) | **CRUD penuh di Pengawasan** |
| `KOM3` | Komisi III (Aspirasi) | CRUD di Aspirasi |
| `KOM4` | Komisi IV (Kepaniteraan) | Read-only di Proker & Repositori |
| `BMIP` | Badan Media & Informasi Publik | Download Repositori; read-only others |

### 2.2 Matriks Hak Akses CRUD per Domain Manajemen

Sumber: `references/RBAC_SISEMA.csv` + `ManajemenRBACEnum` di `backend/modules/manajemen_rbac/manajemen_rbac_model.py`.

Legend: **CRUD** = Create, Read, Update, Delete · **R** = Read only · **R, U** = Read & Update · **(Approve)** = aksi update khusus persetujuan · **Download** = akses baca untuk unduh · **-** = tidak ada akses.

| Modul (Domain) | ADMIN | KASEMA | SEKJ | BPI | KOORLEG | KOM1 | KOM2 | KOM3 | KOM4 | BMIP |
|---|---|---|---|---|---|---|---|---|---|---|
| **AKUN & RBAC** | CRUD | R | R | R | - | - | - | - | - | - |
| **PROGRAM KERJA** | CRUD | R, U (Approve) | CRUD | R | R, U | R | R | R | R | R |
| **REPOSITORI DOKUMEN** | CRUD | R | CRUD | R | R | CRUD (KDKM/Tap) | R | R | R | R (Download) |
| **KEUANGAN & ANGGARAN** | CRUD | R, U (Approve) | CRUD | R | R | R | R | R | R | R |
| **EVALUASI INTERNAL** | CRUD | R | R | CRUD | - | - | - | - | - | - |
| **PENGAWASAN** | CRUD | R | R | CRUD | R, U | - | CRUD | - | - | - |
| **ASPIRASI** | CRUD | R | R | CRUD | R, U | - | - | CRUD | - | - |
| **PERSIDANGAN** | CRUD | R | R | CRUD | R, U | R | - | - | CRUD | - |

**Catatan penting:**
- Setiap modul menggunakan endpoint-protection middleware `RequireManajemenAccess(nama_manajemen=ManajemenRBACEnum.<DOMAIN>, crud_action=PermissionEnum.<ACTION>)` dari `backend/api/deps.py`.
- Sidebar visibility & tombol aksi frontend dibatasi berdasarkan izin `READ` (sidebar) dan `CREATE`/`UPDATE`/`DELETE` (tombol), tapi **backend tetap menjadi otoritas terakhir**.
- Database tabel `manajemen_rbac` menyimpan mapping `(id_role, nama_domain, permission_set)` secara dinamis — memungkinkan perubahan hak akses tanpa kode.

---

## 3. Status Modul & Peta Fitur (Feature Roadmap)

Hasil pengecekan real kode di `backend/modules/` dan `frontend/src/routes/_layout/`.

### 3.1 Modul Inti Template (Core)

| Modul | Folder Backend | Backend Status | Folder Frontend | Frontend Status |
|---|---|---|---|---|
| `auth` | `backend/modules/auth/` | ✅ Selesai (login/register/JWT/token refresh) | _(routes autentikasi)_ | ✅ Selesai (login, signup, recover, reset) |
| `user` | `backend/modules/user/` | ✅ Selesai (CRUD user via admin) | `_layout/users.tsx` | ✅ Selesai |
| `role` | `backend/modules/role/` | ✅ Selesai (CRUD role) | `_layout/roles.tsx` | ✅ Selesai |
| `user_role` | `backend/modules/user_role/` | ✅ Selesai (assign role ke user) | _(no explicit route; managed via users or RBAC panel)_ | ⚠️ Terintegrasi via manajemen akun |
| `manajemen_rbac` | `backend/modules/manajemen_rbac/` | ✅ Selesai (CRUD mapping permission) | `_layout/manajemen-rbac.tsx` | ✅ Selesai |
| `utils` | `backend/modules/utils/` | ✅ Selesai (health check, messages) | N/A | N/A |

### 3.2 Modul Bisnis Domain

| Modul (ManajemenRBACEnum) | Folder Backend | Backend Status | Frontend Status | Keterangan |
|---|---|---|---|---|
| **UNIT** | `backend/modules/unit/` | ✅ Selesai (CRUD unit organisasi) | ❌ Belum ada halaman khusus | Model & CRUD API sudah selesai; belum ada route frontend khusus |
| **PROGRAM_KERJA** | `backend/modules/program_kerja/` | ✅ Selesai (CRUD proker + relasi `unit` dan `periode_kepengurusan`, termasuk endpoint `options`) | ✅ Selesai (daftar, pencarian, filter, paginasi, dan CRUD) | Periode kepengurusan wajib. Lihat §4.2. |
| **REPOSITORI_DOKUMEN** | `backend/modules/repositori/` + `repositori_versi/` | ✅ Selesai (CRUD dokumen + upload Cloudinary versi) | ❌ Belum ada halaman khusus | Upload file → Cloudinary simpan `id_public`, `link_file`, `resource_type`. Belum ada halaman frontend. |
| **KEUANGAN** | `backend/modules/anggaran/` + `anggaran_detail/` + `transaksi/` | ✅ **SELESAI** (CRUD anggaran, detail, transaksi) | ✅ **SELESAI** (daftar, filter, CRUD anggaran, detail transaksi) | Tabel ERD: `anggaran`, `anggaran_detail`, `transaksi_keuangan`. Endpoint + migration lengkap. Lihat §4.6 |
| **EVALUASI** | `backend/modules/evaluasi/` | ✅ **SELESAI** (CRUD evaluasi + publish draft→final) | ✅ **SELESAI** (daftar, filter, CRUD evaluasi, detail) | Tabel ERD: `evaluasi`. Endpoint + migration lengkap. Lihat §4.4 |
| **PENGAWASAN** | `backend/modules/pengawasan/` + `pengawasan_temuan/` | ✅ **SELESAI** (CRUD pengawasan & temuan) | ❌ **BELUM DIKERJAKAN** | Tabel `pengawasan` + `pengawasan_temuan` & endpoint CRUD sudah ada; halaman UI belum dibuat. Lihat §4.5 |
| **ASPIRASI** | `backend/modules/aspirasi/` + `aspirasi_tindak_lanjut/` | ✅ **SELESAI** (CRUD, RBAC, anonimisasi identitas, tindak lanjut, dan migrasi) | ✅ **SELESAI** (daftar, filter, CRUD, detail, tindak lanjut) | Backend dan frontend selesai; `id_periode_kepengurusan` opsional sesuai aturan §4.7. |
| **PERSIDANGAN** | _(belum ada folder)_ | ❌ **BELUM DIKERJAKAN** | ❌ **BELUM DIKERJAKAN** | Tabel ERD: `persidangan`. Lihat §4.8 |

### 3.3 Modul & Tabel Pendukung Organisasi

| Modul / Tabel | Folder Backend | Status Backend | Status Frontend | Keterangan |
|---|---|---|---|---|
| `periode_kepengurusan` | `backend/modules/periode_kepengurusan/` | ✅ Selesai (CRUD) | ❌ Belum ada halaman khusus | Tahun mulai–berakhir kepengurusan. Direferensikan oleh `program_kerja` (FK wajib), `keanggotaan`, dan `aspirasi` |
| `jabatan` | `backend/modules/jabatan/` | ✅ Selesai (CRUD) | ❌ Belum ada halaman khusus | Definisi jabatan senat. Direferensikan oleh `keanggotaan` |
| `keanggotaan` | `backend/modules/keanggotaan/` | ✅ Selesai (CRUD + detail relasi) | ❌ Belum ada halaman khusus | Keanggotaan `user` → `unit` + `jabatan` + `periode_kepengurusan` |
| `audit_log` | _(belum ada folder)_ | ❌ Belum dikerjakan | ❌ Belum dikerjakan | Log aktivitas CRUD/login/logout/approve/reject (opsional, direferensikan semua modul) |
| **Database Seeder** | `backend/scripts/seeder.py` | ✅ Selesai | N/A | 13 `user`, 13 `jabatan`, 13 `keanggotaan` (per role) + 1–2 data contoh tiap tabel operasional |

---

## 4. Spesifikasi Detail Per Modul

---

### 4.1 AKUN & RBAC ✅ [SELESAI]

**Tujuan**: Manajemen pengguna (registrasi, login, JWT auth), role organization, dan dinamika mapping hak akses per role × domain.

**Entitas**:
- `User` — id, email, hashed_password, full_name, is_active, is_superuser, created_at
- `Role` — id, nama, is_unique
- `UserRole` — id, id_role (FK), id_user (FK)
- `ManajemenRBAC` — id, nama (ManajemenRBACEnum), id_role (FK), permission (PostgreSQL ARRAY[PermissionEnum])

**Status**: Implementasi backend dan frontend lengkap. Admin bisa CRUD user, assign role, dan CRUD mapping permission.

---

### 4.2 PROGRAM KERJA ✅ [SELESAI]

**Tujuan**: Memplanning, mencatat, dan melacak Program Kerja setiap unit senate.

**Entitas & Relasi**:
- `ProgramKerja` ← FK `id_unit` → `Unit`
- `ProgramKerja` ← FK wajib `id_periode_kepengurusan` → `PeriodeKepengurusan`
- `ProgramKerja` → `Repositori` (1:N)
- `ProgramKerja` → `Anggaran` (1:N)
- `ProgramKerja` → `Evaluasi` (1:N)
- `ProgramKerja` → `Pengawasan` (1:N)

**Kolom ProgramKerja**: id, id_unit, nama, deskripsi, tujuan, tanggal_mulai, tanggal_berakhir, status (rencana/berjalan/selesai/dibatalkan), indikator_keberhasilan, id_periode_kepengurusan (FK wajib).

**Validasi Bisnis**:
- `status` default = "rencana"
- Range tanggal: `tanggal_berakhir` > `tanggal_mulai`
- Status tersebut menunjukkan pelaksanaan, bukan persetujuan. KASEMA sementara hanya dapat membaca melalui UI Program Kerja; backend masih menggunakan izin `UPDATE` umum. Alur persetujuan khusus belum tersedia.

**Status Implementasi**: Backend CRUD (`/api/v1/program-kerja/`) dan relasi wajib `periode_kepengurusan` selesai, termasuk endpoint `GET /api/v1/program-kerja/options`. Route `/program-kerja` menyediakan pencarian nama, filter unit/periode/status, paginasi, serta dialog Tambah, Detail, Edit, dan Hapus. Menu dan akses halaman mensyaratkan `PROGRAM_KERJA.READ`. Pilihan unit dan periode diambil dari `GET /api/v1/program-kerja/options` dengan izin yang sama, sehingga tidak bergantung pada `AKUN.READ`. Aksi CRUD mengikuti RBAC dinamis, dengan pengecualian KASEMA di atas. Matriks default untuk KOM1 memberi akses baca; UI mengikuti izin aktual di database.

---

### 4.3 REPOSITORI DOKUMEN 🟡 [BACKEND SELESAI · FRONTEND BELUM]

**Tujuan**: Arsipkan semua dokumen resmi senate — keputusan, tap, laporan — dengan riwayat versi.

**Entitas & Relasi**:
- `Repositori` — id, nama_dokumen, jenis_dokumen, created_at
- `RepositoriVersi` — id, id_repositori (FK), id_public (Cloudinary), nama_file, link_file, versi, resource_type (raw/image), id_uploaded_by (FK user), created_at

**Upload File Flow**:
1. Endpoint POST `/api/v1/repositori/` menerima form data + file binary.
2. Service upload ke Cloudinary (`folder: sisema/{folder}`).
3. Simpan metadata versi di `RepositoriVersi` (`id_public`, `link_file`, `resource_type`).

**Validasi Bisnis**:
- Cascade delete: `Repositori` → `RepositoriVersi` (`ondelete="CASCADE"` di FK, `cascade_delete=True` di Relationship).
- KB/KDKM/Terhimpun Peraturan Mahkamah (Tap): khusus KOM1 boleh CRUD.

**Status Implementasi**: Backend CRUD + upload Cloudinary selesai (`/api/v1/repositori/`); halaman frontend belum dibuat.

---

### 4.4 EVALUASI INTERNAL ✅ [SELESAI]

#### 4.4.1 Tujuan & Alur Pengguna

Evaluasi Internal dipakai untuk menilai capaian Program Kerja setelah/masa pelaksanaannya. User yang berhak (ADMIN, BPI) mengisi capaian, kendala, rekomendasi, memberi nilai kualitatif, lalu mengubah status dari draft ke final.

**User flow**:
1. Buka halaman Evaluasi → klik "Tambah Evaluasi".
2. Pilih Program Kerja target → isi tanggal, capaian, kendala (opsional), rekomendasi (opsional), pilih nilai.
3. Simpan sebagai `draft` atau langsung `final`.
4. Evaluasi yang sudah `final` dapat ditinjau oleh KASEMA & SEKJ (read-only).

#### 4.4.2 Entitas & Skema Data

Tabel ERD: `evaluasi` (`references/database/erd_diagram.sql` line 157–181).

| Kolom | Tipe (Python/SQLModel) | Constraint | Keterangan |
|---|---|---|---|
| `id` | `int` (PK auto-increment) | NOT NULL | Primary key |
| `id_program_kerja` | `int` (FK → program_kerja.id) | NOT NULL | Proker yang dievaluasi |
| `id_user` | `int` (FK → user.id) | NOT NULL | Pembuat evaluasi |
| `tanggal` | `datetime` | NOT NULL | Tanggal penilaian |
| `capaian` | `str = Field(sa_column=Column(Text))` | NOT NULL | Capaian proker |
| `kendala` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Kendala encountered |
| `rekomendasi` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Rekomendasi perbaikan |
| `nilai` | `StrEnum` ("sangat_baik", "baik", "cukup", "kurang", "sangat_kurang") | NOT NULL | Penilaian kualitatif |
| `status` | `StrEnum` ("draft", "final") | NOT NULL | Dokumen evaluation |

**Relasi parent-child**: Satu Program Kerja → banyak Evaluasi (1:N). Tidak ada cascade delete karena evaluasi adalah arsip sejarah.

**Upload file**: Tidak ada kolom attachment/file di ERD evaluasi. Jika perlu bukti lampiran, tambah kolom tipe `repositori_versi` atau gunakan `repositori` terpisah.

#### 4.4.3 Aturan Bisnis & Validasi

- Hanya role **ADMIN**, **BPI** yang bisa CREATE.
- **KASEMA** & **SEKJ** hanya READ.
- Field `capaian` wajib diisi; `kendala` & `rekomendasi` opsional.
- Validasi: satu evaluasi tidak boleh memiliki duplikat untuk satu proker di satu tanggal (cek uniqueness).

#### 4.4.4 Kebutuhan Halaman UI

```text
frontend/src/
├── routes/_layout/evaluasi.tsx              # Halaman daftar evaluasi
├── components/Evaluasi/
│   ├── AddEvaluasi.tsx                      # Dialog form create
│   ├── EditEvaluasi.tsx                     # Dialog form update
│   ├── DeleteEvaluasi.tsx                   # Dialog konfirmasi hapus
│   ├── EvaluasiActionsMenu.tsx              # DropdownEdit/Hapus/Lihat
│   └── columns.tsx                          # Kolom @tanstack/react-table
└── components/Pending/
    └── PendingEvaluasi.tsx                  # Skeleton loader
```

Sidebar label: `"Evaluasi"` dengan ikon `ClipboardCheck`.

**Status implementasi**: Backend (CRUD + publish draft→final) dan frontend (halaman `_layout/evaluasi.tsx`, dialog Add/Edit/Detail/Delete, actions menu, kolom tabel, skeleton `PendingEvaluasi`, menu sidebar berbasis izin `EVALUASI` READ) **selesai**. Endpoint list mengembalikan `{data, count}` yang benar (lihat §4.9).

---

### 4.5 PENGAWASAN & TEMUAN 🟡 [BACKEND SELESAI · FRONTEND BELUM]

> **Status implementasi**: Backend untuk `pengawasan` (`/api/v1/pengawasan/`) dan `pengawasan_temuan` (`/api/v1/pengawasan-temuan/`) beserta migrasi (`cbbac23cff7c_initialize_schemas.py`) **sudah selesai**. Halaman frontend (`_layout/pengawasan.tsx` & `components/Pengawasan/`) **belum dikerjakan**. *(Catatan: cek `ondelete="CASCADE"` pada `id_pengawasan` dan enum `StatusTindakLanjutEnum` saat menyempurnakan/menguji modul ini.)*

#### 4.5.1 Tujuan & Alur Pengguna

Pengawasan dipakai untuk memonitor pelaksanaan Program Kerja secara berkala. Proses pengawasan dicatat dengan jenis (administratif/lapangan/keuangan), status (terbuka/proses/selesai), dan kesimpulan. Ketika ditemukan masalah selama pengawasan, dicatat di tabel `pengawasan_temuan` dengan tingkat severity, rekomendasi per temuan, dan status tindak lanjut.

**User flow**:
1. Buka halaman Pengawasan → klik "Tambah Pengawasan".
2. Pilih Program Kerja target → isi tanggal, jenis pengawasan, status awal.
3. Simpan → status otomatis `"terbuka"`.
4. Saat monitoring lapangan/verifikasi dokumen: update status `"proses"` → `"selesai"` dan isi kesimpulan.
5. Tambah temuan: uraian masalah, tingkat risiko (rendah/sedang/tinggi), rekomendasi perbaikan.
6. Untuk setiap temuan: update `status_tindak_lanjut` dari "belum" → "proses" → "selesai".

#### 4.5.2 Entitas & Skema Data

**Tabel `pengawasan`** (`erd_diagram.sql` line 189–211):

| Kolom | Tipe (Python/SQLModel) | Constraint | Keterangan |
|---|---|---|---|
| `id` | `int` (PK auto-increment) | NOT NULL | Primary key |
| `id_program_kerja` | `int` (FK → program_kerja.id) | NOT NULL | Proker yang diawasi |
| `id_user` | `int` (FK → user.id) | NOT NULL | Who conducts supervision |
| `tanggal` | `datetime` | NOT NULL | Tanggal pengawasan |
| `jenis` | `str \| None = Field(default=None, max_length=255)` | NULL | administratif/lapangan/keuangan |
| `status` | `StrEnum` ("terbuka", "proses", "selesai") | NOT NULL | Fase oversight |
| `kesimpulan` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Kesimpulan akhir |

**Tabel `pengawasan_temuan`** (`erd_diagram.sql` line 360–376):

| Kolom | Tipe (Python/SQLModel) | Constraint | Keterangan |
|---|---|---|---|
| `id` | `int` (PK auto-increment) | NOT NULL | Primary key |
| `id_pengawasan` | `int` (FK → pengawasan.id) | NOT NULL | Parent pengawasan |
| `uraian` | `str = Field(sa_column=Column(Text))` | NOT NULL | Deskripsi temuan |
| `tingkat` | `StrEnum` ("rendah", "sedang", "tinggi") | NOT NULL | Severity level |
| `rekomendasi` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Rekomendasi perbaikan temuan |
| `status_tindak_lanjut` | `StrEnum` ("belum", "proses", "selesai") | NOT NULL | Follow-up status |
| `tindak_lanjut` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Tindakan yang diambil |

**Relasi**:
- `pengawasan` ← FK `id_program_kerja` → `program_kerja` (1:N)
- `pengawasan` ← FK `id_user` → `user` (1:N)
- `pengawasan_temuan` ← FK `id_pengawasan` → `pengawasan` (1:N, **harus cascade delete**)
- Sesuai konvensi AGENTS.md line 76: pasangkan `ondelete="CASCADE"` pada FK child dan `cascade_delete=True` pada Relationship parent.

**Upload file**: Tidak ada di ERD. Pertimbangkan penambahan field attachment jika diperlukan untuk bukti lapangan.

#### 4.5.3 Aturan Bisnis & Validasi

- **Komisi II (KOM2)** punya **CRUD penuh** di Pengawasan.
- **BPI** punya CRUD penuh.
- **KOORLEG** punya **Read + Update** (oversight lintas komisi).
- **ADMIN** punya CRUD penuh.
- **KASEMA & SEKJ** hanya Read.
- Default status saat create: `"terbuka"`.
- Urutan status yang valid: `terbuka` → `proses` → `selesai` (tidak boleh mundur).
- Temuan otomatis terhapus jika pengawasan parent dihapus (CASCADE).

#### 4.5.4 Kebutuhan Halaman UI

```text
frontend/src/
├── routes/_layout/pengawasan.tsx             # Halaman daftar pengawasan
├── components/Pengawasan/
│   ├── AddPengawasan.tsx                     # Dialog form create
│   ├── EditPengawasan.tsx                    # Dialog form update
│   ├── DeletePengawasan.tsx                  # Dialog konfirmasi hapus
│   ├── PengawasanActionsMenu.tsx             # DropdownMenu per baris
│   ├── PengawasanDetailSheet.tsx             # Sheet detail + daftar temuan
│   ├── AddTemuan.tsx                         # Dialog tambah temuan
│   ├── EditTemuan.tsx                        # Dialog edit temuan
│   ├── DeleteTemuan.tsx                      # Dialog hapus temuan
│   └── columns.tsx                           # Kolom tabel pengawasan
└── components/Pending/
    └── PendingPengawasan.tsx                 # Skeleton loader
```

Sidebar label: `"Pengawasan"` dengan ikon `Eye` (DESIGN.md line 150).

Halaman harus menampilkan:
- **Daftar tabel** kolom: Nama Proker, Jenis, Status, Tanggal, Kesimpulan.
- **Detail sheet** saat baris diklik: ringkasan pengawasan + subsection "Temuan" dengan badge severity (warna merah=kuning/hijau sesuai tingkat).
- Dari detail sheet, akses tambah/edit/hapus temuan.

---

### 4.6 KEUANGAN & ANGGARAN ✅ [SELESAI]

#### 4.6.1 Tujuan

Mengelola rencana anggaran dan realisasi pengeluaran/pemasukan tiap Program Kerja. Termasuk approval workflow (diajukan → disetujui/ditolak).

#### 4.6.2 Entitas & Relasi

```
Anggaran
  ├─ id_program_kerja → ProgramKerja (N:1)
  ├─ approved_by → User (N:1, nullable)
  ├─ anggaran_details → AnggganDetail (1:N)
  └─ transaksi_keuangan → TransaksiKeuangan (1:N)

AnggaranDetail
  ├─ id_anggaran → Anggaran (N:1)
  └─ uraian, jumlah, harga_satuan, subtotal

TransaksiKeuangan
  ├─ id_anggaran → Anggaran (N:1)
  ├─ id_bukti_dokumen → Repositori (N:1, required)
  └─ jenis (pemasukan/pengeluaran), nominal, keterangan, tanggal
```

**Kolom utama Anggaran**: id, id_program_kerja, tahun_anggaran, total_anggaran (DECIMAL 10,0), status (diajukan/disetujui/ditolak), approved_by (FK user, nullable), approved_at (nullable).

**RBAC**: ADMIN CRUD, KASEMA R+U(Approve), SEKJ CRUD, semua role lain R.

#### 4.6.3 Kebutuhan Halaman UI

- Halaman Daftar Anggaran dengan filter year & status.
- Dialog tambah/edit anggaran (termasuk sub-form `anggaran_detail` inline/add-row).
- Halaman Realisasi Keuangan: daftar `transaksi_keuangan` terkait anggran tertentu.
- Upload bukti transaksi → terhubung ke Repositori (`id_bukti_dokumen`).

**Status implementasi**: Backend (CRUD anggaran, detail, transaksi) dan frontend (halaman `_layout/keuangan.tsx` dengan filter status/tahun & paginasi, dialog `AddAnggaran`/`EditAnggaran`/`DetailAnggaran`/`DeleteAnggaran`, actions menu, kolom tabel, skeleton `PendingKeuangan`, menu sidebar berbasis izin `KEUANGAN` READ) **selesai**. Halaman detail menampilkan transaksi & dokumen bukti. Endpoint list mengembalikan `{data, count}` yang benar (lihat §4.9).

---

### 4.7 ASPIRASI ✅ [SELESAI]

**Tabel ERD**: `aspirasi` + `aspirasi_tindak_lanjut`.

**Tujuan**: Saluran pengaduan/masukan mahasiswa kepada senate. Bisa anonim atau teridentifikasi, dengan alur verifikasi → diproses → selesai.

**Kolom utama `aspirasi`**: id, judul, link_form, nama_lengkap, prodi (enum 11 prodi), nim, anonim (boolean, default=1), kategori, tanggal_masuk, status (masuk/diverifikasi/diproses/selesai/ditolak), prioritas (rendah/sedang/tinggi), `id_periode_kepengurusan` (nullable).

**Aturan periode**: Aspirasi tidak wajib terkait dengan periode kepengurusan karena dapat masuk kapan saja. Jangan menetapkan periode aktif secara otomatis. Kolom `id_periode_kepengurusan` tetap nullable; isi hanya bila aspirasi secara eksplisit perlu dikelompokkan atau ditugaskan ke suatu periode. Tidak diperlukan backfill maupun perubahan menjadi `NOT NULL` berdasarkan aturan saat ini.

**Status implementasi backend**: CRUD, RBAC, penyembunyian identitas pelapor ketika `anonim=true`, tindak lanjut dengan cascade delete, dan migrasi telah diuji.

**Status implementasi frontend**: Halaman `_layout/aspirasi.tsx` (daftar + filter kategori/status + pencarian), dialog `AddAspirasi`/`EditAspirasi`/`DetailAspirasi`/`DeleteAspirasi`, actions menu, kolom tabel, dan skeleton `PendingAspirasi` **selesai**. Menu sidebar muncul berdasarkan izin `ASPIRASI` READ.

**RBAC**: ADMIN CRUD, KASEMA/SEKJ/BPI R, KOORLEG R+U, KOM3 CRUD, lainnya -.

---

### 4.8 PERSIDANGAN ❌ [BELUM DIKERJAKAN]

**Tabel ERD**: `persidangan`.

**Tujuan**: Jadwal & dokumentasi sidang pleno, rapat, perkara senate.

**Kolom utama**: id, jenis (sidang pleno/rapat/dll), judul, agenda, tanggal (DATE), waktu_mulai (TIME), waktu_berakhir (TIME), tempat, status (terjadwal/berlangsung/selesai/dibatalkan), id_pimpinan (FK user), hasil (TEXT).

**RBAC**: ADMIN CRUD, KASEMA/SEKJ/BPI R, KOORLEG R+U, KOM1 R, KOM4 CRUD, lainnya -.

---

### 4.9 Hardening Backend: List Count, CORS & DB Error Handling ✅ [SELESAI]

Perbaikan lintas-modul yang menyangkut keandalan endpoint list dan penanganan error:

- **Query count yang benar**: Endpoint list Keuangan (`read_anggarans`, `read_transaksi`) dan Evaluasi (`read_evaluasies`) sebelumnya memakai `select(col(Model.id))...` lalu `.one()`, yang melempar `NoResultFound` saat tabel kosong dan `MultipleResultsFound` saat >1 baris (menyebabkan HTTP 500 saat initial fetch). Kini seluruhnya memakai `select(func.count()).select_from(Model)` + `count or 0`, konsisten dengan modul lain.
- **Regression test**: `backend/tests/api/test_keuangan_evaluasi.py` memverifikasi `count == 0` saat kosong dan `count` akurat (>1 baris) untuk kedua endpoint list.
- **CORS**: `settings.cors_origins` mengizinkan baik `http://localhost:5173` maupun `http://127.0.0.1:5173` (dan varian host lain), menggantikan `allow_origins=[FRONTEND_HOST]` tunggal.
- **DB error handling**: `OperationalError` (kegagalan koneksi database) kini ditangkap oleh exception handler global dan dikembalikan sebagai **503** dengan pesan jelas + header CORS, bukan 500 tanpa header yang tampak seperti error CORS di browser.

Aturan untuk modul baru: **selalu** gunakan `select(func.count()).select_from(Model)` untuk query hitung, jangan pernah `select(col(Model.id))` + `.one()`.

---

## 5. Konvensi Implementasi Wajib

Semua developer dan agent AI **wajib** mengikuti konvensi berikut ketika menulis kode:

### 5.1 Struktur Backend Module

Setiap modul domain di `backend/modules/<nama_domain>/`:

```
<domain>_model.py      — Table model (table=True), enums, API schemas (*Base, *Create, *Update, *Response, *Responses)
<domain>_repository.py — CRUD functions (keyword-only args, Session-based)
<domain>_controller.py — FastAPI APIRouter + endpoints dengan RBAC dependencies
```

**Aturan wajib:**
1. Register model baru di `backend/modules/models.py` agar Alembic autogenerate mendeteksi.
2. Include router baru di `backend/api/api.py`.
3. Nama domain Bahasa Indonesia snake_case (mis. `evaluasi`, `pengawasan`).
4. Setiap endpoint wajib punya `operation_id` unik snake_case.
5. GET / koleksi mengembalikan `{ "data": [...], "count": int }`; hitung `count` dengan `select(func.count()).select_from(Model)` (jangan `select(col(Model.id))` + `.one()`).
6. Schema `*Update` pakai `= None` default, ellipsis dilarang.
7. Gunakan `def` (sync), bukan `async def`, untuk endpoint yang akses SQLModel Session.
8. Timestamp: `get_datetime_utc()` dari `modules.utils.utils_service`.
9. Cascade delete pada parent-child relation: `ondelete="CASCADE"` di FK child, `cascade_delete=True` di Relationship parent.

### 5.2 Struktur Frontend Module

Setiap modul halaman di `frontend/src/`:

```
routes/_layout/<modul>.tsx           # Route + TanStack Query + Suspense
components/<Modul>/
├── Add<Entitas>.tsx                 # Dialog form create
├── Edit<Entitas>.tsx                # Dialog form update
├── Delete<Entitas>.tsx              # Dialog konfirmasi hapus
├── <Entitas>ActionsMenu.tsx         # DropdownMenu aksi baris
└── columns.tsx                      # Definisikan kolom @tanstack/react-table
components/Pending/
└── Pending<Modul>.tsx               # Skeleton loader
```

**Aturan wajib:**
- Path alias `@/` merujuk ke `src/`.
- Gunakan komponen shadcn/ui dari `@/components/ui/`.
- Semantic token Tailwind v4 saja — jangan hardcode warna.
- Form: `react-hook-form` + `zodResolver` + `@/components/ui/form`.
- Data fetching: `@/client` (generated SDK) + `@tanstack/react-query`.
- Toast feedback: `useCustomToast()`.
- Sidebar visibility berdasarkan RBAC (menu tampil jika role punya READ).

### 5.3 Konvensi Naming & Bahasa

- Bahasa UI: **Bahasa Indonesia** untuk semua modul bisnis SISEMA.
- Title Case untuk judul halaman, tombol, label sidebar.
- Sentence case untuk subjudul, helper text, pesan validasi.
- Date format ramah pengguna Indonesia (mis. `7 Des 2026`).
- Nilai kosong ditampilkan `-` dengan `text-muted-foreground`.

---

## 6. Checklist Verifikasi Sebelum Menyelesaikan Fitur

### Backend Checklist
- [ ] Model tabel didaftarkan di `modules/models.py`
- [ ] Router di-include di `api/api.py`
- [ ] Setiap endpoint punya `operation_id` snake_case
- [ ] RBAC dependency di-set di setiap endpoint
- [ ] Response kolektif format `{data:[], count:int}`
- [ ] Query count memakai `select(func.count()).select_from(Model)` (bukan `select(col(Model.id))`) agar aman saat tabel kosong atau >1 baris
- [ ] Schema `*Update` field opsional punya `= None` default
- [ ] CASCADE delete diterapkan di parent-child relations
- [ ] Timestamp pakai `get_datetime_utc()`
- [ ] Alembic migration berjalan: `uv run alembic upgrade head`
- [ ] Lintas cek berhasil: `cd backend && bash scripts/lint.sh`

### Frontend Checklist
- [ ] Halaman route terdaftar di `_layout/`
- [ ] Komponen CRUD sesuai struktur `<Modul>/Add<Entitas>.tsx` dll.
- [ ] Sidebar menu terdaftar di `AppSidebar.tsx`
- [ ] Menggunakan semantic token Tailwind — tidak hardcode warna
- [ ] Form validated dengan react-hook-form + zod
- [ ] Loading, empty state, error handling tersedia
- [ ] Light & Dark Mode konsisten
- [ ] Responsif di desktop (≥1024px) dan mobile (375px)
- [ ] Lolos lint: `cd frontend && bun run lint`
- [ ] Build sukses: `cd frontend && bun run build`

---

## 7. Prioritas Pengembangan yang Disarankan

Berdasarkan ketergantungan antar-modul, urutan prioritas logis:

1. **[DONE]** KEUANGAN — backend + frontend selesai; `transaksi_keuangan` referensi FK ke `repositori`, `anggaran` ke `program_kerja`.
2. **[DONE]** EVALUASI — backend + frontend selesai; dependen ke `program_kerja` dan `user`.
3. **[DONE]** ASPIRASI — backend + frontend selesai; depend on `user` dan `role`.
4. **[PRIORITY 1]** PENGAWASAN — backend `pengawasan` + `pengawasan_temuan` selesai; perlu halaman UI frontend.
5. **[PRIORITY 2]** FRONTEND MODUL BACKEND-READY — buat UI untuk `PROGRAM_KERJA`, `REPOSITORI_DOKUMEN`, serta master organisasi (`UNIT`, `JABATAN`, `PERIODE_KEPENGURUSAN`, `KEANGGOTAAN`).
6. **[PRIORITY 3]** PERSIDANGAN — backend + frontend belum dikerjakan; relative standalone, depend on `user`.
7. **[FUTURE]** AUDIT_LOG — belum ada modul maupun tabel.

---

*Dokumen ini dibuat sebagai single source of truth. Perubahan perlu dikonfirmasi ke seluruh tim sebelum implementasi.*
