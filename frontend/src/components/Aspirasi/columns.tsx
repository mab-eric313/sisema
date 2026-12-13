import type { ColumnDef } from "@tanstack/react-table"

import type { AspirasiResponse } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { AspirasiActionsMenu } from "./AspirasiActionsMenu"

export type AspirasiTableData = AspirasiResponse & {
  isCurrentUser?: boolean
}

const prioritasLabels: Record<string, string> = {
  rendah: "Rendah",
  sedang: "Sedang",
  tinggi: "Tinggi",
}

const kategoriColors: Record<string, string> = {
  akademik: "bg-blue-100 text-blue-800 border-blue-300",
  fasilitas: "bg-purple-100 text-purple-800 border-purple-300",
  organisasi: "bg-indigo-100 text-indigo-800 border-indigo-300",
  layanan: "bg-teal-100 text-teal-800 border-teal-300",
  lainnya: "bg-gray-100 text-gray-800 border-gray-300",
}

interface AspirasiColumnsOptions {
  canUpdate: boolean
  canDelete: boolean
}

export function getAspirasiColumns({
  canUpdate,
  canDelete,
}: AspirasiColumnsOptions): ColumnDef<DataTableFeatures, AspirasiTableData>[] {
  return [
    {
      accessorKey: "judul",
      header: "Judul",
      cell: ({ row }) => (
        <span className="font-medium">{row.original.judul}</span>
      ),
    },
    {
      accessorKey: "kategori",
      header: "Kategori",
      cell: ({ row }) => {
        const kategori = row.original.kategori || "lainnya"
        const colorClass = kategoriColors[kategori] || kategoriColors.lainnya
        return (
          <Badge variant="outline" className={cn("capitalize", colorClass)}>
            {kategori}
          </Badge>
        )
      },
    },
    {
      accessorKey: "prioritas",
      header: "Prioritas",
      cell: ({ row }) => {
        const p = row.original.prioritas
        return <Badge variant="secondary">{prioritasLabels[p] || p}</Badge>
      },
    },
    {
      accessorKey: "status",
      header: "Status",
      cell: ({ row }) => {
        const s = row.original.status
        return (
          <Badge variant="default">
            {s.charAt(0).toUpperCase() + s.slice(1)}
          </Badge>
        )
      },
    },
    {
      accessorKey: "pelapor",
      header: "Pelapor",
      cell: ({ row }) => {
        const { anonim, nama_lengkap, prodi, nim } = row.original
        if (anonim || (!nama_lengkap && !prodi && !nim)) {
          return <Badge variant="outline">Anonim</Badge>
        }
        return (
          <div className="flex flex-col gap-0.5">
            <span className="text-sm font-medium">{nama_lengkap || "-"}</span>
            <span className="text-xs text-muted-foreground">
              {prodi
                ? `${prodi.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}`
                : "-"}
              {nim && <span className="ml-1">({nim})</span>}
            </span>
          </div>
        )
      },
    },
    {
      id: "actions",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <div className="flex justify-end">
          <AspirasiActionsMenu
            aspirasi={row.original}
            canUpdate={canUpdate}
            canDelete={canDelete}
          />
        </div>
      ),
    },
  ]
}
