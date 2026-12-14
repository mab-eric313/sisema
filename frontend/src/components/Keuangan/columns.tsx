import type { ColumnDef } from "@tanstack/react-table"

import type { AnggaranResponse } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import KeuanganActionsMenu from "./KeuanganActionsMenu"

export type KeuanganRow = AnggaranResponse & { nama_program: string }

const rupiah = new Intl.NumberFormat("id-ID", {
  style: "currency",
  currency: "IDR",
  maximumFractionDigits: 0,
})

export const getKeuanganColumns = (): ColumnDef<
  DataTableFeatures,
  KeuanganRow
>[] => [
  { accessorKey: "nama_program", header: "Program Kerja" },
  { accessorKey: "tahun_anggaran", header: "Tahun Anggaran" },
  {
    accessorKey: "total_anggaran",
    header: "Total Anggaran",
    cell: ({ row }) => rupiah.format(row.original.total_anggaran),
  },
  {
    accessorKey: "status",
    header: "Status",
    cell: ({ row }) => (
      <Badge
        variant={
          row.original.status === "disetujui"
            ? "default"
            : row.original.status === "ditolak"
              ? "destructive"
              : "secondary"
        }
      >
        {row.original.status || "diajukan"}
      </Badge>
    ),
  },
  {
    id: "aksi",
    header: "Aksi",
    cell: ({ row }) => <KeuanganActionsMenu anggaran={row.original} />,
    meta: { className: "w-[60px]" },
  },
]
