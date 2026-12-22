import { Eye, MoreVertical } from "lucide-react"
import { useRef, useState } from "react"

import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { DeletePersidangan } from "./DeletePersidangan"
import { DetailPersidangan } from "./DetailPersidangan"
import { EditPersidangan } from "./EditPersidangan"
import type { PersidanganRow } from "./persidangan"

export function PersidanganActionsMenu({
  persidangan,
  canUpdate,
  canDelete,
}: {
  persidangan: PersidanganRow
  canUpdate: boolean
  canDelete: boolean
}) {
  const [action, setAction] = useState<"detail" | "edit" | "delete" | null>(
    null,
  )
  const trigger = useRef<HTMLButtonElement>(null)

  return (
    <>
      <DropdownMenu modal={false}>
        <DropdownMenuTrigger asChild>
          <Button
            ref={trigger}
            variant="ghost"
            size="icon"
            className="size-11"
            aria-label={`Aksi untuk ${persidangan.judul}`}
          >
            <MoreVertical aria-hidden="true" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent
          align="end"
          onCloseAutoFocus={(event) => {
            if (action) event.preventDefault()
          }}
          className="motion-reduce:animate-none"
        >
          <DropdownMenuItem
            className="min-h-11 cursor-pointer"
            onSelect={() => setAction("detail")}
          >
            <Eye aria-hidden="true" />
            Lihat Detail
          </DropdownMenuItem>
          {(canUpdate || canDelete) && <DropdownMenuSeparator />}
          {canUpdate && (
            <DropdownMenuItem
              className="min-h-11 cursor-pointer"
              onSelect={() => setAction("edit")}
            >
              Edit Persidangan
            </DropdownMenuItem>
          )}
          {canDelete && (
            <DropdownMenuItem
              className="min-h-11 cursor-pointer text-destructive focus:text-destructive"
              onSelect={() => setAction("delete")}
            >
              Hapus Persidangan
            </DropdownMenuItem>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
      {action === "detail" && (
        <DetailPersidangan
          persidangan={persidangan}
          onClose={() => setAction(null)}
          onCloseAutoFocus={(event) => {
            event.preventDefault()
            trigger.current?.focus()
          }}
        />
      )}
      {action === "edit" && (
        <EditPersidangan
          persidangan={persidangan}
          onClose={() => setAction(null)}
          onCloseAutoFocus={(event) => {
            event.preventDefault()
            trigger.current?.focus()
          }}
        />
      )}
      {action === "delete" && (
        <DeletePersidangan
          persidangan={persidangan}
          onClose={() => setAction(null)}
          onCloseAutoFocus={(event) => {
            event.preventDefault()
            trigger.current?.focus()
          }}
        />
      )}
    </>
  )
}
