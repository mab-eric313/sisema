import type { ColumnDef } from "@tanstack/react-table"

import type { RoleResponse } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import { RoleActionsMenu } from "./RoleActionsMenu"

interface RoleColumnsOptions {
  canUpdate: boolean
  canDelete: boolean
}

export function getRoleColumns({
  canUpdate,
  canDelete,
}: RoleColumnsOptions): ColumnDef<DataTableFeatures, RoleResponse>[] {
  return [
    {
      accessorKey: "id",
      header: "ID",
      cell: ({ row }) => (
        <span className="font-mono text-xs text-muted-foreground">
          #{row.original.id}
        </span>
      ),
    },
    {
      accessorKey: "nama",
      header: "Nama Role",
      cell: ({ row }) => (
        <Badge
          variant={row.original.nama === "ADMIN" ? "default" : "secondary"}
        >
          {row.original.nama}
        </Badge>
      ),
    },
    {
      accessorKey: "is_unique",
      header: "Sifat Role",
      cell: ({ row }) => (
        <Badge variant={row.original.is_unique ? "outline" : "secondary"}>
          {row.original.is_unique ? "Unik (1 User)" : "Banyak User"}
        </Badge>
      ),
    },
    {
      id: "actions",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <div className="flex justify-end">
          <RoleActionsMenu
            role={row.original}
            canUpdate={canUpdate}
            canDelete={canDelete}
          />
        </div>
      ),
    },
  ]
}
