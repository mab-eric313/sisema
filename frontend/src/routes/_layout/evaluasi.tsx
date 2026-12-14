import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import { EvaluasiService, ProgramKerjaService, UserService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddEvaluasi from "@/components/Evaluasi/AddEvaluasi"
import {
  type EvaluasiRow,
  getEvaluasiColumns,
} from "@/components/Evaluasi/columns"
import PendingEvaluasi from "@/components/Pending/PendingEvaluasi"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

export const Route = createFileRoute("/_layout/evaluasi")({
  component: EvaluasiPage,
  beforeLoad: async () => {
    if (!(await canAccessModule("EVALUASI", "READ")))
      throw redirect({ to: "/" })
  },
  head: () => ({ meta: [{ title: "Evaluasi - SISEMA" }] }),
})

function EvaluasiContent() {
  const { hasPermission } = useRbac()
  const [status, setStatus] = useState("")
  const [nilai, setNilai] = useState("")
  const [page, setPage] = useState(0)
  const pageSize = 10
  const evaluasies = useSuspenseQuery({
    queryKey: ["evaluasi"],
    queryFn: async () => (await EvaluasiService.readEvaluasies()).data,
  })
  const programs = useSuspenseQuery({
    queryKey: ["evaluasi", "program-kerja"],
    queryFn: async () =>
      (await ProgramKerjaService.readProgramKerjas()).data?.data || [],
  })
  const users = useSuspenseQuery({
    queryKey: ["evaluasi", "users"],
    queryFn: async () => (await UserService.readUsers()).data?.data || [],
  })
  const programById = useMemo(
    () => new Map(programs.data.map((program) => [program.id, program.nama])),
    [programs.data],
  )
  const userById = useMemo(
    () =>
      new Map(
        users.data.map((user) => [
          user.id,
          user.full_name || user.email || user.id,
        ]),
      ),
    [users.data],
  )
  const filtered = useMemo(
    () =>
      (evaluasies.data?.data || []).filter(
        (item) =>
          (!status || (item.status || "draft") === status) &&
          (!nilai || item.nilai === nilai),
      ),
    [evaluasies.data, status, nilai],
  )
  const pageData: EvaluasiRow[] = filtered
    .slice(page * pageSize, (page + 1) * pageSize)
    .map((item) => ({
      ...item,
      nama_program:
        programById.get(item.id_program_kerja) ||
        `Program #${item.id_program_kerja}`,
      nama_user: userById.get(item.id_user) || item.id_user,
    }))
  const columns = useMemo(() => getEvaluasiColumns(), [])
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Evaluasi</h1>
          <p className="text-muted-foreground">
            Kelola penilaian dan capaian program kerja.
          </p>
        </div>
        {hasPermission("EVALUASI", "CREATE") && (
          <AddEvaluasi
            programOptions={programs.data.map((item) => ({
              value: String(item.id),
              label: item.nama,
            }))}
            userOptions={users.data.map((item) => ({
              value: item.id,
              label: item.full_name || item.email || item.id,
            }))}
          />
        )}
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <select
          aria-label="Filter status"
          className="h-9 rounded-md border border-input bg-background px-3 text-sm"
          value={status}
          onChange={(event) => {
            setStatus(event.target.value)
            setPage(0)
          }}
        >
          <option value="">Semua Status</option>
          <option value="draft">Draft</option>
          <option value="final">Final</option>
        </select>
        <select
          aria-label="Filter nilai"
          className="h-9 rounded-md border border-input bg-background px-3 text-sm"
          value={nilai}
          onChange={(event) => {
            setNilai(event.target.value)
            setPage(0)
          }}
        >
          <option value="">Semua Nilai</option>
          <option value="sangat_baik">Sangat Baik</option>
          <option value="baik">Baik</option>
          <option value="cukup">Cukup</option>
          <option value="kurang">Kurang</option>
          <option value="sangat_kurang">Sangat Kurang</option>
        </select>
      </div>
      {filtered.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">Belum ada evaluasi</h3>
          <p className="text-muted-foreground">
            Evaluasi program kerja akan tampil di sini.
          </p>
        </div>
      ) : (
        <>
          <DataTable columns={columns} data={pageData} />
          <div className="flex items-center justify-end gap-3 text-sm">
            <span className="text-muted-foreground">
              {evaluasies.data?.count ?? filtered.length} evaluasi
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
function EvaluasiPage() {
  return (
    <Suspense fallback={<PendingEvaluasi />}>
      <EvaluasiContent />
    </Suspense>
  )
}
