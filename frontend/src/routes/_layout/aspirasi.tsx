import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import {
  type AspirasiResponse,
  AspirasiService,
  PeriodeKepengurusanService,
} from "@/client"
import AddAspirasi from "@/components/Aspirasi/AddAspirasi"
import { getAspirasiColumns } from "@/components/Aspirasi/columns"
import { DataTable } from "@/components/Common/DataTable"
import PendingAspirasi from "@/components/Pending/PendingAspirasi"
import { Input } from "@/components/ui/input"
import useAuth from "@/hooks/useAuth"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

const KATEGORI_FILTER = [
  { value: "", label: "Semua Kategori" },
  { value: "akademik", label: "Akademik" },
  { value: "fasilitas", label: "Fasilitas" },
  { value: "organisasi", label: "Organisasi" },
  { value: "layanan", label: "Layanan" },
  { value: "lainnya", label: "Lainnya" },
] as const

const STATUS_FILTER = [
  { value: "", label: "Semua Status" },
  { value: "masuk", label: "Masuk" },
  { value: "diverifikasi", label: "Diverifikasi" },
  { value: "diproses", label: "Diproses" },
  { value: "selesai", label: "Selesai" },
  { value: "ditolak", label: "Ditolak" },
] as const

export const Route = createFileRoute("/_layout/aspirasi")({
  component: AspirasiPage,
  beforeLoad: async () => {
    const allowed = await canAccessModule("ASPIRASI", "READ")
    if (!allowed) {
      throw redirect({
        to: "/",
      })
    }
  },
  head: () => ({
    meta: [{ title: "Aspirasi - SISEMA" }],
  }),
})

type AspirasiRow = AspirasiResponse & { isCurrentUser?: boolean }

function AspirasiContent() {
  const { user: _currentUser } = useAuth()
  const { hasPermission } = useRbac()
  const [kategori, setKategori] = useState("")
  const [status, setStatus] = useState("")
  const [search, setSearch] = useState("")

  const aspirasiQuery = useSuspenseQuery({
    queryKey: ["aspirasi", kategori, status],
    queryFn: async () =>
      (
        await AspirasiService.readAspirasies({
          query: {
            skip: 0,
            limit: 100,
            kategori: kategori || undefined,
            status: status || undefined,
          },
        })
      ).data?.data || [],
  })

  const periodeQuery = useSuspenseQuery({
    queryKey: ["periode-kepengurusan"],
    queryFn: async () =>
      (await PeriodeKepengurusanService.readPeriodeKepengurusans()).data
        ?.data || [],
  })

  const canCreate = hasPermission("ASPIRASI", "CREATE")
  const canUpdate = hasPermission("ASPIRASI", "UPDATE")
  const canDelete = hasPermission("ASPIRASI", "DELETE")

  const periodeOptions = useMemo(
    () =>
      periodeQuery.data.map((p) => ({
        value: String(p.id),
        label:
          p.tahun_mulai && p.tahun_berakhir
            ? `${p.tahun_mulai}–${p.tahun_berakhir}`
            : `Periode ${p.id}`,
      })),
    [periodeQuery.data],
  )

  const filteredData = useMemo(() => {
    const raw = aspirasiQuery.data
    if (!search.trim()) return raw
    const q = search.toLowerCase()
    return raw.filter(
      (item) =>
        item.judul.toLowerCase().includes(q) ||
        item.kategori?.includes(q) ||
        item.nama_lengkap?.toLowerCase().includes(q),
    )
  }, [aspirasiQuery.data, search])

  const columns = useMemo(
    () => getAspirasiColumns({ canUpdate, canDelete }),
    [canUpdate, canDelete],
  )

  const tableData: AspirasiRow[] = filteredData.map((a: AspirasiResponse) => ({
    ...a,
    isCurrentUser: false,
  }))

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Aspirasi</h1>
          <p className="text-muted-foreground">
            Kelola aspirasi mahasiswa, tindak lanjut, dan monitoring status
          </p>
        </div>
        {canCreate && <AddAspirasi periodeOptions={periodeOptions} />}
      </div>

      <div className="flex flex-col sm:flex-row items-start sm:items-center gap-3">
        <Input
          placeholder="Cari judul atau pelapor..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
        <select
          className="h-9 rounded-md border border-input bg-background px-3 py-1 text-sm shadow-xs"
          value={kategori}
          onChange={(e) => setKategori(e.target.value)}
        >
          {KATEGORI_FILTER.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
        <select
          className="h-9 rounded-md border border-input bg-background px-3 py-1 text-sm shadow-xs"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          {STATUS_FILTER.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>

      {tableData.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">Belum ada aspirasi</h3>
          <p className="text-muted-foreground">
            Tambahkan aspirasi baru untuk mulai mengelola masukan dari mahasiswa
          </p>
        </div>
      ) : (
        <DataTable columns={columns} data={tableData} />
      )}
    </div>
  )
}

function AspirasiPage() {
  return (
    <Suspense fallback={<PendingAspirasi />}>
      <AspirasiContent />
    </Suspense>
  )
}
