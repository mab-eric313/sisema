import { Eye, MoreVertical } from "lucide-react"
import { useRef, useState } from "react"

import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { DetailPersidangan } from "./DetailPersidangan"
import type { PersidanganRow } from "./persidangan"

export function PersidanganActionsMenu({
  persidangan,
}: {
  persidangan: PersidanganRow
}) {
  const [showDetail, setShowDetail] = useState(false)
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
            if (showDetail) event.preventDefault()
          }}
          className="motion-reduce:animate-none"
        >
          <DropdownMenuItem
            className="min-h-11 cursor-pointer"
            onSelect={() => setShowDetail(true)}
          >
            <Eye aria-hidden="true" />
            Lihat Detail
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
      {showDetail && (
        <DetailPersidangan
          persidangan={persidangan}
          onClose={() => setShowDetail(false)}
          onCloseAutoFocus={(event) => {
            event.preventDefault()
            trigger.current?.focus()
          }}
        />
      )}
    </>
  )
}
