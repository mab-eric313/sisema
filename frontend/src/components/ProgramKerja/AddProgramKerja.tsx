import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"
import { type ProgramKerjaCreate, ProgramKerjaService } from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"
import { ProgramKerjaForm } from "./ProgramKerjaForm"
import {
  invalidateProgramKerja,
  type ProgramKerjaFormOptions,
} from "./programKerja"

export function AddProgramKerja({
  options,
}: {
  options: ProgramKerjaFormOptions
}) {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast("id")
  const mutation = useMutation({
    mutationFn: (body: ProgramKerjaCreate) =>
      ProgramKerjaService.createProgramKerja({
        body: {
          ...body,
          deskripsi: body.deskripsi || undefined,
          indikator_keberhasilan: body.indikator_keberhasilan || undefined,
        },
      }),
    onSuccess: () => {
      showSuccessToast("Program kerja berhasil ditambahkan")
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => invalidateProgramKerja(queryClient),
  })

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => !mutation.isPending && setOpen(next)}
    >
      <DialogTrigger asChild>
        <Button className="h-11 text-foreground dark:text-background">
          <Plus aria-hidden="true" />
          Tambah Program Kerja
        </Button>
      </DialogTrigger>
      <DialogContent
        showCloseButton={false}
        className="max-h-[calc(100dvh-2rem)] overflow-y-auto motion-reduce:animate-none sm:max-w-2xl"
      >
        <DialogHeader>
          <DialogTitle>Tambah Program Kerja</DialogTitle>
          <DialogDescription>
            Tentukan unit, jadwal, dan tujuan program kerja.
          </DialogDescription>
        </DialogHeader>
        <ProgramKerjaForm
          options={options}
          pending={mutation.isPending}
          onSubmit={(body) => mutation.mutate(body)}
        />
      </DialogContent>
    </Dialog>
  )
}
