import type { ColumnDef } from "@tanstack/react-table"

import type { UserPublic } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { UserActionsMenu } from "./UserActionsMenu"

export type UserTableData = UserPublic & {
  isCurrentUser: boolean
}

interface UserColumnsOptions {
  usedUniqueRoleIds: Set<number>
  canUpdate: boolean
  canDelete: boolean
}

export function getUserColumns({
  usedUniqueRoleIds,
  canUpdate,
  canDelete,
}: UserColumnsOptions): ColumnDef<DataTableFeatures, UserTableData>[] {
  return [
    {
      accessorKey: "full_name",
      header: "Nama Lengkap",
      cell: ({ row }) => {
        const fullName = row.original.full_name
        return (
          <div className="flex items-center gap-2">
            <span
              className={cn(
                "font-medium",
                !fullName && "text-muted-foreground",
              )}
            >
              {fullName || "-"}
            </span>
            {row.original.isCurrentUser && (
              <Badge variant="outline" className="text-xs">
                Anda
              </Badge>
            )}
          </div>
        )
      },
    },
    {
      accessorKey: "email",
      header: "Email",
      cell: ({ row }) => (
        <span className="text-muted-foreground">{row.original.email}</span>
      ),
    },
    {
      id: "role",
      header: "Role",
      cell: ({ row }) => {
        const role = row.original.role
        return (
          <div className="flex flex-wrap items-center gap-1.5">
            {role ? (
              <Badge variant={role.nama === "ADMIN" ? "default" : "secondary"}>
                {role.nama}
              </Badge>
            ) : (
              <span className="text-sm text-muted-foreground">Belum ada</span>
            )}
            {row.original.is_superuser && (
              <Badge variant="outline" className="text-xs">
                Superuser
              </Badge>
            )}
          </div>
        )
      },
    },
    {
      accessorKey: "is_active",
      header: "Status",
      cell: ({ row }) => (
        <div className="flex items-center gap-2">
          <span
            className={cn(
              "size-2 rounded-full",
              row.original.is_active ? "bg-emerald-500" : "bg-muted-foreground",
            )}
          />
          <span
            className={row.original.is_active ? "" : "text-muted-foreground"}
          >
            {row.original.is_active ? "Aktif" : "Nonaktif"}
          </span>
        </div>
      ),
    },
    {
      id: "actions",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <div className="flex justify-end">
          <UserActionsMenu
            user={row.original}
            usedUniqueRoleIds={usedUniqueRoleIds}
            canUpdate={canUpdate}
            canDelete={canDelete}
          />
        </div>
      ),
    },
  ]
}
