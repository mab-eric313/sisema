import {
  Briefcase,
  Home,
  KeyRound,
  Megaphone,
  Shield,
  Users,
  Wallet,
} from "lucide-react"

import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
} from "@/components/ui/sidebar"
import useAuth from "@/hooks/useAuth"
import { useRbac } from "@/hooks/useRbac"
import { type Item, Main } from "./Main"
import { User } from "./User"

const baseItems: Item[] = [
  { icon: Home, title: "Dashboard", path: "/" },
  { icon: Briefcase, title: "Items", path: "/items" },
]

const akunItems: Item[] = [
  { icon: Users, title: "Users", path: "/users" },
  { icon: Shield, title: "Role", path: "/roles" },
  { icon: KeyRound, title: "Manajemen RBAC", path: "/manajemen-rbac" },
]

const aspirasiItem: Item = {
  icon: Megaphone,
  title: "Aspirasi",
  path: "/aspirasi",
}

const keuanganItem: Item = {
  icon: Wallet,
  title: "Keuangan",
  path: "/keuangan",
}

export function AppSidebar() {
  const { user: currentUser } = useAuth()
  const { hasPermission } = useRbac()

  const canReadAkun = hasPermission("AKUN", "READ")
  const canReadAspirasi = hasPermission("ASPIRASI", "READ")
  const canReadKeuangan = hasPermission("KEUANGAN", "READ")

  const items = [...baseItems]
  if (canReadAkun) items.push(...akunItems)
  if (canReadAspirasi) items.push(aspirasiItem)
  if (canReadKeuangan) items.push(keuanganItem)

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Main items={items} />
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
