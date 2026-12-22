import { useMutation, useQueryClient } from "@tanstack/react-query"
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
import { LoadingButton } from "@/components/ui/loading-button"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"
import { invalidatePersidangan, type PersidanganRow } from "./persidangan"

export function DeletePersidangan({
  persidangan,
  onClose,
  onCloseAutoFocus,
}: {
  persidangan: PersidanganRow
  onClose: () => void
  onCloseAutoFocus: ComponentProps<typeof DialogContent>["onCloseAutoFocus"]
}) {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast("id")
  const mutation = useMutation({
    mutationFn: () =>
      PersidanganService.deletePersidangan({
        path: { id: persidangan.id },
      }),
    onSuccess: () => {
      showSuccessToast("Persidangan berhasil dihapus")
      onClose()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => invalidatePersidangan(queryClient),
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
          <DialogTitle>Hapus Persidangan</DialogTitle>
          <DialogDescription className="wrap-anywhere">
            Hapus persidangan “{persidangan.judul}”? Tindakan ini tidak dapat
            dibatalkan.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose asChild>
            <Button
              variant="outline"
              className="min-h-11"
              disabled={mutation.isPending}
            >
              Batal
            </Button>
          </DialogClose>
          <LoadingButton
            variant="destructive"
            className="min-h-11 dark:bg-destructive dark:text-background dark:hover:bg-destructive/90"
            loading={mutation.isPending}
            onClick={() => mutation.mutate()}
          >
            Hapus Persidangan
          </LoadingButton>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
