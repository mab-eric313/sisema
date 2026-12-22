import type { QueryClient } from "@tanstack/react-query"
import type { PersidanganResponse, PersidanganStatus } from "@/client"

export const persidanganStatuses = [
  "terjadwal",
  "berlangsung",
  "selesai",
  "dibatalkan",
] as const satisfies readonly PersidanganStatus[]

export const persidanganStatusLabels: Record<PersidanganStatus, string> = {
  terjadwal: "Terjadwal",
  berlangsung: "Berlangsung",
  selesai: "Selesai",
  dibatalkan: "Dibatalkan",
}

export const persidanganStatusOptions = persidanganStatuses.map((value) => ({
  value,
  label: persidanganStatusLabels[value],
}))

export type PersidanganRow = PersidanganResponse

const dateFormatter = new Intl.DateTimeFormat("id-ID", {
  dateStyle: "medium",
  timeZone: "Asia/Jakarta",
})
const dateInputFormatter = new Intl.DateTimeFormat("en-CA", {
  timeZone: "Asia/Jakarta",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
})

export function formatPersidanganDate(value?: string) {
  if (!value) return "-"
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? "-" : dateFormatter.format(date)
}

export function getPersidanganDateInput(value?: string) {
  if (!value) return ""
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ""
  const parts = Object.fromEntries(
    dateInputFormatter
      .formatToParts(date)
      .map(({ type, value: part }) => [type, part]),
  )
  return `${parts.year}-${parts.month}-${parts.day}`
}

export function formatPersidanganTime(value?: string) {
  if (!value) return "-"
  const [hours, minutes] = value.split(":")
  return hours && minutes ? `${hours}:${minutes} WIB` : "-"
}

export function invalidatePersidangan(queryClient: QueryClient) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: ["persidangan"] }),
    queryClient.invalidateQueries({ queryKey: ["persidangan-options"] }),
  ])
}
