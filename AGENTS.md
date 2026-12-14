# AGENTS.md — Panduan & Konvensi Proyek SISEMA

**SISEMA** (*Sistem Informasi Senat Mahasiswa UISI*) adalah monorepo full-stack dengan struktur:
- `backend/` — FastAPI + SQLModel + PostgreSQL + Alembic (package manager: `uv`, Python `>=3.14`)
- `frontend/` — React 19 + TypeScript + Vite + Tailwind CSS v4 + TanStack Router/Query/Table (runtime: `bun`, linter: Biome)
- `references/` — Referensi desain database (`database/erd_diagram.sql`, `database/erd_diagram.png`, `database/erd_diagram.pdf`), matriks RBAC (`RBAC_SISEMA.csv`), dan desain UI/UX (`ui/DESIGN.md`, `ui/fastapi_template_design_system.md`)
- `scripts/` — Skrip utilitas lintas-stack (termasuk `generate-client.sh`)

> Untuk best practice umum FastAPI & SQLModel (penggunaan `Annotated`, `app.frontend()`, `UTCDateTime`, `session.exec()`, dll.), ikuti agent skills `fastapi` dan `sqlmodel` di `.agents/skills/`. Dokumen ini berfokus pada konvensi khusus SISEMA.

---

## 1. Arsitektur & Struktur Modul Backend (`backend/`)

Semua fitur domain diletakkan di `backend/modules/<nama_domain>/` dengan pemisahan peran sebagai berikut:

| File | Tanggung Jawab |
|---|---|
| `<domain>_model.py` | Tabel SQLModel (`table=True`), enum domain, serta schema API (`*Base`, `*Create`, `*Update`, `*Response`/`*Public`, `*Responses`/`*sPublic`) |
| `<domain>_repository.py` | Operasi database (CRUD & query `Session`) |
| `<domain>_service.py` | Logika bisnis non-CRUD & integrasi eksternal (JWT/hashing, upload Cloudinary, SMTP email) |
| `<domain>_controller.py` | Definisi `APIRouter` dan endpoint FastAPI |

### Aturan Wajib Saat Menambah Modul / Fitur Baru
1. **Referensi ERD & RBAC**: Selaraskan nama tabel, relasi, dan kolom dengan `references/database/erd_diagram.sql` serta matriks izin dengan `references/RBAC_SISEMA.csv` sebelum membuat model baru.
2. **Daftarkan model**: Import setiap model tabel baru di `backend/modules/models.py` (dan `backend/modules/__init__.py`) agar terdeteksi Alembic `autogenerate` dan relasi SQLModel tidak gagal resolve.
3. **Daftarkan router**: Include router baru di `backend/api/api.py`. Router mengatur `prefix` dan `tags` langsung di `APIRouter(prefix="/...", tags=["..."])`, sedangkan prefix `/api/v1` dipasang di `backend/main.py`.
4. **Membuat domain baru**: Domain baru dibuat dari satu tabel. Satu tabel sama dengan satu domain
5. **Penamaan domain**:
   - Gunakan **Bahasa Indonesia** (`snake_case`) untuk domain bisnis SISEMA (contoh: `repositori`, `repositori_versi`, `manajemen_rbac`, `nama_dokumen`, `jenis_dokumen`, `id_uploaded_by`).
   - Pertahankan **Bahasa Inggris** untuk modul inti bawaan template (`auth`, `user`, `role`, `user_role`, `utils`).
   - Modul `item` adalah contoh bawaan template — jangan jadikan referensi arsitektur RBAC untuk modul baru.
   - Nama domain menggunakan nama tabel. Lihatlah `references/database/erd_diagram.sql`

---

## 2. Konvensi Endpoint, Schema & OpenAPI

- **Wajib `operation_id` & response schema**: Setiap endpoint harus memiliki `operation_id` unik dalam `snake_case` (mis. `read_repositories`, `create_repositori`, `update_repositori`) serta `response_model` atau return type eksplisit. Nilai ini dipakai oleh `@hey-api/openapi-ts` untuk menghasilkan client SDK di `frontend/src/client/`.
- **Format respons koleksi**: Endpoint daftar (`GET /`) mengembalikan objek `{ "data": [...], "count": int }`.
- **Schema `*Update` untuk partial update**:
  - Semua field opsional **wajib** diberi default `= None` (mis. `nama_dokumen: str | None = Field(default=None, max_length=255)`), bukan hanya `str | None`.
  - Jangan gunakan ellipsis `...` pada `Field(...)`, `Form(...)`, atau `File(...)`.
  - Jangan taruh `sa_column` atau `foreign_key` pada model non-tabel (`*Create`, `*Update`, `*Response`).
- **Repository pattern**:
  - Gunakan keyword-only arguments (`def create(*, session: Session, ...):`).
  - Untuk partial update pada kolom `NOT NULL`, gunakan `data_in.model_dump(exclude_unset=True, exclude_none=True)` sebelum `sqlmodel_update(...)`.
- **Sync vs Async**: Gunakan `def` (sinkron) untuk endpoint yang mengakses SQLModel `Session` atau SDK blocking (Cloudinary, SMTP) agar tidak memblokir event loop.

---

## 3. Autentikasi & RBAC

Gunakan dependency standar dari `backend/api/deps.py`:
- `SessionDep` — SQLModel DB session
- `CurrentUser` — User terautentikasi dari JWT Bearer token
- `UserRoleDep` — Relasi role milik user aktif
- `RequireManajemenAccess(nama_manajemen=..., crud_action=...)` — Otorisasi berbasis RBAC

### Aturan RBAC
- Endpoint bisnis wajib dilindungi dengan `dependencies=[Depends(RequireManajemenAccess(nama_manajemen=ManajemenRBACEnum.<MODUL>, crud_action=PermissionEnum.<AKSI>))]`.
- Jangan mengganti pengecekan RBAC hanya dengan `get_current_active_superuser`, kecuali untuk endpoint utilitas/internal superuser.
- Enum domain manajemen (`ManajemenRBACEnum`): `AKUN`, `PROGRAM_KERJA`, `REPOSITORI_DOKUMEN`, `KEUANGAN`, `EVALUASI`, `PENGAWASAN`, `ASPIRASI`, `PERSIDANGAN`.
- Enum aksi (`PermissionEnum`): `CREATE`, `READ`, `UPDATE`, `DELETE`.
- Enum role organisasi (`RoleEnum`): `ADMIN`, `KASEMA`, `SEKJ`, `ASSEKJ1`, `ASSEKJ2`, `BPI`, `KOORLEG`, `KOORYUD`, `KOM1`, `KOM2`, `KOM3`, `KOM4`, `BMIP`.

---

## 4. Database, Migrasi & Upload File

- **Migrasi via Alembic**: Semua perubahan tabel/kolom wajib dibuat lewat migrasi Alembic di `backend/alembic/versions/` — jangan gunakan `SQLModel.metadata.create_all()` di runtime aplikasi.
  ```bash
  cd backend
  rm rf alembic/versions/*
  # Hapus dan buat database melalui postgresql cli
  uv run alembic revision --autogenerate -m "initialize_schemas"
  uv run alembic upgrade head
  ```
- Nama database dari `DATABASE_URL` di `backend/.env`
- Harus ada satu file migrasi yang bernama `initialize_schemas` yang mencakup semua tabel.
- Jangan membuat migrasi baru selain `initialize_schemas`.
- Selalu review file migrasi hasil `autogenerate` sebelum `upgrade` (cek tipe PostgreSQL ENUM/ARRAY, constraint `ondelete`, dan index).
- **Relasi & Cascade**: Untuk relasi komposisi parent–child (seperti `Repositori` -> `RepositoriVersi`), pasang `ondelete="CASCADE"` di foreign key child dan `cascade_delete=True` di `Relationship` parent.
- **Timestamp**: Gunakan `get_datetime_utc` dari `modules.utils.utils_service` (`datetime.now(UTC)`). Jangan gunakan naive datetime.
- **Cloudinary**: Upload file melalui service (folder `sisema/{folder}`) dan simpan `id_public`, `link_file`, serta `resource_type` agar file dapat dikelola/dihapus kembali.

---

## 5. Konvensi Frontend (`frontend/`)

- Baca panduan detail frontend di `frontend/AGENTS.md` dan sistem desain UI/UX di `references/ui/DESIGN.md` sebelum membuat atau mengubah halaman/komponen UI.
- Gunakan `bun` untuk instalasi package dan menjalankan script.
- **Jangan edit manual** isi `frontend/src/client/` maupun `frontend/src/routeTree.gen.ts` — keduanya digenerate otomatis.
- Setiap kali endpoint atau schema request/response backend berubah, sinkronkan client dengan:
  ```bash
  bash scripts/generate-client.sh
  ```

---

## 6. Perintah Pengembangan & Verifikasi

```bash
# Backend — jalankan dev server (http://localhost:8000)
cd backend && uv run fastapi dev

# Backend — migrasi & inisialisasi data awal
cd backend && bash scripts/prestart.sh

# Backend — type check, lint, dan format check (mypy, ty, ruff)
cd backend && bash scripts/lint.sh

# Backend — jalankan unit/API tests
cd backend && uv run pytest

# Frontend — dev server (http://localhost:5173), build, dan lint (Biome)
cd frontend && bun run dev
cd frontend && bun run build
cd frontend && bun run lint

# Sinkronisasi OpenAPI TypeScript client
bash scripts/generate-client.sh
```
