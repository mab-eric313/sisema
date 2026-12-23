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
| `KASEMA` | Ketua Senat Mahasiswa | Pimpinan utama; R+U di Proker (UI sementara read-only) dan Keuangan (approval status) |
| `SEKJ` | Sekretaris Jenderal | Administrasi harian; CRUD di Proker, Repositori, dan Keuangan; R di modul lain |
| `ASSEKJ1` | Asisten Sekretaris I | CRUD di Proker, Repositori, dan Keuangan; R di modul lain |
| `ASSEKJ2` | Asisten Sekretaris II | CRUD di Proker, Repositori, dan Keuangan; R di modul lain |
| `BPI` | Badan Pengawasan Internal | Pembina semua kegiatan; CRUD penuh di Evaluasi, R di Pengawasan dan modul lain |
| `KOORLEG` | Koordinator Legislasi/Yudisial | Oversight lintas komisi; R+U di Proker, Pengawasan, dan Persidangan; R di Repositori/Keuangan/Aspirasi |
| `KOORYUD` | Koordinator Yudisial | R+U di Proker, Pengawasan, dan Persidangan; R di Repositori/Keuangan/Aspirasi |
| `KOM1` | Komisi I (Legislasi) | Oversight legislatif; R di Proker; CRUD di Repositori (khusus KDKM/Tap); R di Keuangan |
| `KOM2` | Komisi II (Pengawasan) | **CRUD penuh di Pengawasan**; R di Proker, Repositori, dan Keuangan |
| `KOM3` | Komisi III (Aspirasi) | CRUD di Aspirasi; R di Proker, Repositori, dan Keuangan |
| `KOM4` | Komisi IV (Kepaniteraan) | Read-only di Proker, Repositori, dan Keuangan; CRUD di Persidangan |
| `BMIP` | Badan Media & Informasi Publik | R di Proker, Repositori (Download), dan Keuangan; tanpa akses modul lain |

### 2.2 Matriks Hak Akses CRUD per Domain Manajemen

Sumber: `DEFAULT_RBAC_MATRIX` di `backend/core/db.py` (default seed) dan `references/RBAC_SISEMA.csv`; nama domain mengikuti `ManajemenRBACEnum` di `backend/modules/manajemen_rbac/manajemen_rbac_model.py`.

Legend: **CRUD** = Create, Read, Update, Delete · **R** = Read only · **R, U** = Read & Update · **(Approve)** = aksi update khusus persetujuan · **Download** = akses baca untuk unduh · **-** = tidak ada akses.

| Modul (Domain) | ADMIN | KASEMA | SEKJ | BPI | KOORLEG | KOM1 | KOM2 | KOM3 | KOM4 | BMIP |
|---|---|---|---|---|---|---|---|---|---|---|
| **AKUN & RBAC** | CRUD | R | R | R | - | - | - | - | - | - |
| **PROGRAM KERJA** | CRUD | R, U (Approve) | CRUD | R | R, U | R | R | R | R | R |
| **REPOSITORI DOKUMEN** | CRUD | R | CRUD | R | R | CRUD (KDKM/Tap) | R | R | R | R (Download) |
| **KEUANGAN & ANGGARAN** | CRUD | R, U (Approve) | CRUD | R | R | R | R | R | R | R |
| **EVALUASI INTERNAL** | CRUD | R | R | CRUD | - | - | - | - | - | - |
| **PENGAWASAN** | CRUD | R | R | R | R, U | - | CRUD | - | - | - |
| **ASPIRASI** | CRUD | R | R | R | R, U | - | - | CRUD | - | - |
| **PERSIDANGAN** | CRUD | R | R | R | R, U | R | - | - | CRUD | - |

**Catatan penting:**
- Kode (`DEFAULT_RBAC_MATRIX`) juga memberi akses default untuk role yang tidak ditampilkan sebagai kolom di tabel: `ASSEKJ1`/`ASSEKJ2` mendapat CRUD di Proker, Repositori, dan Keuangan serta `READ` di modul lain; `KOORYUD` mendapat `R+U` di Proker, Pengawasan, dan Persidangan serta `READ` di Repositori/Keuangan/Aspirasi.
- Modul pendukung (`UNIT`, `JABATAN`, `PERIODE_KEPENGURUSAN`, `KEANGGOTAAN`) menggunakan domain RBAC `AKUN`, bukan enum domain terpisah.
- Setiap modul menggunakan endpoint-protection middleware `RequireManajemenAccess(nama_manajemen=ManajemenRBACEnum.<DOMAIN>, crud_action=PermissionEnum.<ACTION>)` dari `backend/api/deps.py`.
- Sidebar visibility & tombol aksi frontend dibatasi berdasarkan izin `READ` (sidebar) dan `CREATE`/`UPDATE`/`DELETE` (tombol), tapi **backend tetap menjadi otoritas terakhir**.
- Database tabel `manajemen_rbac` menyimpan mapping `(id_role, nama_domain, permission_set)` secara dinamis — memungkinkan perubahan hak akses tanpa kode.

---

## 3. Status Modul & Peta Fitur (Feature Roadmap)

Hasil pengecekan real kode di `backend/modules/` dan `frontend/src/routes/_layout/`.

### 3.1 Modul Inti Template (Core)

| Modul | Folder Backend | Backend Status | Folder Frontend | Frontend Status |
|---|---|---|---|---|
| `auth` | `backend/modules/auth/` | ✅ Selesai (login/register/JWT access token; endpoint refresh token belum tersedia) | _(routes autentikasi)_ | ✅ Selesai (login, signup, recover, reset) |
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
| **PERSIDANGAN** | `backend/modules/persidangan/` | ✅ **Selesai** (CRUD persidangan + migration + seeder) | ✅ **SELESAI** (daftar, filter, detail, CRUD, RBAC) | Tabel ERD: `persidangan`. Backend tersedia di `/api/v1/persidangan/`. Lihat §4.8 |

### 3.3 Modul & Tabel Pendukung Organisasi

| Modul / Tabel | Folder Backend | Status Backend | Status Frontend | Keterangan |
|---|---|---|---|---|
| `periode_kepengurusan` | `backend/modules/periode_kepengurusan/` | ✅ Selesai (CRUD) | ❌ Belum ada halaman khusus | Tahun mulai–berakhir kepengurusan. Direferensikan oleh `program_kerja` (FK wajib), `keanggotaan`, dan `aspirasi` |
| `jabatan` | `backend/modules/jabatan/` | ✅ Selesai (CRUD) | ❌ Belum ada halaman khusus | Definisi jabatan senat. Direferensikan oleh `keanggotaan` |
| `keanggotaan` | `backend/modules/keanggotaan/` | ✅ Selesai (CRUD + detail relasi) | ❌ Belum ada halaman khusus | Keanggotaan `user` → `unit` + `jabatan` + `periode_kepengurusan` |
| `audit_log` | _(belum ada folder)_ | ❌ Belum dikerjakan | ❌ Belum dikerjakan | Log aktivitas CRUD/login/logout/approve/reject (opsional, direferensikan semua modul) |
| **Database Seeder** | `backend/scripts/seeder.py` | ✅ Selesai | N/A | 13 `user`, 13 `jabatan`, 13 `keanggotaan` (per role) + 1–2 data contoh tiap tabel operasional (termasuk `persidangan`) |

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
- `ProgramKerja` → `Repositori` (1:N, **belum diimplementasikan di model/migration backend**; kolom `id_program_kerja` hanya ada di ERD)
- `ProgramKerja` → `Anggaran` (1:N)
- `ProgramKerja` → `Evaluasi` (1:N)
- `ProgramKerja` → `Pengawasan` (1:N)

**Kolom ProgramKerja**: id, id_unit, nama, deskripsi, tujuan, tanggal_mulai, tanggal_berakhir, status (rencana/berjalan/selesai/dibatalkan), indikator_keberhasilan, id_periode_kepengurusan (FK wajib).

**Validasi Bisnis**:
- `status` default = "rencana"
- Range tanggal: `tanggal_berakhir` > `tanggal_mulai` — saat ini hanya divalidasi di frontend (zod); backend belum menolak tanggal tidak valid.
- Status tersebut menunjukkan pelaksanaan, bukan persetujuan. KASEMA sementara hanya dapat membaca melalui UI Program Kerja; backend masih menggunakan izin `UPDATE` umum. Alur persetujuan khusus belum tersedia.

**Status Implementasi**: Backend CRUD (`/api/v1/program-kerja/`) dan relasi wajib `periode_kepengurusan` selesai, termasuk endpoint `GET /api/v1/program-kerja/options`. Route `/program-kerja` menyediakan pencarian nama, filter unit/periode/status, paginasi, serta dialog Tambah, Detail, Edit, dan Hapus. Menu dan akses halaman mensyaratkan `PROGRAM_KERJA.READ`. Pilihan unit dan periode diambil dari `GET /api/v1/program-kerja/options` dengan izin yang sama, sehingga tidak bergantung pada `AKUN.READ`. Aksi CRUD mengikuti RBAC dinamis, dengan pengecualian KASEMA di atas. Matriks default untuk KOM1 memberi akses baca; UI mengikuti izin aktual di database. *Catatan kesesuaian kode: validasi rentang tanggal belum ada di backend, dan relasi ke `Repositori` belum ada di model/migration.*

---

### 4.3 REPOSITORI DOKUMEN 🟡 [BACKEND SELESAI · FRONTEND BELUM]

**Tujuan**: Arsipkan semua dokumen resmi senate — keputusan, tap, laporan — dengan riwayat versi.

**Entitas & Relasi**:
- `Repositori` — id (UUID), nama_dokumen, jenis_dokumen, created_at. (ERD juga mendefinisikan `id_program_kerja` nullable, tetapi kolom/FK ini belum ada di model maupun migration backend.)
- `RepositoriVersi` — id (int), id_repositori (FK → repositori.id, UUID), id_public (Cloudinary), nama_file, link_file, versi, resource_type (raw/image), id_uploaded_by (FK user.id, UUID), created_at

**Upload File Flow**:
1. Endpoint POST `/api/v1/repositori/` menerima form data + file binary.
2. Service upload ke Cloudinary (`folder: sisema/{folder}`).
3. Simpan metadata versi di `RepositoriVersi` (`id_public`, `link_file`, `resource_type`).

**Validasi Bisnis**:
- Cascade delete: `Repositori` → `RepositoriVersi` — `cascade_delete=True` sudah ada di Relationship parent, tetapi `ondelete="CASCADE"` pada FK `id_repositori` belum diterapkan di model/migration.
- KB/KDKM/Terhimpun Peraturan Mahkamah (Tap): khusus KOM1 boleh CRUD — pembatasan jenis dokumen belum divalidasi di backend (KOM1 mendapat CRUD untuk seluruh dokumen Repositori).

**Status Implementasi**: Backend CRUD + upload Cloudinary selesai (`/api/v1/repositori/`); halaman frontend belum dibuat. *Catatan kesesuaian kode: `update_form` memperbarui `RepositoriVersi` pertama yang ditemukan, bukan menambah versi baru; `read_one_form` berpotensi `UnboundLocalError` bila repositori belum punya versi; belum ada controller/router untuk daftar riwayat versi; `RepositoriFormResponse` belum menyertakan `id` repositori; kolom `id_public` masih nullable di migration.*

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
| `id_user` | `uuid.UUID` (FK → user.id) | NOT NULL | Pembuat evaluasi |
| `tanggal` | `datetime` | NOT NULL | Tanggal penilaian |
| `capaian` | `str = Field(sa_column=Column(Text))` | NULL di model/migration (belum `NOT NULL` seperti PRD/ERD) | Capaian proker |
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
- Validasi: satu evaluasi tidak boleh memiliki duplikat untuk satu proker di satu tanggal (cek uniqueness) — **belum diimplementasikan di repository maupun constraint migration**.
- Catatan kesesuaian kode: `update_evaluasi` masih mengizinkan perubahan status `final` → `draft`, dan `EvaluasiCreate` menerima `id_user` dari payload (bukan otomatis dari user aktif).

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

**Status implementasi**: Backend (CRUD + publish draft→final) dan frontend (halaman `_layout/evaluasi.tsx`, dialog Add/Edit/Detail/Delete, actions menu, kolom tabel, skeleton `PendingEvaluasi`, menu sidebar berbasis izin `EVALUASI` READ) **selesai**. Endpoint list mengembalikan `{data, count}` yang benar (lihat §4.9). *Catatan kesesuaian kode: validasi duplikat belum ada, `capaian` masih nullable di migration, dan update masih mengizinkan `final` → `draft`.*

---

### 4.5 PENGAWASAN & TEMUAN 🟡 [BACKEND SELESAI · FRONTEND BELUM]

> **Status implementasi**: Backend untuk `pengawasan` (`/api/v1/pengawasan/`) dan `pengawasan_temuan` (`/api/v1/pengawasan-temuan/`) beserta migrasi (`32127147ddb7_initialize_schemas.py`) **sudah selesai** dan `app.openapi()` berhasil dibuat. Halaman frontend (`_layout/pengawasan.tsx` & `components/Pengawasan/`) **belum dikerjakan**. *Catatan kesesuaian kode: `ondelete="CASCADE"` pada `id_pengawasan` dan `cascade_delete=True` pada Relationship `pengawasan_temuans` belum diterapkan; validasi urutan status belum ada; `jenis` belum memiliki default `None` sehingga wajib dikirim (boleh `null`); `uraian` di `pengawasan_temuan` masih nullable di migration; endpoint DELETE belum memiliki `response_model`/return type eksplisit.*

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
| `id_user` | `uuid.UUID` (FK → user.id) | NOT NULL | Who conducts supervision |
| `tanggal` | `datetime` | NOT NULL | Tanggal pengawasan |
| `jenis` | `str \| None = Field(default=None, max_length=255)` | NULL | administratif/lapangan/keuangan |
| `status` | `StrEnum` ("terbuka", "proses", "selesai") | NOT NULL | Fase oversight |
| `kesimpulan` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Kesimpulan akhir |

**Tabel `pengawasan_temuan`** (`erd_diagram.sql` line 360–376):

| Kolom | Tipe (Python/SQLModel) | Constraint | Keterangan |
|---|---|---|---|
| `id` | `int` (PK auto-increment) | NOT NULL | Primary key |
| `id_pengawasan` | `int` (FK → pengawasan.id) | NOT NULL | Parent pengawasan |
| `uraian` | `str = Field(sa_column=Column(Text))` | NULL di migration (belum `NOT NULL` seperti PRD) | Deskripsi temuan |
| `tingkat` | `StrEnum` ("rendah", "sedang", "tinggi") | NOT NULL | Severity level |
| `rekomendasi` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Rekomendasi perbaikan temuan |
| `status_tindak_lanjut` | `StrEnum` ("belum", "proses", "selesai") | NOT NULL | Follow-up status |
| `tindak_lanjut` | `str \| None = Field(default=None, sa_column=Column(Text))` | NULL | Tindakan yang diambil |

**Relasi**:
- `pengawasan` ← FK `id_program_kerja` → `program_kerja` (1:N)
- `pengawasan` ← FK `id_user` → `user` (1:N)
- `pengawasan_temuan` ← FK `id_pengawasan` → `pengawasan` (1:N, **CASCADE belum diterapkan** di model/migration)
- Sesuai konvensi AGENTS.md: target idealnya `ondelete="CASCADE"` pada FK child dan `cascade_delete=True` pada Relationship parent; saat ini keduanya belum ada.

**Upload file**: Tidak ada di ERD. Pertimbangkan penambahan field attachment jika diperlukan untuk bukti lapangan.

#### 4.5.3 Aturan Bisnis & Validasi

- **Komisi II (KOM2)** punya **CRUD penuh** di Pengawasan.
- **BPI** hanya **Read** di Pengawasan (CRUD penuh BPI ada di Evaluasi), sesuai kode dan `RBAC_SISEMA.csv`.
- **KOORLEG** punya **Read + Update** (oversight lintas komisi).
- **ADMIN** punya CRUD penuh.
- **KASEMA & SEKJ** hanya Read.
- Default status saat create: `"terbuka"`.
- Urutan status yang valid: `terbuka` → `proses` → `selesai` (tidak boleh mundur) — **belum divalidasi di backend**.
- Temuan otomatis terhapus jika pengawasan parent dihapus (CASCADE) — **belum diterapkan di model/migration**.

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
  ├─ anggaran_details → AnggaranDetail (1:N)
  └─ transaksi_keuangan → TransaksiKeuangan (1:N)

AnggaranDetail
  ├─ id_anggaran → Anggaran (N:1)
  └─ uraian, jumlah, harga_satuan, subtotal

TransaksiKeuangan
  ├─ id_anggaran → Anggaran (N:1)
  ├─ id_bukti_dokumen → Repositori (N:1, required)
  └─ jenis (pemasukan/pengeluaran), nominal, keterangan, tanggal
```

**Kolom utama Anggaran**: id, id_program_kerja, tahun_anggaran, total_anggaran (`Float` di model/migration, bukan DECIMAL), status (diajukan/disetujui/ditolak), approved_by (FK user, UUID, nullable), approved_at (nullable).

**RBAC**: ADMIN CRUD, KASEMA R+U(Approve), SEKJ CRUD, semua role lain R.

**Catatan kesesuaian kode**: approval belum tersimpan — `update_anggaran` selalu mengosongkan `approved_by`/`approved_at` dan melakukan `pop` field tersebut dari payload, sehingga kedua field praktis tidak pernah terisi lewat API. KASEMA hanya dibatasi pada perubahan `status`, tetapi masih dapat mengubah field lain (mis. `total_anggaran`). Nominal uang memakai `float`/`Float`, bukan `DECIMAL(10,0)`.

#### 4.6.3 Kebutuhan Halaman UI

- Halaman Daftar Anggaran dengan filter year & status.
- Dialog tambah/edit anggaran (termasuk sub-form `anggaran_detail` inline/add-row).
- Halaman Realisasi Keuangan: daftar `transaksi_keuangan` terkait anggran tertentu.
- Upload bukti transaksi → terhubung ke Repositori (`id_bukti_dokumen`).

**Status implementasi**: Backend (CRUD anggaran, detail, transaksi) dan frontend (halaman `_layout/keuangan.tsx` dengan filter status/tahun & paginasi, dialog `AddAnggaran`/`EditAnggaran`/`DetailAnggaran`/`DeleteAnggaran`, actions menu, kolom tabel, skeleton `PendingKeuangan`, menu sidebar berbasis izin `KEUANGAN` READ) **selesai**. Halaman detail menampilkan transaksi & referensi dokumen bukti. Endpoint list mengembalikan `{data, count}` yang benar (lihat §4.9). *Catatan kesesuaian kode: sub-form `anggaran_detail` inline/add-row belum diimplementasikan di frontend; unggah bukti transaksi belum ada (UI hanya memilih dokumen Repositori yang sudah ada); detail transaksi baru menampilkan UUID `id_bukti_dokumen`; approval `approved_by`/`approved_at` belum tersimpan.*

---

### 4.7 ASPIRASI ✅ [SELESAI]

**Tabel ERD**: `aspirasi` + `aspirasi_tindak_lanjut`.

**Tujuan**: Saluran pengaduan/masukan mahasiswa kepada senate. Bisa anonim atau teridentifikasi, dengan alur verifikasi → diproses → selesai.

**Kolom utama `aspirasi`**: id, judul, link_form, nama_lengkap, prodi (enum 11 prodi), nim, anonim (boolean, default=1), kategori, tanggal_masuk, status (masuk/diverifikasi/diproses/selesai/ditolak), prioritas (rendah/sedang/tinggi), `id_periode_kepengurusan` (nullable).

**Aturan periode**: Aspirasi tidak wajib terkait dengan periode kepengurusan karena dapat masuk kapan saja. Jangan menetapkan periode aktif secara otomatis. Kolom `id_periode_kepengurusan` tetap nullable; isi hanya bila aspirasi secara eksplisit perlu dikelompokkan atau ditugaskan ke suatu periode. Tidak diperlukan backfill maupun perubahan menjadi `NOT NULL` berdasarkan aturan saat ini.

**Status implementasi backend**: CRUD, RBAC, penyembunyian identitas pelapor ketika `anonim=true`, tindak lanjut dengan cascade delete, dan migrasi tersedia.

**Status implementasi frontend**: Halaman `_layout/aspirasi.tsx` (daftar + filter kategori/status + pencarian), dialog `AddAspirasi`/`EditAspirasi`/`DetailAspirasi`/`DeleteAspirasi`, actions menu, kolom tabel, dan skeleton `PendingAspirasi` **selesai**. Menu sidebar muncul berdasarkan izin `ASPIRASI` READ. *Catatan kesesuaian kode: untuk role read-only (`canUpdate=false` dan `canDelete=false`, mis. KASEMA/SEKJ/BPI) tombol elipsis tetap tampil tetapi `DetailAspirasi` tidak terbuka; kontrol tindak lanjut di `DetailAspirasi` belum dicek dengan izin RBAC; `EditAspirasi` dipanggil dengan `periodeOptions={[]}` sehingga pilihan periode kosong.*

**RBAC**: ADMIN CRUD, KASEMA/SEKJ/ASSEKJ1/ASSEKJ2/BPI R, KOORLEG/KOORYUD R+U, KOM3 CRUD, lainnya -.

---

### 4.8 PERSIDANGAN ✅ [BACKEND & FRONTEND SELESAI]

**Tabel ERD**: `persidangan`.

**Tujuan**: Jadwal & dokumentasi sidang pleno, rapat, perkara senate.

**Status implementasi**: Backend berada di `backend/modules/persidangan/` (`persidangan_model.py`, `persidangan_repository.py`, `persidangan_controller.py`), router `/api/v1/persidangan/` sudah terdaftar di `api/api.py`, migration `32127147ddb7_initialize_schemas.py` membuat tabel + enum `persidangan_status`, dan `backend/scripts/seeder.py` mengisi 1 data contoh. Endpoint: `POST /`, `GET /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}`, serta `GET /options` untuk pilihan pimpinan aktif; semuanya dilindungi RBAC `ManajemenRBACEnum.PERSIDANGAN` sesuai aksi. Respons daftar dan detail menyertakan `users: UserPublic` untuk menampilkan pimpinan, sementara opsi hanya mengembalikan ID, nama, dan email pengguna aktif. Frontend tersedia pada route `/persidangan` dengan pencarian, filter status/jenis/tanggal WIB, pagination lokal, detail, tambah, edit parsial, hapus, validasi waktu WIB, dan visibilitas aksi berbasis izin.

**Kolom utama**: id (int), jenis (str max 255; sidang pleno/rapat/dll), judul (str max 255), agenda (TEXT nullable), tanggal (`datetime` / `UTCDateTime` di kode, bukan `DATE`), waktu_mulai (`time`), waktu_berakhir (`time`), tempat (str max 255), status (`StrEnum`: terjadwal/berlangsung/selesai/dibatalkan; nilai API lowercase), id_pimpinan (FK `user.id`, UUID), hasil (TEXT nullable).

**Relasi**: `User.persidangans` (1:N) ↔ `Persidangan.users` (many-to-one via `id_pimpinan`; relasi Persidangan ke pimpinan berupa satu objek). Field respons `users: UserPublic` dipertahankan untuk kompatibilitas kontrak API.

**RBAC**: ADMIN CRUD, KASEMA/SEKJ/ASSEKJ1/ASSEKJ2/BPI R, KOORLEG/KOORYUD R+U, KOM1 R, KOM4 CRUD, lainnya -.

**Aturan waktu**: Default waktu sidang menggunakan waktu WIB. Waktu berakhir harus lebih besar daripada waktu mulai pada hari yang sama. Field `tanggal` tetap bertipe `datetime`/`UTCDateTime` sesuai skema berjalan; perubahan ke `DATE` memerlukan keputusan migrasi database tersendiri. Agenda dan hasil dapat dikosongkan melalui PATCH.

---

### 4.9 Hardening Backend: List Count, CORS & DB Error Handling ✅ [SELESAI]

Perbaikan lintas-modul yang menyangkut keandalan endpoint list dan penanganan error:

- **Query count yang benar**: Endpoint list Keuangan (`read_anggarans`, `read_transaksi`) dan Evaluasi (`read_evaluasies`) sebelumnya memakai `select(col(Model.id))...` lalu `.one()`, yang melempar `NoResultFound` saat tabel kosong dan `MultipleResultsFound` saat >1 baris (menyebabkan HTTP 500 saat initial fetch). Kini seluruhnya memakai `select(func.count()).select_from(Model)` + `count or 0`, konsisten dengan modul lain.
- **Regression test**: `backend/tests/api/test_keuangan_evaluasi.py` memverifikasi `count == 0` saat kosong dan `count` akurat (>1 baris) untuk endpoint list `/anggaran/` dan `/evaluasi/`. Endpoint list transaksi (`read_transaksi`) belum dicakup regression test ini.
- **CORS**: `settings.cors_origins` mengizinkan baik `http://localhost:5173` maupun `http://127.0.0.1:5173` (dan varian host lain), menggantikan `allow_origins=[FRONTEND_HOST]` tunggal.
- **DB error handling**: `OperationalError` (kegagalan koneksi database) kini ditangkap oleh exception handler global dan dikembalikan sebagai **503** dengan pesan jelas + header CORS, bukan 500 tanpa header yang tampak seperti error CORS di browser.

Aturan untuk modul baru: **selalu** gunakan `select(func.count()).select_from(Model)` untuk query hitung, jangan pernah `select(col(Model.id))` + `.one()`.

*Catatan kondisi kode saat ini: test migrasi (`backend/tests/test_aspirasi_migration.py`, `backend/tests/test_bridge_migration.py`) masih mereferensikan revision lama (`2f45d7adde78`, `cfbc77f8bd28`, `bri20261212`, `8a760bb4e719`), padahal migrasi saat ini hanya satu file `32127147ddb7_initialize_schemas.py`.*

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

*Catatan kondisi kode saat ini: `get_time_utc()` masih memakai `datetime.now().time()` (lokal naive) sehingga belum memenuhi konvensi UTC; beberapa modul juga belum menerapkan cascade delete (lihat §4.3 dan §4.5).*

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

1. **[DONE]** KEUANGAN — backend + frontend selesai; `transaksi_keuangan` referensi FK ke `repositori`, `anggaran` ke `program_kerja`. (Catatan gap: approval `approved_by`/`approved_at` belum tersimpan, nominal masih `float`, sub-form `anggaran_detail` & upload bukti transaksi belum ada di frontend.)
2. **[DONE]** EVALUASI — backend + frontend selesai; dependen ke `program_kerja` dan `user`. (Catatan gap: validasi duplikat belum ada, `capaian` masih nullable.)
3. **[DONE]** ASPIRASI — backend + frontend selesai; depend on `user` dan `role`. (Catatan gap: bug akses detail untuk role read-only dan kontrol tindak lanjut belum dibatasi izin.)
4. **[DONE]** PROGRAM KERJA — backend + frontend selesai (termasuk endpoint `options`); validasi rentang tanggal masih di frontend.
5. **[PRIORITY 1]** PENGAWASAN — backend `pengawasan` + `pengawasan_temuan` selesai; perlu halaman UI frontend. (Catatan gap backend: cascade delete, urutan status, dan `jenis` default belum sesuai konvensi.)
6. **[PRIORITY 2]** FRONTEND MODUL BACKEND-READY — buat UI untuk `REPOSITORI_DOKUMEN`, serta master organisasi (`UNIT`, `JABATAN`, `PERIODE_KEPENGURUSAN`, `KEANGGOTAAN`).
7. **[DONE]** PERSIDANGAN — backend + frontend selesai (API CRUD, migration, seeder, RBAC, pencarian/filter, pagination, detail, validasi jadwal WIB, serta tes integrasi PostgreSQL dan Playwright); bergantung pada `user`.
8. **[FUTURE]** AUDIT_LOG — belum ada modul maupun tabel.

---

*Dokumen ini dibuat sebagai single source of truth. Perubahan perlu dikonfirmasi ke seluruh tim sebelum implementasi.*
