import { useQuery } from "@tanstack/react-query"

import {
  type ManajemenRBACEnum,
  ManajemenRbacService,
  type PermissionEnum,
} from "@/client"
import { isLoggedIn } from "@/hooks/useAuth"

export function useRbac() {
  const { data, isLoading } = useQuery({
    queryKey: ["my-manajemen-rbacs"],
    queryFn: async () =>
      (await ManajemenRbacService.readMyManajemenRbacs()).data,
    enabled: isLoggedIn(),
  })

  const rules = data?.data ?? []

  const hasPermission = (
    moduleName: ManajemenRBACEnum,
    action: PermissionEnum,
  ): boolean => {
    const rule = rules.find((item) => item.nama === moduleName)
    return Boolean(rule?.permission?.includes(action))
  }

  return {
    rules,
    isLoading,
    hasPermission,
  }
}

export async function canAccessModule(
  moduleName: ManajemenRBACEnum,
  action: PermissionEnum = "READ",
): Promise<boolean> {
  try {
    const { data } = await ManajemenRbacService.readMyManajemenRbacs()
    const rule = data.data.find((item) => item.nama === moduleName)
    return Boolean(rule?.permission?.includes(action))
  } catch {
    return false
  }
}
