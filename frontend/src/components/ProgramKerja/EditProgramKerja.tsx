import { useMutation, useQueryClient } from "@tanstack/react-query"
import type { ComponentProps } from "react"
import {
  type ProgramKerjaCreate,
  ProgramKerjaService,
  type ProgramKerjaUpdate,
} from "@/client"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"
import { ProgramKerjaForm } from "./ProgramKerjaForm"
import {
  invalidateProgramKerja,
  type ProgramKerjaFormOptions,
  type ProgramKerjaRow,
} from "./programKerja"

interface EditProgramKerjaProps {
  program: ProgramKerjaRow
  options: ProgramKerjaFormOptions
  onClose: () => void
  onCloseAutoFocus: ComponentProps<typeof DialogContent>["onCloseAutoFocus"]
}

export function EditProgramKerja({
  program,
  options,
  onClose,
  onCloseAutoFocus,
}: EditProgramKerjaProps) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast("id")
  const mutation = useMutation({
    mutationFn: (body: ProgramKerjaUpdate) =>
      ProgramKerjaService.updateProgramKerja({
        path: { id: program.id },
        body,
      }),
    onSuccess: () => {
      showSuccessToast("Program kerja berhasil diperbarui")
      onClose()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => invalidateProgramKerja(queryClient, program.id),
  })

  return (
    <Dialog
      open
      onOpenChange={(open) => !open && !mutation.isPending && onClose()}
    >
      <DialogContent
        onCloseAutoFocus={onCloseAutoFocus}
        showCloseButton={false}
        className="max-h-[calc(100dvh-2rem)] overflow-y-auto motion-reduce:animate-none sm:max-w-2xl"
      >
        <DialogHeader>
          <DialogTitle>Edit Program Kerja</DialogTitle>
          <DialogDescription>
            Perbarui informasi untuk {program.nama}.
          </DialogDescription>
        </DialogHeader>
        <ProgramKerjaForm
          options={options}
          program={program}
          pending={mutation.isPending}
          onSubmit={(body, changed) => {
            const fields = Object.entries(body).filter(
              ([field]) => changed[field as keyof ProgramKerjaCreate],
            )
            if (fields.length) mutation.mutate(Object.fromEntries(fields))
            else onClose()
          }}
        />
      </DialogContent>
    </Dialog>
  )
}
