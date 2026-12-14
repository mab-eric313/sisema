import { type ReactNode, useState } from "react"

import type { EvaluasiResponse } from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"

interface DetailEvaluasiProps {
  evaluasi: EvaluasiResponse
  namaProgram: string
  namaUser: string
  trigger?: ReactNode
}

const DetailEvaluasi = ({
  evaluasi,
  namaProgram,
  namaUser,
  trigger,
}: DetailEvaluasiProps) => {
  const [open, setOpen] = useState(false)
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        {trigger || (
          <Button variant="ghost" className="w-full justify-start">
            Detail
          </Button>
        )}
      </DialogTrigger>
      <DialogContent className="max-h-[85vh] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Detail Evaluasi</DialogTitle>
          <DialogDescription>
            Informasi lengkap evaluasi program kerja.
          </DialogDescription>
        </DialogHeader>
        <dl className="grid gap-4 text-sm">
          <div>
            <dt className="font-medium text-muted-foreground">Program Kerja</dt>
            <dd>{namaProgram}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Evaluator</dt>
            <dd>{namaUser}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Tanggal</dt>
            <dd>
              {new Date(evaluasi.tanggal).toLocaleDateString("id-ID", {
                day: "numeric",
                month: "long",
                year: "numeric",
              })}
            </dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Nilai</dt>
            <dd>{evaluasi.nilai.replace(/_/g, " ")}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Status</dt>
            <dd>{evaluasi.status || "draft"}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Capaian</dt>
            <dd className="whitespace-pre-wrap">{evaluasi.capaian}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Kendala</dt>
            <dd className="whitespace-pre-wrap">{evaluasi.kendala || "-"}</dd>
          </div>
          <div>
            <dt className="font-medium text-muted-foreground">Rekomendasi</dt>
            <dd className="whitespace-pre-wrap">
              {evaluasi.rekomendasi || "-"}
            </dd>
          </div>
        </dl>
      </DialogContent>
    </Dialog>
  )
}
export default DetailEvaluasi
