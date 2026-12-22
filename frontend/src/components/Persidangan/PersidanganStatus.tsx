import type { PersidanganStatus as PersidanganStatusValue } from "@/client"
import { Badge } from "@/components/ui/badge"
import { persidanganStatusLabels } from "./persidangan"

const statusStyles: Record<PersidanganStatusValue, string> = {
  terjadwal: "bg-muted",
  berlangsung: "border-primary/40 bg-primary/10",
  selesai: "border-chart-2/50 bg-chart-2/10",
  dibatalkan: "border-destructive/50 bg-destructive/10",
}

export function PersidanganStatus({
  status = "terjadwal",
}: {
  status?: PersidanganStatusValue
}) {
  return (
    <Badge variant="outline" className={statusStyles[status]}>
      {persidanganStatusLabels[status]}
    </Badge>
  )
}
