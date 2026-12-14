import { useSuspenseQuery } from "@tanstack/react-query"
import { Eye, MoreVertical } from "lucide-react"

import { type AnggaranResponse, ProgramKerjaService } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { useRbac } from "@/hooks/useRbac"
import DeleteAnggaran from "./DeleteAnggaran"
import DetailAnggaran from "./DetailAnggaran"
import EditAnggaran from "./EditAnggaran"

const KeuanganActionsMenu = ({ anggaran }: { anggaran: AnggaranResponse }) => {
  const { hasPermission } = useRbac()
  const programs = useSuspenseQuery({
    queryKey: ["keuangan", "program-kerja"],
    queryFn: async () =>
      (await ProgramKerjaService.readProgramKerjas()).data?.data || [],
  })
  const programOptions = programs.data.map((item) => ({
    value: String(item.id),
    label: item.nama,
  }))
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <MoreVertical className="h-4 w-4" />
          <span className="sr-only">Buka menu aksi</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DetailAnggaran
          anggaran={anggaran}
          trigger={
            <DropdownMenuItem onSelect={(event) => event.preventDefault()}>
              <Eye className="mr-2 h-4 w-4" />
              Detail & Transaksi
            </DropdownMenuItem>
          }
        />
        {hasPermission("KEUANGAN", "UPDATE") && (
          <EditAnggaran anggaran={anggaran} programOptions={programOptions} />
        )}
        {hasPermission("KEUANGAN", "DELETE") && (
          <DeleteAnggaran anggaran={anggaran} />
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
export default KeuanganActionsMenu
