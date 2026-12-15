import type { StatusEnum } from "@/client"
import { Badge } from "@/components/ui/badge"
import { statusLabels } from "./programKerja"

const statusStyles: Record<StatusEnum, string> = {
  rencana: "bg-muted",
  berjalan: "border-primary/40 bg-primary/10",
  selesai: "border-chart-2/50 bg-chart-2/10",
  dibatalkan: "border-destructive/50 bg-destructive/10",
}

export function ProgramStatus({ status = "rencana" }: { status?: StatusEnum }) {
  return (
    <Badge variant="outline" className={statusStyles[status]}>
      {statusLabels[status]}
    </Badge>
  )
}
