import { useMutation, useQueryClient } from "@tanstack/react-query"
import { isAxiosError } from "axios"
import type { ComponentProps } from "react"
import { ProgramKerjaService } from "@/client"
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
import { LoadingButton } from "@/components/ui/loading-button"
import useCustomToast from "@/hooks/useCustomToast"
import { invalidateProgramKerja, type ProgramKerjaRow } from "./programKerja"

interface DeleteProgramKerjaProps {
  program: ProgramKerjaRow
  onClose: () => void
  onCloseAutoFocus: ComponentProps<typeof DialogContent>["onCloseAutoFocus"]
}

export function DeleteProgramKerja({
  program,
  onClose,
  onCloseAutoFocus,
}: DeleteProgramKerjaProps) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast("id")
  const mutation = useMutation({
    mutationFn: () =>
      ProgramKerjaService.deleteProgramKerja({ path: { id: program.id } }),
    onSuccess: () => {
      showSuccessToast("Program kerja berhasil dihapus")
      onClose()
    },
    onError: (error) => {
      if (isAxiosError(error) && error.response?.status === 409) {
        showErrorToast(
          "Program kerja masih memiliki data terkait dan tidak dapat dihapus",
        )
      } else {
        showErrorToast("Program kerja gagal dihapus. Coba lagi.")
      }
    },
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
        className="motion-reduce:animate-none sm:max-w-md"
      >
        <DialogHeader>
          <DialogTitle>Hapus Program Kerja</DialogTitle>
          <DialogDescription className="break-words">
            Hapus program kerja “{program.nama}”? Tindakan ini tidak dapat
            dibatalkan.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose asChild>
            <Button
              variant="outline"
              className="h-11"
              disabled={mutation.isPending}
            >
              Batal
            </Button>
          </DialogClose>
          <LoadingButton
            variant="destructive"
            className="h-11 dark:bg-destructive dark:text-background dark:hover:bg-destructive/90"
            loading={mutation.isPending}
            onClick={() => mutation.mutate()}
          >
            Hapus
          </LoadingButton>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
