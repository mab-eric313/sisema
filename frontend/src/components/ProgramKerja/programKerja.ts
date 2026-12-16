import type { QueryClient } from "@tanstack/react-query"
import type { ProgramKerjaResponse, StatusEnum } from "@/client"

export const programKerjaStatuses = [
  "rencana",
  "berjalan",
  "selesai",
  "dibatalkan",
] as const satisfies readonly StatusEnum[]

export const statusLabels: Record<StatusEnum, string> = {
  rencana: "Rencana",
  berjalan: "Berjalan",
  selesai: "Selesai",
  dibatalkan: "Dibatalkan",
}

export const statusOptions = programKerjaStatuses.map((value) => ({
  value,
  label: statusLabels[value],
}))

export interface ProgramKerjaOption {
  value: string
  label: string
}

export interface ProgramKerjaFormOptions {
  units: ProgramKerjaOption[]
  periods: ProgramKerjaOption[]
}

export type ProgramKerjaRow = ProgramKerjaResponse & {
  namaUnit: string
  namaPeriode: string
}

const dateFormat = new Intl.DateTimeFormat("id-ID", { dateStyle: "medium" })
const dateTimeFormat = new Intl.DateTimeFormat("id-ID", {
  dateStyle: "medium",
  timeStyle: "short",
})

export function formatProgramDate(value?: string, withTime = false) {
  if (!value) return "-"
  return (withTime ? dateTimeFormat : dateFormat).format(new Date(value))
}

export function invalidateProgramKerja(queryClient: QueryClient, id?: number) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: ["program-kerja"] }),
    queryClient.invalidateQueries({ queryKey: ["evaluasi", "program-kerja"] }),
    queryClient.invalidateQueries({ queryKey: ["keuangan", "program-kerja"] }),
    ...(id === undefined
      ? []
      : [
          queryClient.invalidateQueries({
            queryKey: ["keuangan", "program", id],
          }),
        ]),
  ])
}
