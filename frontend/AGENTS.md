# AGENTS.md — Panduan Frontend SISEMA (`frontend/`)

Aturan khusus untuk pengembangan frontend **SISEMA** (_React 19 + TypeScript + Vite + Tailwind CSS v4 + shadcn/ui + TanStack Router/Query/Table + Biome_).

> **Wajib baca sebelum membuat/mengubah UI:** [../references/ui/DESIGN.md](../references/ui/DESIGN.md) (adaptasi sistem desain Stitch _FastAPI UI Design System_ untuk SISEMA).

---

## 1. File Generated (Jangan Edit Manual)

- `src/client/` — Client SDK & tipe TypeScript hasil generate `@hey-api/openapi-ts`. Sinkronkan dari root repo dengan `bash scripts/generate-client.sh`.
- `src/routeTree.gen.ts` — Route tree otomatis dari `@tanstack/router-plugin`.

---

## 2. Struktur & Pola Modul Halaman

Ikuti struktur modul yang sudah ada (`routes/_layout/items.tsx` + `components/Items/` dan `routes/_layout/admin.tsx` + `components/Admin/`):

```text
src/
├── routes/_layout/<modul>.tsx          # Route terproteksi (di bawah AppSidebar + Header + Footer)
├── components/<Modul>/
│   ├── Add<Entitas>.tsx                # Dialog create + tombol CTA
│   ├── Edit<Entitas>.tsx               # Dialog update
│   ├── Delete<Entitas>.tsx             # Dialog konfirmasi hapus (destructive)
│   ├── <Entitas>ActionsMenu.tsx        # DropdownMenu aksi baris (MoreVertical)
│   └── columns.tsx                     # Definisi kolom @tanstack/react-table
└── components/Pending/
    └── Pending<Modul>.tsx              # Skeleton loader tabel
```

- Gunakan path alias `@/` (merujuk ke `src/`).
- Daftarkan menu navigasi baru di `src/components/Sidebar/AppSidebar.tsx`.

---

## 3. UI, Styling & Aksesibilitas

- **Wajib gunakan komponen shadcn/ui** yang sudah ada di `src/components/ui/` serta komponen bersama di `src/components/Common/` (`DataTable`, `Appearance`, `AuthLayout`, `ErrorComponent`, `NotFound`).
- **Semantic token Tailwind v4**: Gunakan token di `src/index.css` (`bg-background`, `bg-card`, `bg-muted`, `text-foreground`, `text-muted-foreground`, `border-border`, `bg-primary`, `text-destructive`). Jangan hardcode warna seperti `bg-white` / `text-black` agar **Light & Dark Mode** tetap konsisten.
- **Jangan salin class mentah Stitch**: Jangan pakai `bg-light-surface-container-*`, `outline-variant`, atau `material-symbols-outlined` — selalu petakan ke token shadcn dan ikon `lucide-react` sesuai `references/ui/DESIGN.md`.
- **Bahasa UI**: Gunakan **Bahasa Indonesia** untuk seluruh modul bisnis SISEMA (judul halaman, label form, tombol, empty state, validasi, dan toast).

---

## 4. Data Fetching, Form & State

- **API calls**: Selalu panggil service & tipe dari `@/client` melalui `@tanstack/react-query` (`useSuspenseQuery`, `useQuery`, `useMutation`). Jangan tulis `fetch`/`axios` manual untuk endpoint backend SISEMA.
- **Query invalidation**: Setelah mutasi create/update/delete, invalidasi `queryKey` terkait di `onSettled`.
- **Form & validasi**: Gunakan `react-hook-form` + `zod` (`zodResolver`) dengan komponen `<Form>` dari `@/components/ui/form`, tanda wajib `<span className="text-destructive">*</span>`, pesan error inline `<FormMessage />`, dan `<LoadingButton loading={mutation.isPending}>`.
- **Toast & error**: Gunakan `useCustomToast()` (`showSuccessToast`, `showErrorToast`) dan `handleError.bind(showErrorToast)` dari `@/utils`.
- **Loading & Empty State**: Bungkus tabel data dengan `<Suspense fallback={<Pending... />}>` dan sediakan empty state yang jelas bila `data.length === 0`.
- **Visibilitas RBAC**: Tampilkan menu sidebar serta tombol aksi (`Tambah`, `Edit`, `Hapus`) sesuai izin role user; backend tetap menjadi sumber kebenaran otorisasi.

---

## 5. Formatting, Lint & Verifikasi

Konfigurasi Biome (`biome.json`): indentasi spasi, tanda kutip ganda (`"`), tanpa titik koma (`semicolons: "asNeeded"`), dan import otomatis dirapikan.

Jalankan sebelum menyelesaikan perubahan frontend:

```bash
cd frontend
bun run lint
bun run build
```
