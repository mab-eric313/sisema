import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import { KeuanganService, ProgramKerjaService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddAnggaran from "@/components/Keuangan/AddAnggaran"
import {
  getKeuanganColumns,
  type KeuanganRow,
} from "@/components/Keuangan/columns"
import PendingKeuangan from "@/components/Pending/PendingKeuangan"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

export const Route = createFileRoute("/_layout/keuangan")({
  component: KeuanganPage,
  beforeLoad: async () => {
    if (!(await canAccessModule("KEUANGAN", "READ")))
      throw redirect({ to: "/" })
  },
  head: () => ({ meta: [{ title: "Keuangan - SISEMA" }] }),
})

function KeuanganContent() {
  const { hasPermission } = useRbac()
  const [status, setStatus] = useState("")
  const [tahun, setTahun] = useState("")
  const [page, setPage] = useState(0)
  const pageSize = 10
  const anggaran = useSuspenseQuery({
    queryKey: ["keuangan"],
    queryFn: async () => (await KeuanganService.readAnggarans()).data,
  })
  const programKerja = useSuspenseQuery({
    queryKey: ["keuangan", "program-kerja"],
    queryFn: async () =>
      (await ProgramKerjaService.readProgramKerjas()).data?.data || [],
  })
  const programOptions = useMemo(
    () =>
      programKerja.data.map((item) => ({
        value: String(item.id),
        label: item.nama,
      })),
    [programKerja.data],
  )
  const programById = useMemo(
    () => new Map(programKerja.data.map((item) => [item.id, item.nama])),
    [programKerja.data],
  )
  const filtered = useMemo(
    () =>
      (anggaran.data?.data || []).filter(
        (item) =>
          (!status || (item.status || "diajukan") === status) &&
          (!tahun || String(item.tahun_anggaran) === tahun),
      ),
    [anggaran.data, status, tahun],
  )
  const pageData: KeuanganRow[] = filtered
    .slice(page * pageSize, (page + 1) * pageSize)
    .map((item) => ({
      ...item,
      nama_program:
        programById.get(item.id_program_kerja) ||
        `Program #${item.id_program_kerja}`,
    }))
  const columns = useMemo(() => getKeuanganColumns(), [])
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Keuangan</h1>
          <p className="text-muted-foreground">
            Kelola anggaran program kerja dan transaksi keuangan.
          </p>
        </div>
        {hasPermission("KEUANGAN", "CREATE") && (
          <AddAnggaran programOptions={programOptions} />
        )}
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <select
          className="h-9 rounded-md border border-input bg-background px-3 text-sm"
          value={status}
          onChange={(event) => {
            setStatus(event.target.value)
            setPage(0)
          }}
        >
          <option value="">Semua Status</option>
          <option value="diajukan">Diajukan</option>
          <option value="disetujui">Disetujui</option>
          <option value="ditolak">Ditolak</option>
        </select>
        <select
          className="h-9 rounded-md border border-input bg-background px-3 text-sm"
          value={tahun}
          onChange={(event) => {
            setTahun(event.target.value)
            setPage(0)
          }}
        >
          <option value="">Semua Tahun</option>
          {Array.from(
            new Set(
              (anggaran.data?.data || []).map((item) => item.tahun_anggaran),
            ),
          )
            .sort((a, b) => b - a)
            .map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
        </select>
      </div>
      {filtered.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">Belum ada anggaran</h3>
          <p className="text-muted-foreground">
            Anggaran akan tampil di sini setelah ditambahkan.
          </p>
        </div>
      ) : (
        <>
          <DataTable columns={columns} data={pageData} />
          <div className="flex items-center justify-end gap-3 text-sm">
            <span className="text-muted-foreground">
              {anggaran.data?.count ?? filtered.length} anggaran
            </span>
            <button
              type="button"
              className="rounded-md border px-3 py-1 disabled:opacity-50"
              disabled={page === 0}
              onClick={() => setPage((value) => value - 1)}
            >
              Sebelumnya
            </button>
            <button
              type="button"
              className="rounded-md border px-3 py-1 disabled:opacity-50"
              disabled={(page + 1) * pageSize >= filtered.length}
              onClick={() => setPage((value) => value + 1)}
            >
              Berikutnya
            </button>
          </div>
        </>
      )}
    </div>
  )
}
function KeuanganPage() {
  return (
    <Suspense fallback={<PendingKeuangan />}>
      <KeuanganContent />
    </Suspense>
  )
}
