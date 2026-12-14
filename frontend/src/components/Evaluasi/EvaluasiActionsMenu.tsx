import { Eye, MoreVertical } from "lucide-react"

import type { EvaluasiResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { useRbac } from "@/hooks/useRbac"
import DeleteEvaluasi from "./DeleteEvaluasi"
import DetailEvaluasi from "./DetailEvaluasi"
import EditEvaluasi from "./EditEvaluasi"

interface EvaluasiActionsMenuProps {
  evaluasi: EvaluasiResponse
  namaProgram: string
  namaUser: string
}

const EvaluasiActionsMenu = ({
  evaluasi,
  namaProgram,
  namaUser,
}: EvaluasiActionsMenuProps) => {
  const { hasPermission } = useRbac()
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <MoreVertical className="h-4 w-4" />
          <span className="sr-only">Buka menu aksi</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DetailEvaluasi
          evaluasi={evaluasi}
          namaProgram={namaProgram}
          namaUser={namaUser}
          trigger={
            <DropdownMenuItem onSelect={(event) => event.preventDefault()}>
              <Eye className="mr-2 h-4 w-4" />
              Detail
            </DropdownMenuItem>
          }
        />
        {hasPermission("EVALUASI", "UPDATE") && (
          <EditEvaluasi evaluasi={evaluasi} />
        )}
        {hasPermission("EVALUASI", "DELETE") && (
          <DeleteEvaluasi evaluasi={evaluasi} />
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
export default EvaluasiActionsMenu
