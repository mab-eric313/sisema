import { Eye, MoreVertical, Pencil, Trash2 } from "lucide-react"
import { useRef, useState } from "react"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { DeleteProgramKerja } from "./DeleteProgramKerja"
import { DetailProgramKerja } from "./DetailProgramKerja"
import { EditProgramKerja } from "./EditProgramKerja"
import type { ProgramKerjaFormOptions, ProgramKerjaRow } from "./programKerja"

interface ProgramKerjaActionsMenuProps {
  program: ProgramKerjaRow
  options: ProgramKerjaFormOptions
  canUpdate: boolean
  canDelete: boolean
}

export function ProgramKerjaActionsMenu({
  program,
  options,
  canUpdate,
  canDelete,
}: ProgramKerjaActionsMenuProps) {
  const [action, setAction] = useState<"detail" | "edit" | "delete" | null>(
    null,
  )
  const trigger = useRef<HTMLButtonElement>(null)
  const dialogProps = {
    program,
    onClose: () => setAction(null),
    onCloseAutoFocus: (event: Event) => {
      event.preventDefault()
      trigger.current?.focus()
    },
  }

  return (
    <>
      <DropdownMenu modal={false}>
        <DropdownMenuTrigger asChild>
          <Button
            ref={trigger}
            variant="ghost"
            size="icon"
            className="size-11"
            aria-label={`Aksi untuk ${program.nama}`}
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
          {canUpdate && (
            <DropdownMenuItem
              className="min-h-11 cursor-pointer"
              onSelect={() => setAction("edit")}
            >
              <Pencil aria-hidden="true" />
              Edit
            </DropdownMenuItem>
          )}
          {canDelete && (
            <>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                className="min-h-11 cursor-pointer"
                variant="destructive"
                onSelect={() => setAction("delete")}
              >
                <Trash2 aria-hidden="true" />
                Hapus
              </DropdownMenuItem>
            </>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
      {action === "detail" && <DetailProgramKerja {...dialogProps} />}
      {action === "edit" && canUpdate && (
        <EditProgramKerja {...dialogProps} options={options} />
      )}
      {action === "delete" && canDelete && (
        <DeleteProgramKerja {...dialogProps} />
      )}
    </>
  )
}
