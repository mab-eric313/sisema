import { useQuery } from "@tanstack/react-query"
import type { ComponentProps } from "react"

import { PersidanganService } from "@/client"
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
import { PersidanganStatus } from "./PersidanganStatus"
import {
  formatPersidanganDate,
  formatPersidanganTime,
  type PersidanganRow,
} from "./persidangan"

interface DetailPersidanganProps {
  persidangan: PersidanganRow
  onClose: () => void
  onCloseAutoFocus: ComponentProps<typeof DialogContent>["onCloseAutoFocus"]
}

export function DetailPersidangan({
  persidangan,
  onClose,
  onCloseAutoFocus,
}: DetailPersidanganProps) {
  const query = useQuery({
    queryKey: ["persidangan", "detail", persidangan.id],
    queryFn: async () =>
      (
        await PersidanganService.readPersidangan({
          path: { id: persidangan.id },
        })
      ).data,
  })
  const data = query.data ?? persidangan

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        onCloseAutoFocus={onCloseAutoFocus}
        showCloseButton={false}
        className="max-h-[calc(100dvh-2rem)] overflow-y-auto motion-reduce:animate-none"
      >
        <DialogHeader>
          <DialogTitle>Detail Persidangan</DialogTitle>
          <DialogDescription className="wrap-anywhere">
            {data.judul}
          </DialogDescription>
        </DialogHeader>
        <PersidanganStatus status={data.status} />
        <dl className="grid gap-4 border-y py-4 text-sm sm:grid-cols-2">
          {[
            ["Jenis Persidangan", data.jenis],
            ["Tanggal", formatPersidanganDate(data.tanggal)],
            [
              "Waktu",
              `${formatPersidanganTime(data.waktu_mulai)} sampai ${formatPersidanganTime(data.waktu_berakhir)}`,
            ],
            ["Tempat", data.tempat],
            ["Pimpinan Sidang", data.users.full_name || data.users.email],
          ].map(([label, value]) => (
            <div key={label} className="min-w-0">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="mt-1 wrap-anywhere font-medium">{value}</dd>
            </div>
          ))}
        </dl>
        <dl className="grid gap-4 text-sm">
          {[
            ["Agenda", data.agenda],
            ["Hasil Persidangan", data.hasil],
          ].map(([label, value]) => (
            <div key={label}>
              <dt className="font-medium">{label}</dt>
              <dd className="mt-1 wrap-anywhere whitespace-pre-wrap text-muted-foreground">
                {value || "Belum dicatat"}
              </dd>
            </div>
          ))}
        </dl>
        {query.isFetching && (
          <p className="text-xs text-muted-foreground" role="status">
            Memperbarui detail persidangan
          </p>
        )}
        {query.isError && (
          <div className="space-y-2 rounded-md border p-3" role="alert">
            <p className="text-sm text-muted-foreground">
              Detail terbaru tidak dapat dimuat. Data daftar tetap ditampilkan.
            </p>
            <Button
              type="button"
              variant="outline"
              className="min-h-11"
              onClick={() => query.refetch()}
            >
              Coba Lagi
            </Button>
          </div>
        )}
        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline" className="min-h-11">
              Tutup
            </Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
