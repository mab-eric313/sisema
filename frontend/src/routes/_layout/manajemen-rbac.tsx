import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { KeyRound } from "lucide-react"
import { Suspense, useMemo, useState } from "react"

import { ManajemenRbacService, RoleService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddManajemenRbac from "@/components/ManajemenRbac/AddManajemenRbac"
import { getManajemenRbacColumns } from "@/components/ManajemenRbac/columns"
import { RbacMatrix } from "@/components/ManajemenRbac/RbacMatrix"
import PendingManajemenRbac from "@/components/Pending/PendingManajemenRbac"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { canAccessModule, useRbac } from "@/hooks/useRbac"
import { MANAJEMEN_MODULES } from "@/lib/rbac"

function getManajemenRbacQueryOptions() {
  return {
    queryFn: async () =>
      (await ManajemenRbacService.readManajemenRbacs({ query: { limit: 200 } }))
        .data,
    queryKey: ["manajemen-rbacs"],
  }
}

function getRolesQueryOptions() {
  return {
    queryFn: async () => (await RoleService.readRoles()).data,
    queryKey: ["roles"],
  }
}

export const Route = createFileRoute("/_layout/manajemen-rbac")({
  component: ManajemenRbacPage,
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
        title: "Manajemen RBAC - SISEMA",
      },
    ],
  }),
})

function ManajemenRbacContent() {
  const { hasPermission } = useRbac()
  const { data: rbacData } = useSuspenseQuery(getManajemenRbacQueryOptions())
  const { data: rolesData } = useSuspenseQuery(getRolesQueryOptions())

  const [roleFilter, setRoleFilter] = useState<string>("all")
  const [moduleFilter, setModuleFilter] = useState<string>("all")

  const canCreate = hasPermission("AKUN", "CREATE")
  const canUpdate = hasPermission("AKUN", "UPDATE")
  const canDelete = hasPermission("AKUN", "DELETE")

  const filteredRules = useMemo(() => {
    return rbacData.data.filter((item) => {
      if (roleFilter !== "all" && String(item.id_role) !== roleFilter) {
        return false
      }
      if (moduleFilter !== "all" && item.nama !== moduleFilter) {
        return false
      }
      return true
    })
  }, [rbacData.data, roleFilter, moduleFilter])

  const columns = useMemo(
    () =>
      getManajemenRbacColumns({
        roles: rolesData.data,
        canUpdate,
        canDelete,
      }),
    [rolesData.data, canUpdate, canDelete],
  )

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Manajemen RBAC</h1>
          <p className="text-muted-foreground">
            Atur matriks hak akses CRUD per role untuk seluruh modul manajemen
            SISEMA
          </p>
        </div>
        {canCreate && <AddManajemenRbac roles={rolesData.data} />}
      </div>

      <Tabs defaultValue="matrix" className="gap-4">
        <TabsList>
          <TabsTrigger value="matrix">Matriks RBAC</TabsTrigger>
          <TabsTrigger value="list">
            Daftar Aturan ({rbacData.data.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="matrix">
          {rolesData.data.length === 0 ? (
            <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
              <div className="mb-4 rounded-full bg-muted p-4">
                <KeyRound className="h-8 w-8 text-muted-foreground" />
              </div>
              <h3 className="text-lg font-semibold">Belum ada role</h3>
              <p className="text-muted-foreground">
                Tambahkan role terlebih dahulu di halaman Role untuk mengatur
                matriks RBAC
              </p>
            </div>
          ) : (
            <RbacMatrix
              roles={rolesData.data}
              rules={rbacData.data}
              canCreate={canCreate}
              canUpdate={canUpdate}
            />
          )}
        </TabsContent>

        <TabsContent value="list" className="flex flex-col gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <Select value={roleFilter} onValueChange={setRoleFilter}>
              <SelectTrigger className="w-[200px]">
                <SelectValue placeholder="Filter Role" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Semua Role</SelectItem>
                {rolesData.data.map((role) => (
                  <SelectItem key={role.id} value={String(role.id)}>
                    {role.nama}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            <Select value={moduleFilter} onValueChange={setModuleFilter}>
              <SelectTrigger className="w-[240px]">
                <SelectValue placeholder="Filter Modul" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Semua Modul</SelectItem>
                {MANAJEMEN_MODULES.map((mod) => (
                  <SelectItem key={mod.key} value={mod.key}>
                    {mod.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {filteredRules.length === 0 ? (
            <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
              <div className="mb-4 rounded-full bg-muted p-4">
                <KeyRound className="h-8 w-8 text-muted-foreground" />
              </div>
              <h3 className="text-lg font-semibold">
                Tidak ada aturan RBAC ditemukan
              </h3>
              <p className="text-muted-foreground">
                Ubah filter atau tambahkan aturan baru untuk role terkait
              </p>
            </div>
          ) : (
            <DataTable columns={columns} data={filteredRules} />
          )}
        </TabsContent>
      </Tabs>
    </div>
  )
}

function ManajemenRbacPage() {
  return (
    <Suspense fallback={<PendingManajemenRbac />}>
      <ManajemenRbacContent />
    </Suspense>
  )
}
