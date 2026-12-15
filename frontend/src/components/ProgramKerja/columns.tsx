import type { ColumnDef } from "@tanstack/react-table"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { ProgramKerjaActionsMenu } from "./ProgramKerjaActionsMenu"
import { ProgramStatus } from "./ProgramStatus"
import {
  formatProgramDate,
  type ProgramKerjaFormOptions,
  type ProgramKerjaRow,
} from "./programKerja"

export function getProgramKerjaColumns(
  options: ProgramKerjaFormOptions,
  canUpdate: boolean,
  canDelete: boolean,
): ColumnDef<DataTableFeatures, ProgramKerjaRow>[] {
  return [
    {
      accessorKey: "nama",
      header: "Nama Program Kerja",
      cell: ({ row }) => {
        const program = row.original
        return (
          <div className="min-w-0 max-w-72 space-y-1 whitespace-normal">
            <p className="font-medium wrap-anywhere">{program.nama}</p>
            <p className="text-xs text-muted-foreground wrap-anywhere lg:hidden">
              {program.namaUnit}
            </p>
            <p className="text-xs text-muted-foreground lg:hidden">
              {formatProgramDate(program.tanggal_mulai)} s.d.{" "}
              {formatProgramDate(program.tanggal_berakhir)}
            </p>
          </div>
        )
      },
    },
    { accessorKey: "namaUnit", header: "Unit" },
    { accessorKey: "namaPeriode", header: "Periode" },
    {
      id: "pelaksanaan",
      header: "Pelaksanaan",
      cell: ({ row }) => (
        <span className="tabular-nums">
          {formatProgramDate(row.original.tanggal_mulai)} s.d.{" "}
          {formatProgramDate(row.original.tanggal_berakhir)}
        </span>
      ),
    },
    {
      accessorKey: "status",
      header: "Status",
      cell: ({ row }) => <ProgramStatus status={row.original.status} />,
    },
    {
      id: "aksi",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <ProgramKerjaActionsMenu
          program={row.original}
          options={options}
          canUpdate={canUpdate}
          canDelete={canDelete}
        />
      ),
    },
  ]
}
