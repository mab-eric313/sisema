import {
  useQueryErrorResetBoundary,
  useSuspenseQuery,
} from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { CalendarDays } from "lucide-react"
import { Suspense, useMemo } from "react"

import { PersidanganService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import { PendingPersidangan } from "@/components/Pending/PendingPersidangan"
import { getPersidanganColumns } from "@/components/Persidangan/columns"
import { Button } from "@/components/ui/button"
import { canAccessModule } from "@/hooks/useRbac"

export const Route = createFileRoute("/_layout/persidangan")({
  beforeLoad: async () => {
    if (!(await canAccessModule("PERSIDANGAN", "READ"))) {
      throw redirect({ to: "/" })
    }
  },
  component: PersidanganPage,
  errorComponent: PersidanganError,
  head: () => ({ meta: [{ title: "Persidangan - SISEMA" }] }),
})

function PersidanganError({ reset }: { reset: () => void }) {
  const queryBoundary = useQueryErrorResetBoundary()
  return (
    <div className="space-y-3 rounded-lg border p-6" role="alert">
      <h1 className="text-2xl font-bold tracking-tight">Persidangan</h1>
      <p className="text-sm text-muted-foreground">
        Data persidangan tidak dapat dimuat. Coba muat ulang.
      </p>
      <Button
        variant="outline"
        className="h-11"
        onClick={() => {
          queryBoundary.reset()
          reset()
        }}
      >
        Coba Lagi
      </Button>
    </div>
  )
}

function PersidanganContent() {
  const { data } = useSuspenseQuery({
    queryKey: ["persidangan"],
    queryFn: async () => (await PersidanganService.readPersidangans()).data,
  })
  const rows = [...data.data].sort((a, b) =>
    (a.tanggal ?? "").localeCompare(b.tanggal ?? ""),
  )
  const columns = useMemo(() => getPersidanganColumns(), [])

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Persidangan</h1>
        <p className="text-muted-foreground">
          Kelola jadwal, agenda, dan hasil persidangan Senat Mahasiswa.
        </p>
      </div>
      {rows.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <CalendarDays
              className="h-8 w-8 text-muted-foreground"
              aria-hidden="true"
            />
          </div>
          <h2 className="text-lg font-semibold">Belum ada persidangan</h2>
          <p className="text-muted-foreground">
            Jadwal persidangan akan tampil di sini.
          </p>
        </div>
      ) : (
        <DataTable
          locale="id"
          entityLabel="persidangan"
          columns={columns}
          data={rows}
        />
      )}
    </div>
  )
}

function PersidanganPage() {
  return (
    <Suspense fallback={<PendingPersidangan />}>
      <PersidanganContent />
    </Suspense>
  )
}
