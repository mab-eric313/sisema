# DESIGN.md — Sistem Desain UI/UX SISEMA

Dokumen ini adalah panduan desain UI/UX kanonik untuk frontend **SISEMA** (*Sistem Informasi Senat Mahasiswa UISI*) di `frontend/`.

> **Sumber Visual**: Adaptasi dari Stitch Design System [`fastapi_template_design_system.md`](./fastapi_template_design_system.md) (Stitch project: *FastAPI UI Design System* — `projects/13746861845708794794`), dipetakan langsung ke implementasi nyata di `frontend/` (**React 19 + Tailwind CSS v4 + shadcn/ui `new-york` + Lucide Icons + TanStack Router/Query/Table**).

---

## 1. Prinsip & Gaya Visual

- **Aesthetic**: *Corporate / Modern + Minimalism* — bersih, lega, fokus pada keterbacaan data tabel, formulir, dan manajemen dokumen organisasi.
- **Dual Mode**: **Light Mode** dan **Dark Mode** didukung penuh melalui class `.dark` dan toggle `SidebarAppearance`.
- **Elevasi tanpa shadow berat**: Gunakan garis batas tipis `1px` (`border-border`) dan perbedaan kontras permukaan (`bg-background`, `bg-card`, `bg-muted`, `bg-sidebar`) alih-alih drop shadow tebal. Drop shadow hanya dipakai pada overlay (`Dialog`, `DropdownMenu`, `Popover`, `Sheet`).
- **Aksen Utama**: **FastAPI Teal** (`#009485`) untuk CTA utama, fokus interaktif, indikator aktif, dan badge peran penting.

---

## 2. Pemetaan Token Desain (Stitch → Tailwind CSS v4 / shadcn)

> **Aturan Penting untuk Agent:** Jangan menyalin nama class utilitas mentah dari HTML Stitch (seperti `bg-light-surface-container-low`, `border-light-outline-variant`, atau `material-symbols-outlined`). Selalu gunakan semantic token shadcn di `frontend/src/index.css` dan ikon dari `lucide-react`.

### Warna & Permukaan

| Peran Desain (Stitch) | Nilai Referensi (Light / Dark) | Token CSS (`frontend/src/index.css`) | Class Tailwind |
|---|---|---|---|
| Brand / Primary CTA | `#009485` (`#00685D` / `#69D9C8`) | `--primary` / `--primary-foreground` | `bg-primary text-primary-foreground` |
| Main Canvas / Background | `#FBF8FF` / `#12131A` | `--background` / `--foreground` | `bg-background text-foreground` |
| Elevated Card / Modal / Table | `#FFFFFF` / `#1E1F26` | `--card` / `--card-foreground` | `bg-card text-card-foreground` |
| Sidebar Surface | `#F4F2FD` / `#1A1B22` | `--sidebar` / `--sidebar-foreground` | `bg-sidebar text-sidebar-foreground` |
| Subtle Container / Hover / Empty Badge | `#EEEDF7` / `#292931` | `--muted` / `--accent` | `bg-muted`, `hover:bg-accent` |
| Secondary / Muted Text | `#3D4947` / `#BCC9C6` | `--muted-foreground` | `text-muted-foreground` |
| Hairline Border & Input Border | `#BCC9C6` / `#3D4947` | `--border` / `--input` | `border`, `border-border`, `border-input` |
| Focus Ring | Primary / Outline | `--ring` | `ring-ring` |
| Error / Destructive / Danger Zone | `#BF0715` / `#FFB4AB` | `--destructive` | `bg-destructive`, `text-destructive` |
| Status Aktif / Success | `#10B981` | Emerald Tailwind | `bg-emerald-500`, `text-emerald-600 dark:text-emerald-400` |

### Tipografi

Skala tipografi di Stitch (`Alata` untuk display/headline, `Instrument Sans` untuk UI/body, `Source Code Pro` untuk monospace) dipetakan ke utilitas Tailwind berikut:

| Level | Spesifikasi Stitch | Class Tailwind di `frontend/` | Penggunaan |
|---|---|---|---|
| Page Heading (`headline-lg` / `headline-md`) | `28px` / `22px`, tracking rapat | `text-2xl font-bold tracking-tight` | Judul halaman utama (`Repositori Dokumen`, `Manajemen Akun`) |
| Section / Card Title (`title-lg` / `title-md`) | `18px` / `16px`, SemiBold | `text-lg font-semibold` / `text-base font-semibold` | Judul modal, section, empty state |
| Body Default (`body-md`) | `14px`, Regular (`lh 20px`) | `text-sm` | Isi tabel, paragraf, teks form |
| Subtitle & Helper (`body-sm`) | `13px`, muted | `text-sm text-muted-foreground` | Subjudul halaman, deskripsi dialog, helper text |
| Label & Table Header (`label-md`) | `12px`, Medium | `text-xs font-medium uppercase tracking-wider text-muted-foreground` | Header kolom tabel, badge kecil |
| Monospace (`mono-sm`) | `13px`, `Source Code Pro` | `font-mono text-xs` / `font-mono text-sm` | UUID, nomor versi (`v1`, `v2`), ID teknis |

*(Jika font `Alata`, `Instrument Sans`, dan `Source Code Pro` ingin diaktifkan penuh, muat lewat Google Fonts di `frontend/index.html` dan definisikan `--font-display`, `--font-sans`, `--font-mono` di `@theme inline` pada `frontend/src/index.css`.)*

### Spacing, Radius & Motion

- **Ritme Spacing (kelipatan `4px` / `8px`)**:
  - Jarak antar elemen rapat: `gap-1` (`4px`), `gap-2` (`8px`).
  - Padding internal komponen/form: `p-4` (`16px`), `gap-4` (`16px`).
  - Jarak antar section halaman: `gap-6` (`24px`) atau `gap-8` (`32px`).
  - Padding area konten utama (`_layout.tsx`): `p-6 md:p-8` dengan container `mx-auto max-w-7xl`.
- **Border Radius (`--radius: 0.625rem` / `10px`)**:
  - Input, Button, Nav item: `rounded-md` / `rounded-lg` (`6px`–`8px`).
  - Card, Table container, Dialog: `rounded-xl` (`10px`–`12px`).
  - Avatar, Role Badge, Status Dot: `rounded-full`.
- **Motion**: Transisi warna/hover cepat (`transition-colors duration-150 ease-out`); animasi modal/drawer menggunakan `tw-animate-css` bawaan shadcn; hormati `prefers-reduced-motion`.

---

## 3. Struktur Layout Aplikasi

### Shell Utama (Terautentikasi — `frontend/src/routes/_layout.tsx`)
- **Desktop (`>= 768px`)**: Persistent collapsible `AppSidebar` di kiri (`collapsible="icon"`, lebar standar ~`240px`) + `SidebarInset` di kanan.
- **Mobile (`< 768px`)**: Sidebar otomatis menjadi slide-over `Sheet` drawer lewat `SidebarTrigger`.
- **Header bar**: Sticky `h-16`, `border-b bg-background px-4`, berisi `SidebarTrigger` di kiri (dapat ditambah breadcrumb bila halaman bertingkat).
- **Main content**: `flex-1 p-6 md:p-8` dengan wrapper `mx-auto max-w-7xl`.
- **Footer**: Menempel di bawah `SidebarInset` dengan border atas `1px` (`Footer.tsx`).

### Halaman Autentikasi (`AuthLayout.tsx`)
- **Desktop**: Split 50/50 — panel kiri brand/identitas SISEMA, panel kanan formulir (`Login`, `Sign Up`, `Recover Password`, `Reset Password`).
- **Mobile**: Satu kolom terpusat dengan padding lega.

---

## 4. Pemetaan Komponen UI

Selalu gunakan komponen yang sudah tersedia sebelum membuat komponen baru:

| Kebutuhan UI | Komponen di `frontend/src/` | Catatan Penggunaan |
|---|---|---|
| Tombol aksi | `@/components/ui/button`, `@/components/ui/loading-button` | Primary (`default`) untuk CTA utama, `outline` untuk Batal, `destructive` untuk Hapus, `LoadingButton` untuk submit mutasi |
| Tabel data | `@/components/Common/DataTable` + `@/components/ui/table` | Berbasis `@tanstack/react-table`; kolom didefinisikan di `columns.tsx`; aksi baris di kolom paling kanan via `DropdownMenu` (`MoreVertical`) |
| Modal CRUD | `@/components/ui/dialog` | Lebar default `sm:max-w-md` (atau `sm:max-w-lg` untuk form kompleks/upload); tombol Batal (`outline`) + Simpan (`LoadingButton`) di `DialogFooter` |
| Formulir & Validasi | `@/components/ui/form`, `input`, `select`, `checkbox`, `label`, `password-input` | Wajib pakai `react-hook-form` + `zod` (`zodResolver`); field wajib diberi `<span className="text-destructive">*</span>`; error tampil inline via `<FormMessage />` |
| Tab halaman | `@/components/ui/tabs` | Gunakan untuk sub-bagian halaman (mis. Pengaturan Akun, Detail Dokumen & Riwayat Versi) |
| Badge & Status | `@/components/ui/badge` | Pill `rounded-full` untuk role (`ADMIN`, `KASEMA`, `KOM1`, dll.), jenis dokumen, versi (`v1`), dan status aktif (dot hijau `h-2 w-2 rounded-full bg-emerald-500`) |
| Loading State | `@/components/ui/skeleton` | Bungkus tabel dengan `<Suspense fallback={<Pending... />}>` meniru `PendingItems.tsx` / `PendingUsers.tsx` |
| Notifikasi Toast | `@/hooks/useCustomToast` (`sonner`) | Panggil `showSuccessToast(...)` dan `handleError.bind(showErrorToast)` pada `useMutation` |
| Ikon | `lucide-react` | Ukuran standar `h-4 w-4` di tombol/menu, `h-8 w-8` di empty state. Jangan campur library ikon lain kecuali `react-icons` jika sudah dipakai di Footer |

---

## 5. Pola Halaman CRUD Standar SISEMA

Ikuti struktur folder dan anatomi halaman seperti modul `Items` (`routes/_layout/items.tsx` & `components/Items/`) dan `Admin` (`routes/_layout/admin.tsx` & `components/Admin/`):

```text
frontend/src/
├── routes/_layout/<modul>.tsx        # Halaman route + TanStack Query + Suspense
├── components/<Modul>/
│   ├── Add<Entitas>.tsx              # Dialog tambah data (+ tombol CTA utama)
│   ├── Edit<Entitas>.tsx             # Dialog ubah data
│   ├── Delete<Entitas>.tsx           # Dialog konfirmasi hapus (destructive)
│   ├── <Entitas>ActionsMenu.tsx      # DropdownMenu aksi per baris (Edit, Hapus, Detail)
│   └── columns.tsx                   # Definisi kolom TanStack Table
└── components/Pending/
    └── Pending<Modul>.tsx            # Skeleton loader tabel
```

### Anatomi Halaman Daftar (*List Page*)
1. **Page Header** (`flex items-center justify-between gap-4`):
   - Kiri: `<h1 className="text-2xl font-bold tracking-tight">` + `<p className="text-muted-foreground">`.
   - Kanan: Tombol CTA utama (mis. `+ Tambah Dokumen`) — hanya tampil jika user memiliki izin `CREATE`.
2. **Toolbar Filter/Pencarian** *(opsional, di atas tabel)*: Input pencarian + filter `Select` (mis. jenis dokumen, status, komisi) dalam baris `flex flex-wrap items-center gap-3`.
3. **Konten Utama**:
   - **Loading**: `<Suspense fallback={<Pending... />}>`.
   - **Empty State**: Terpusat (`py-12`), ikon dalam lingkaran `rounded-full bg-muted p-4 mb-4`, judul `text-lg font-semibold`, dan subteks `text-muted-foreground`.
   - **Data Ada**: `<DataTable columns={columns} data={...} />`.

---

## 6. Aturan Khusus Domain SISEMA

### Bahasa & Copywriting
- Gunakan **Bahasa Indonesia** yang jelas, ringkas, dan formal-organisasi untuk seluruh modul bisnis SISEMA:
  - **Title Case**: Judul halaman, item sidebar, dan label tombol (`Repositori Dokumen`, `Tambah Dokumen`, `Simpan`, `Batal`, `Hapus`).
  - **Sentence case**: Subjudul halaman, deskripsi dialog, helper text, dan pesan validasi (`Kelola arsip dokumen dan riwayat versi Senat Mahasiswa`, `Nama dokumen wajib diisi`).
- **Tampilan nilai khusus**:
  - Nilai kosong ditampilkan sebagai `-` atau `N/A` dengan `text-muted-foreground`.
  - UUID / ID teknis menggunakan `font-mono`.
  - Tanggal diformat ramah pengguna Indonesia (mis. `7 Des 2026`).

### Navigasi Sidebar & Visibilitas Berbasis RBAC
Menu navigasi dan tombol aksi mengikuti 8 modul manajemen RBAC di backend (`ManajemenRBACEnum`):

| Modul RBAC | Label Sidebar Disarankan | Ikon (`lucide-react`) |
|---|---|---|
| `AKUN` | Manajemen Akun | `Users` |
| `PROGRAM_KERJA` | Program Kerja | `ClipboardList` |
| `REPOSITORI_DOKUMEN` | Repositori Dokumen | `FolderArchive` |
| `KEUANGAN` | Keuangan | `Wallet` |
| `EVALUASI` | Evaluasi | `BarChart3` |
| `PENGAWASAN` | Pengawasan | `Eye` |
| `ASPIRASI` | Aspirasi | `MessageSquare` |
| `PERSIDANGAN` | Persidangan | `Gavel` |

- **Visibilitas RBAC**:
  - Menu sidebar hanya tampil jika role user memiliki izin `READ` pada modul terkait.
  - Tombol tambah (`+ Tambah ...`) hanya tampil jika punya izin `CREATE`.
  - Menu aksi baris `Edit` / `Hapus` hanya tampil sesuai izin `UPDATE` / `DELETE` (tetap divalidasi ulang oleh backend).

### Pola Khusus Upload & Versi Dokumen (`Repositori Dokumen`)
- Gunakan `<Input type="file" />` (atau area dropzone berborder `border-dashed border-border rounded-lg`) dengan info nama file & ukuran file yang dipilih.
- Tampilkan versi dokumen sebagai `Badge` monospace (mis. `v1`, `v2`) dan sediakan tautan buka/unduh file (`link_file`) dengan `target="_blank" rel="noopener noreferrer"`.
- Saat edit dokumen, file bersifat **opsional** — beri helper text: *"Kosongkan jika tidak ingin mengganti file"*.

---

## 7. Checklist Verifikasi UI Sebelum Selesai

1. Tampilan rapi di **Light Mode** dan **Dark Mode** (tidak ada warna teks/background hardcoded seperti `text-black` atau `bg-white` yang rusak di dark mode).
2. Responsif di viewport **Desktop (`>= 1024px`)** dan **Mobile (`375px`)** tanpa horizontal overflow di luar container tabel.
3. Semua state tersedia: **Loading (Skeleton)**, **Empty State**, **Validation Error**, dan **Toast feedback** (sukses & gagal).
4. Data mengambil dari generated SDK `frontend/src/client/` (bukan `fetch`/`axios` manual).
5. Lolos `cd frontend && bun run lint` dan `cd frontend && bun run build`.
