import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { AspirasiResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import DeleteAspirasi from "./DeleteAspirasi"
import DetailAspirasi from "./DetailAspirasi"
import EditAspirasi from "./EditAspirasi"

interface AspirasiActionsMenuProps {
  aspirasi: AspirasiResponse
  canUpdate: boolean
  canDelete: boolean
}

export const AspirasiActionsMenu = ({
  aspirasi,
  canUpdate,
  canDelete,
}: AspirasiActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  if (!canUpdate && !canDelete) {
    return (
      <Button
        variant="ghost"
        size="icon"
        aria-label="Aksi aspirasi"
        onClick={() => setOpen(true)}
      >
        <EllipsisVertical />
      </Button>
    )
  }

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" aria-label="Aksi aspirasi">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DetailAspirasi aspirasi={aspirasi} />
        {canUpdate && (
          <EditAspirasi
            aspirasi={aspirasi}
            periodeOptions={[]}
            onSuccess={() => setOpen(false)}
          />
        )}
        {canDelete && (
          <DeleteAspirasi id={aspirasi.id} onSuccess={() => setOpen(false)} />
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
