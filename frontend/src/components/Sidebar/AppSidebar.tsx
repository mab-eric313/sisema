import {
  Briefcase,
  ClipboardCheck,
  ClipboardList,
  Gavel,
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

const programKerjaItem: Item = {
  icon: ClipboardList,
  title: "Program Kerja",
  path: "/program-kerja",
}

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

const evaluasiItem: Item = {
  icon: ClipboardCheck,
  title: "Evaluasi",
  path: "/evaluasi",
}

const persidanganItem: Item = {
  icon: Gavel,
  title: "Persidangan",
  path: "/persidangan",
}

export function AppSidebar() {
  const { user: currentUser } = useAuth()
  const { hasPermission } = useRbac()

  const canReadAkun = hasPermission("AKUN", "READ")
  const canReadProgramKerja = hasPermission("PROGRAM_KERJA", "READ")
  const canReadAspirasi = hasPermission("ASPIRASI", "READ")
  const canReadKeuangan = hasPermission("KEUANGAN", "READ")
  const canReadEvaluasi = hasPermission("EVALUASI", "READ")
  const canReadPersidangan = hasPermission("PERSIDANGAN", "READ")

  const items = [...baseItems]
  if (canReadAkun) items.push(...akunItems)
  if (canReadProgramKerja) items.push(programKerjaItem)
  if (canReadAspirasi) items.push(aspirasiItem)
  if (canReadKeuangan) items.push(keuanganItem)
  if (canReadEvaluasi) items.push(evaluasiItem)
  if (canReadPersidangan) items.push(persidanganItem)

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
