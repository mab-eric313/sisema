import type { ComponentProps } from "react"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { ProgramStatus } from "./ProgramStatus"
import { formatProgramDate, type ProgramKerjaRow } from "./programKerja"

interface DetailProgramKerjaProps {
  program: ProgramKerjaRow
  onClose: () => void
  onCloseAutoFocus: ComponentProps<typeof DialogContent>["onCloseAutoFocus"]
}

export function DetailProgramKerja({
  program,
  onClose,
  onCloseAutoFocus,
}: DetailProgramKerjaProps) {
  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        onCloseAutoFocus={onCloseAutoFocus}
        showCloseButton={false}
        className="max-h-[calc(100dvh-2rem)] overflow-y-auto motion-reduce:animate-none"
      >
        <DialogHeader>
          <DialogTitle>Detail Program Kerja</DialogTitle>
          <DialogDescription className="wrap-anywhere">
            {program.nama}
          </DialogDescription>
        </DialogHeader>
        <ProgramStatus status={program.status} />
        <dl className="grid grid-cols-2 gap-4 border-y py-4 text-sm">
          {[
            ["Unit", program.namaUnit],
            ["Periode Kepengurusan", program.namaPeriode],
            ["Tanggal Mulai", formatProgramDate(program.tanggal_mulai, true)],
            [
              "Tanggal Berakhir",
              formatProgramDate(program.tanggal_berakhir, true),
            ],
          ].map(([label, value]) => (
            <div key={label} className="min-w-0">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="mt-1 wrap-anywhere font-medium">{value}</dd>
            </div>
          ))}
        </dl>
        <dl className="grid gap-4 text-sm">
          {[
            ["Deskripsi", program.deskripsi],
            ["Tujuan", program.tujuan],
            ["Indikator Keberhasilan", program.indikator_keberhasilan],
          ].map(([label, value]) => (
            <div key={label}>
              <dt className="font-medium">{label}</dt>
              <dd className="mt-1 wrap-anywhere whitespace-pre-wrap text-muted-foreground">
                {value || "-"}
              </dd>
            </div>
          ))}
        </dl>
        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline" className="h-11">
              Tutup
            </Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
