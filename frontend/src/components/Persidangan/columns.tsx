import type { ColumnDef } from "@tanstack/react-table"

import type { DataTableFeatures } from "@/components/Common/DataTable"
import { PersidanganActionsMenu } from "./PersidanganActionsMenu"
import { PersidanganStatus } from "./PersidanganStatus"
import {
  formatPersidanganDate,
  formatPersidanganTime,
  type PersidanganRow,
} from "./persidangan"

export function getPersidanganColumns(
  canUpdate: boolean,
  canDelete: boolean,
): ColumnDef<DataTableFeatures, PersidanganRow>[] {
  return [
    {
      accessorKey: "judul",
      header: "Judul Persidangan",
      cell: ({ row }) => (
        <div className="min-w-0 max-w-72 space-y-1">
          <p className="font-medium wrap-anywhere">{row.original.judul}</p>
          <p className="text-xs text-muted-foreground wrap-anywhere">
            {row.original.jenis}
          </p>
          <p className="text-xs text-muted-foreground sm:hidden">
            {formatPersidanganDate(row.original.tanggal)} ·{" "}
            {formatPersidanganTime(row.original.waktu_mulai)}
          </p>
          <p className="text-xs text-muted-foreground lg:hidden">
            {row.original.users.full_name || row.original.users.email}
          </p>
        </div>
      ),
    },
    {
      id: "jadwal",
      header: "Jadwal",
      cell: ({ row }) => (
        <span className="whitespace-nowrap tabular-nums">
          {formatPersidanganDate(row.original.tanggal)}
          <br />
          {formatPersidanganTime(row.original.waktu_mulai)} sampai{" "}
          {formatPersidanganTime(row.original.waktu_berakhir)}
        </span>
      ),
    },
    {
      accessorKey: "tempat",
      header: "Tempat",
    },
    {
      id: "pimpinan",
      header: "Pimpinan",
      cell: ({ row }) => (
        <span className="wrap-anywhere">
          {row.original.users.full_name || row.original.users.email}
        </span>
      ),
    },
    {
      id: "status",
      header: "Status",
      cell: ({ row }) => <PersidanganStatus status={row.original.status} />,
    },
    {
      id: "aksi",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <PersidanganActionsMenu
          persidangan={row.original}
          canUpdate={canUpdate}
          canDelete={canDelete}
        />
      ),
    },
  ]
}
