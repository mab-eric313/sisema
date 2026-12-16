import {
  useQueryErrorResetBoundary,
  useSuspenseQueries,
} from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { ClipboardList } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import { ProgramKerjaService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import { PendingProgramKerja } from "@/components/Pending/PendingProgramKerja"
import { AddProgramKerja } from "@/components/ProgramKerja/AddProgramKerja"
import { getProgramKerjaColumns } from "@/components/ProgramKerja/columns"
import {
  type ProgramKerjaFormOptions,
  type ProgramKerjaOption,
  statusOptions,
} from "@/components/ProgramKerja/programKerja"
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

export const Route = createFileRoute("/_layout/program-kerja")({
  beforeLoad: async () => {
    if (!(await canAccessModule("PROGRAM_KERJA", "READ"))) {
      throw redirect({ to: "/" })
    }
  },
  component: ProgramKerjaPage,
  errorComponent: ProgramKerjaError,
  head: () => ({ meta: [{ title: "Program Kerja - SISEMA" }] }),
})

const defaultFilters = { search: "", unit: "all", period: "all", status: "all" }

function ProgramKerjaError({ reset }: { reset: () => void }) {
  const queryBoundary = useQueryErrorResetBoundary()
  return (
    <div className="space-y-3 rounded-lg border p-6" role="alert">
      <h1 className="text-2xl font-bold tracking-tight">Program Kerja</h1>
      <p className="text-sm text-muted-foreground">
        Data program kerja tidak dapat dimuat. Coba muat ulang.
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

function ProgramKerjaContent() {
  const { hasPermission, rules } = useRbac()
  const [filters, setFilters] = useState(defaultFilters)
  const [programs, references] = useSuspenseQueries({
    queries: [
      {
        queryKey: ["program-kerja"],
        queryFn: async () =>
          (await ProgramKerjaService.readProgramKerjas()).data.data,
      },
      {
        queryKey: ["program-kerja-options"],
        queryFn: async () =>
          (await ProgramKerjaService.readProgramKerjaOptions()).data,
      },
    ],
  })
  const options = useMemo<ProgramKerjaFormOptions>(
    () => ({
      units: references.data.units
        .map((unit) => ({ value: String(unit.id), label: unit.nama }))
        .sort((a, b) => a.label.localeCompare(b.label, "id")),
      periods: [...references.data.periode_kepengurusan]
        .sort((a, b) => (b.tahun_mulai ?? 0) - (a.tahun_mulai ?? 0))
        .map((period) => ({
          value: String(period.id),
          label:
            period.tahun_mulai && period.tahun_berakhir
              ? `${period.tahun_mulai}–${period.tahun_berakhir}`
              : `Periode #${period.id}`,
        })),
    }),
    [references.data],
  )

  const isKasema = rules.some((rule) => rule.role_nama === "KASEMA")
  const canCreate = !isKasema && hasPermission("PROGRAM_KERJA", "CREATE")
  const canUpdate = !isKasema && hasPermission("PROGRAM_KERJA", "UPDATE")
  const canDelete = !isKasema && hasPermission("PROGRAM_KERJA", "DELETE")
  const columns = useMemo(
    () => getProgramKerjaColumns(options, canUpdate, canDelete),
    [options, canUpdate, canDelete],
  )
  const rows = useMemo(() => {
    const units = new Map(
      options.units.map(({ value, label }) => [value, label]),
    )
    const periods = new Map(
      options.periods.map(({ value, label }) => [value, label]),
    )
    const search = filters.search.trim().toLocaleLowerCase("id")
    return programs.data
      .filter(
        (program) =>
          (!search || program.nama.toLocaleLowerCase("id").includes(search)) &&
          (filters.unit === "all" ||
            String(program.id_unit) === filters.unit) &&
          (filters.period === "all" ||
            String(program.id_periode_kepengurusan) === filters.period) &&
          (filters.status === "all" ||
            (program.status ?? "rencana") === filters.status),
      )
      .sort((a, b) => b.id - a.id)
      .map((program) => ({
        ...program,
        namaUnit:
          units.get(String(program.id_unit)) ?? `Unit #${program.id_unit}`,
        namaPeriode:
          periods.get(String(program.id_periode_kepengurusan)) ?? "-",
      }))
  }, [programs.data, options, filters])

  const filterFields: {
    key: "unit" | "period" | "status"
    label: string
    all: string
    options: ProgramKerjaOption[]
  }[] = [
    { key: "unit", label: "Unit", all: "Semua Unit", options: options.units },
    {
      key: "period",
      label: "Periode",
      all: "Semua Periode",
      options: options.periods,
    },
    {
      key: "status",
      label: "Status",
      all: "Semua Status",
      options: statusOptions,
    },
  ]
  const hasFilters =
    filters.search !== "" ||
    filterFields.some(({ key }) => filters[key] !== "all")

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Program Kerja</h1>
          <p className="text-sm text-muted-foreground">
            Pantau jadwal dan status program kerja setiap unit Senat Mahasiswa.
          </p>
        </div>
        {canCreate && <AddProgramKerja options={options} />}
      </div>
      <div className="grid grid-cols-2 items-end gap-3 sm:flex sm:flex-wrap">
        <div className="col-span-2 grid min-w-0 gap-2 sm:min-w-52">
          <Label htmlFor="cari-program-kerja">Cari Nama</Label>
          <Input
            id="cari-program-kerja"
            type="search"
            className="h-11"
            placeholder="Nama program kerja"
            value={filters.search}
            onChange={(event) =>
              setFilters({ ...filters, search: event.target.value })
            }
          />
        </div>
        {filterFields.map(({ key, label, all, options: choices }) => (
          <div key={key} className="grid min-w-0 gap-2 sm:w-36">
            <Label htmlFor={`filter-program-${key}`}>{label}</Label>
            <Select
              value={filters[key]}
              onValueChange={(value) =>
                setFilters({ ...filters, [key]: value })
              }
            >
              <SelectTrigger
                id={`filter-program-${key}`}
                className="min-h-11 w-full cursor-pointer"
              >
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">{all}</SelectItem>
                {choices.map(({ value, label }) => (
                  <SelectItem key={value} value={value}>
                    {label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        ))}
        {hasFilters && (
          <Button
            variant="outline"
            className="h-11"
            onClick={() => setFilters(defaultFilters)}
          >
            Reset Filter
          </Button>
        )}
      </div>
      {rows.length ? (
        <div className="min-w-0 max-lg:[&_tr>*:nth-child(2)]:hidden max-lg:[&_tr>*:nth-child(3)]:hidden max-lg:[&_tr>*:nth-child(4)]:hidden">
          <DataTable
            key={JSON.stringify([filters, rows.length])}
            columns={columns}
            data={rows}
            locale="id"
          />
        </div>
      ) : (
        <div
          className="grid justify-items-center gap-2 rounded-lg border px-4 py-12 text-center"
          role="status"
        >
          <ClipboardList
            className="size-7 text-muted-foreground"
            aria-hidden="true"
          />
          <h2 className="font-semibold">
            {programs.data.length
              ? "Tidak ada program yang cocok"
              : "Belum ada program kerja"}
          </h2>
          <p className="text-sm text-muted-foreground">
            {programs.data.length
              ? "Ubah kata kunci atau reset filter untuk melihat hasil lain."
              : "Program kerja yang sudah dicatat akan tampil di sini."}
          </p>
        </div>
      )}
    </>
  )
}

function ProgramKerjaPage() {
  return (
    <section className="grid min-w-0 gap-6">
      <Suspense fallback={<PendingProgramKerja />}>
        <ProgramKerjaContent />
      </Suspense>
    </section>
  )
}
