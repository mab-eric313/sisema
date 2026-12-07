import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useMemo } from "react"

import { type UserPublic, UserService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"
import AddUser from "@/components/Users/AddUser"
import { getUserColumns, type UserTableData } from "@/components/Users/columns"
import useAuth from "@/hooks/useAuth"
import { canAccessModule, useRbac } from "@/hooks/useRbac"

function getUsersQueryOptions() {
  return {
    queryFn: async () =>
      (await UserService.readUsers({ query: { skip: 0, limit: 100 } })).data,
    queryKey: ["users"],
  }
}

export const Route = createFileRoute("/_layout/users")({
  component: UsersPage,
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
        title: "Users - SISEMA",
      },
    ],
  }),
})

function UsersContent() {
  const { user: currentUser } = useAuth()
  const { hasPermission } = useRbac()
  const { data: users } = useSuspenseQuery(getUsersQueryOptions())

  const canCreate = hasPermission("AKUN", "CREATE")
  const canUpdate = hasPermission("AKUN", "UPDATE")
  const canDelete = hasPermission("AKUN", "DELETE")

  const usedUniqueRoleIds = useMemo(() => {
    const ids = new Set<number>()
    for (const item of users.data) {
      if (item.role?.is_unique) {
        ids.add(item.role.id)
      }
    }
    return ids
  }, [users.data])

  const columns = useMemo(
    () =>
      getUserColumns({
        usedUniqueRoleIds,
        canUpdate,
        canDelete,
      }),
    [usedUniqueRoleIds, canUpdate, canDelete],
  )

  const tableData: UserTableData[] = users.data.map((user: UserPublic) => ({
    ...user,
    isCurrentUser: currentUser?.id === user.id,
  }))

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Users</h1>
          <p className="text-muted-foreground">
            Kelola akun pengguna, status aktif, dan role organisasi SISEMA
          </p>
        </div>
        {canCreate && <AddUser usedUniqueRoleIds={usedUniqueRoleIds} />}
      </div>

      {tableData.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border py-12 text-center">
          <div className="mb-4 rounded-full bg-muted p-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">Belum ada pengguna</h3>
          <p className="text-muted-foreground">
            Tambahkan user baru untuk mulai mengelola akses SISEMA
          </p>
        </div>
      ) : (
        <DataTable columns={columns} data={tableData} />
      )}
    </div>
  )
}

function UsersPage() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <UsersContent />
    </Suspense>
  )
}
