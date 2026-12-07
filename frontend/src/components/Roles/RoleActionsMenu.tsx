import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { RoleResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import DeleteRole from "./DeleteRole"
import EditRole from "./EditRole"

interface RoleActionsMenuProps {
  role: RoleResponse
  canUpdate: boolean
  canDelete: boolean
}

export const RoleActionsMenu = ({
  role,
  canUpdate,
  canDelete,
}: RoleActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  if (!canUpdate && !canDelete) {
    return null
  }

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" aria-label="Aksi role">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        {canUpdate && <EditRole role={role} onSuccess={() => setOpen(false)} />}
        {canDelete && (
          <DeleteRole role={role} onSuccess={() => setOpen(false)} />
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
