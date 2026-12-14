import type { ColumnDef } from "@tanstack/react-table"

import type { EvaluasiResponse } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import EvaluasiActionsMenu from "./EvaluasiActionsMenu"

export type EvaluasiRow = EvaluasiResponse & {
  nama_program: string
  nama_user: string
}

const nilaiStyle: Record<string, string> = {
  sangat_baik:
    "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300",
  baik: "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-300",
  cukup: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300",
  kurang:
    "bg-orange-100 text-orange-800 dark:bg-orange-950 dark:text-orange-300",
  sangat_kurang: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300",
}
const nilaiLabel: Record<string, string> = {
  sangat_baik: "Sangat Baik",
  baik: "Baik",
  cukup: "Cukup",
  kurang: "Kurang",
  sangat_kurang: "Sangat Kurang",
}

export const getEvaluasiColumns = (): ColumnDef<
  DataTableFeatures,
  EvaluasiRow
>[] => [
  { accessorKey: "nama_program", header: "Program Kerja" },
  { accessorKey: "nama_user", header: "Evaluator" },
  {
    accessorKey: "tanggal",
    header: "Tanggal",
    cell: ({ row }) =>
      new Date(row.original.tanggal).toLocaleDateString("id-ID"),
  },
  {
    accessorKey: "capaian",
    header: "Capaian",
    cell: ({ row }) => (
      <span className="line-clamp-2 max-w-xs">{row.original.capaian}</span>
    ),
  },
  {
    accessorKey: "nilai",
    header: "Nilai",
    cell: ({ row }) => (
      <Badge className={nilaiStyle[row.original.nilai]}>
        {nilaiLabel[row.original.nilai]}
      </Badge>
    ),
  },
  {
    accessorKey: "status",
    header: "Status",
    cell: ({ row }) => (
      <Badge
        variant={row.original.status === "final" ? "default" : "secondary"}
      >
        {row.original.status || "draft"}
      </Badge>
    ),
  },
  {
    id: "aksi",
    header: "Aksi",
    cell: ({ row }) => (
      <EvaluasiActionsMenu
        evaluasi={row.original}
        namaProgram={row.original.nama_program}
        namaUser={row.original.nama_user}
      />
    ),
    meta: { className: "w-[60px]" },
  },
]
