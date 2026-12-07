import type { ColumnDef } from "@tanstack/react-table"

import type { ManajemenRBACResponse, RoleResponse } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import { getModuleMeta, PERMISSION_LIST, sortPermissions } from "@/lib/rbac"
import { ManajemenRbacActionsMenu } from "./ManajemenRbacActionsMenu"

interface ManajemenRbacColumnsOptions {
  roles: RoleResponse[]
  canUpdate: boolean
  canDelete: boolean
}

export function getManajemenRbacColumns({
  roles,
  canUpdate,
  canDelete,
}: ManajemenRbacColumnsOptions): ColumnDef<
  DataTableFeatures,
  ManajemenRBACResponse
>[] {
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
      header: "Modul Manajemen",
      cell: ({ row }) => {
        const meta = getModuleMeta(row.original.nama)
        return (
          <div className="flex flex-col">
            <span className="font-medium">{meta.label}</span>
            <span className="font-mono text-xs text-muted-foreground">
              {row.original.nama}
            </span>
          </div>
        )
      },
    },
    {
      id: "role",
      header: "Role",
      cell: ({ row }) => {
        const roleName =
          row.original.role_nama ??
          roles.find((r) => r.id === row.original.id_role)?.nama ??
          `Role #${row.original.id_role}`
        return (
          <Badge variant={roleName === "ADMIN" ? "default" : "secondary"}>
            {roleName}
          </Badge>
        )
      },
    },
    {
      accessorKey: "permission",
      header: "Hak Akses",
      cell: ({ row }) => {
        const perms = sortPermissions(row.original.permission ?? [])
        if (perms.length === 0) {
          return (
            <span className="text-sm text-muted-foreground">
              Tidak ada akses
            </span>
          )
        }
        return (
          <div className="flex flex-wrap gap-1.5">
            {perms.map((perm) => {
              const info = PERMISSION_LIST.find((p) => p.key === perm)
              return (
                <Badge
                  key={perm}
                  variant={perm === "DELETE" ? "destructive" : "outline"}
                  className="font-mono text-xs"
                >
                  {info ? `${info.short} · ${perm}` : perm}
                </Badge>
              )
            })}
          </div>
        )
      },
    },
    {
      id: "actions",
      header: () => <span className="sr-only">Aksi</span>,
      cell: ({ row }) => (
        <div className="flex justify-end">
          <ManajemenRbacActionsMenu
            rule={row.original}
            roles={roles}
            canUpdate={canUpdate}
            canDelete={canDelete}
          />
        </div>
      ),
    },
  ]
}
