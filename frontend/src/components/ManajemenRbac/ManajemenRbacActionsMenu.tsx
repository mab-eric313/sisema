import { EllipsisVertical, Pencil } from "lucide-react"
import { useState } from "react"

import type { ManajemenRBACResponse, RoleResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import DeleteManajemenRbac from "./DeleteManajemenRbac"
import { RbacRuleDialog } from "./RbacRuleDialog"

interface ManajemenRbacActionsMenuProps {
  rule: ManajemenRBACResponse
  roles: RoleResponse[]
  canUpdate: boolean
  canDelete: boolean
}

export const ManajemenRbacActionsMenu = ({
  rule,
  roles,
  canUpdate,
  canDelete,
}: ManajemenRbacActionsMenuProps) => {
  const [menuOpen, setMenuOpen] = useState(false)
  const [editOpen, setEditOpen] = useState(false)

  if (!canUpdate && !canDelete) {
    return null
  }

  return (
    <>
      <DropdownMenu open={menuOpen} onOpenChange={setMenuOpen}>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" size="icon" aria-label="Aksi aturan RBAC">
            <EllipsisVertical />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          {canUpdate && (
            <DropdownMenuItem
              onSelect={(e) => e.preventDefault()}
              onClick={() => {
                setMenuOpen(false)
                setEditOpen(true)
              }}
            >
              <Pencil />
              Edit Hak Akses
            </DropdownMenuItem>
          )}
          {canDelete && (
            <DeleteManajemenRbac
              rule={rule}
              onSuccess={() => setMenuOpen(false)}
            />
          )}
        </DropdownMenuContent>
      </DropdownMenu>

      <RbacRuleDialog
        open={editOpen}
        onOpenChange={setEditOpen}
        roles={roles}
        existingRule={rule}
      />
    </>
  )
}
