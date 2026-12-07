import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Shield } from "lucide-react"
import { Suspense, useMemo } from "react"

import { RoleService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import PendingRoles from "@/components/Pending/PendingRoles"
import AddRole from "@/components/Roles/AddRole"
import { getRoleColumns } from "@/components/Roles/columns"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

function getRolesQueryOptions() {
  return {
    queryFn: async () => (await RoleService.readRoles()).data,
    queryKey: ["roles"],
  }
}

export const Route = createFileRoute("/_layout/roles")({
  component: RolesPage,
  beforeLoad: async () => {
    const allowed = await canAccessModule("AKUN", "READ")
    if (!allowed) {
      throw redirect({
        to: "/",
      })
    }
  },
  head: () => ({
    meta: [
      {
        title: "Role - SISEMA",
      },
    ],
  }),
})

function RolesContent() {
  const { hasPermission } = useRbac()
  const { data: roles } = useSuspenseQuery(getRolesQueryOptions())

  const canCreate = hasPermission("AKUN", "CREATE")
  const canUpdate = hasPermission("AKUN", "UPDATE")
  const canDelete = hasPermission("AKUN", "DELETE")

  const columns = useMemo(
    () => getRoleColumns({ canUpdate, canDelete }),
    [canUpdate, canDelete],
  )

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Role</h1>
          <p className="text-muted-foreground">
            Kelola daftar peran dan jabatan organisasi pada sistem SISEMA
          </p>
        </div>
        {canCreate && <AddRole />}
      </div>

      {roles.data.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <Shield className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">Belum ada role</h3>
          <p className="text-muted-foreground">
            Tambahkan role baru untuk mengatur struktur hak akses SISEMA
          </p>
        </div>
      ) : (
        <DataTable columns={columns} data={roles.data} />
      )}
    </div>
  )
}

function RolesPage() {
  return (
    <Suspense fallback={<PendingRoles />}>
      <RolesContent />
    </Suspense>
  )
}
