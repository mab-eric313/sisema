import { Plus } from "lucide-react"
import { useState } from "react"

import type { RoleResponse } from "@/client"
import { Button } from "@/components/ui/button"
import { RbacRuleDialog } from "./RbacRuleDialog"

interface AddManajemenRbacProps {
  roles: RoleResponse[]
}

const AddManajemenRbac = ({ roles }: AddManajemenRbacProps) => {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <>
      <Button onClick={() => setIsOpen(true)} disabled={roles.length === 0}>
        <Plus className="mr-2 h-4 w-4" />
        Tambah Aturan
      </Button>
      <RbacRuleDialog open={isOpen} onOpenChange={setIsOpen} roles={roles} />
    </>
  )
}

export default AddManajemenRbac
