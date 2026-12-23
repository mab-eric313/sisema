import {
  useQueryErrorResetBoundary,
  useSuspenseQuery,
} from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { CalendarDays, Search, SlidersHorizontal } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import { PersidanganService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import { PendingPersidangan } from "@/components/Pending/PendingPersidangan"
import { AddPersidangan } from "@/components/Persidangan/AddPersidangan"
import { getPersidanganColumns } from "@/components/Persidangan/columns"
import {
  getPersidanganDateInput,
  persidanganStatusOptions,
} from "@/components/Persidangan/persidangan"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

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
  const { hasPermission } = useRbac()
  const canCreate = hasPermission("PERSIDANGAN", "CREATE")
  const canUpdate = hasPermission("PERSIDANGAN", "UPDATE")
  const canDelete = hasPermission("PERSIDANGAN", "DELETE")
  const [search, setSearch] = useState("")
  const [status, setStatus] = useState("all")
  const [jenis, setJenis] = useState("all")
  const [tanggal, setTanggal] = useState("")
  const { data } = useSuspenseQuery({
    queryKey: ["persidangan"],
    queryFn: async () => (await PersidanganService.readPersidangans()).data,
    retry: false,
  })
  const jenisOptions = useMemo(
    () =>
      [...new Set(data.data.map((item) => item.jenis))].sort((a, b) =>
        a.localeCompare(b, "id"),
      ),
    [data.data],
  )
  const rows = useMemo(() => {
    const query = search.trim().toLocaleLowerCase("id")
    return [...data.data]
      .filter((item) => {
        const pimpinan =
          item.users.full_name || item.users.email || item.id_pimpinan
        return (
          (!query ||
            [item.judul, item.tempat, pimpinan]
              .join(" ")
              .toLocaleLowerCase("id")
              .includes(query)) &&
          (status === "all" || (item.status ?? "terjadwal") === status) &&
          (jenis === "all" || item.jenis === jenis) &&
          (!tanggal || getPersidanganDateInput(item.tanggal) === tanggal)
        )
      })
      .sort((a, b) => (b.tanggal ?? "").localeCompare(a.tanggal ?? ""))
  }, [data.data, search, status, jenis, tanggal])
  const columns = useMemo(
    () => getPersidanganColumns(canUpdate, canDelete),
    [canUpdate, canDelete],
  )
  const hasFilters =
    search.trim() !== "" ||
    status !== "all" ||
    jenis !== "all" ||
    tanggal !== ""

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Persidangan</h1>
          <p className="text-muted-foreground">
            Kelola jadwal, agenda, dan hasil persidangan Senat Mahasiswa.
          </p>
        </div>
        {canCreate && <AddPersidangan />}
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="grid gap-2 sm:col-span-2">
          <Label htmlFor="persidangan-search">Cari persidangan</Label>
          <div className="relative">
            <Search
              className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
              aria-hidden="true"
            />
            <Input
              id="persidangan-search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              className="min-h-11 pl-9"
              placeholder="Judul, tempat, atau pimpinan"
            />
          </div>
        </div>
        <div className="grid gap-2">
          <Label htmlFor="persidangan-status">Status</Label>
          <Select value={status} onValueChange={setStatus}>
            <SelectTrigger id="persidangan-status" className="min-h-11">
              <SelectValue placeholder="Semua status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Semua status</SelectItem>
              {persidanganStatusOptions.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="grid gap-2">
          <Label htmlFor="persidangan-jenis">Jenis</Label>
          <Select value={jenis} onValueChange={setJenis}>
            <SelectTrigger id="persidangan-jenis" className="min-h-11">
              <SelectValue placeholder="Semua jenis" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Semua jenis</SelectItem>
              {jenisOptions.map((option) => (
                <SelectItem key={option} value={option}>
                  {option}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="grid gap-2">
          <Label htmlFor="persidangan-tanggal">Tanggal</Label>
          <Input
            id="persidangan-tanggal"
            type="date"
            value={tanggal}
            onChange={(event) => setTanggal(event.target.value)}
            className="min-h-11"
          />
        </div>
        <div className="flex items-end">
          <Button
            type="button"
            variant="outline"
            className="min-h-11"
            disabled={!hasFilters}
            onClick={() => {
              setSearch("")
              setStatus("all")
              setJenis("all")
              setTanggal("")
            }}
          >
            <SlidersHorizontal aria-hidden="true" />
            Reset filter
          </Button>
        </div>
      </div>
      {data.data.length === 0 ? (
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
      ) : rows.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <SlidersHorizontal
              className="h-8 w-8 text-muted-foreground"
              aria-hidden="true"
            />
          </div>
          <h2 className="text-lg font-semibold">
            Tidak ada persidangan yang sesuai
          </h2>
          <p className="text-muted-foreground">
            Ubah kata kunci atau reset filter untuk melihat data lain.
          </p>
        </div>
      ) : (
        <DataTable
          key={`${search}-${status}-${jenis}-${tanggal}`}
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
