import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import type { ComponentProps } from "react"

import {
  type PersidanganCreate,
  PersidanganService,
  type PersidanganUpdate,
} from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"
import { PersidanganForm } from "./PersidanganForm"
import { invalidatePersidangan, type PersidanganRow } from "./persidangan"

export function EditPersidangan({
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
  const options = useQuery({
    queryKey: ["persidangan-options"],
    queryFn: async () =>
      (await PersidanganService.readPersidanganPimpinanOptions()).data,
  })
  const mutation = useMutation({
    mutationFn: (body: PersidanganUpdate) =>
      PersidanganService.updatePersidangan({
        path: { id: persidangan.id },
        body,
      }),
    onSuccess: () => {
      showSuccessToast("Persidangan berhasil diperbarui")
      onClose()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => invalidatePersidangan(queryClient),
  })
  const leaders =
    options.data?.data.map((leader) => ({
      id: leader.id,
      label: leader.full_name || leader.email,
    })) ?? []
  const isLeaderActive = leaders.some(
    (leader) => leader.id === persidangan.id_pimpinan,
  )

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
          <DialogTitle>Edit Persidangan</DialogTitle>
          <DialogDescription className="wrap-anywhere">
            Perbarui informasi untuk {persidangan.judul}.
          </DialogDescription>
        </DialogHeader>
        {options.isPending ? (
          <p className="text-sm text-muted-foreground" role="status">
            Memuat pilihan pimpinan sidang
          </p>
        ) : options.isError ? (
          <div className="space-y-3" role="alert">
            <p className="text-sm text-destructive">
              Pilihan pimpinan sidang tidak dapat dimuat.
            </p>
            <ButtonRetry onClick={() => options.refetch()} />
          </div>
        ) : (
          <PersidanganForm
            persidangan={persidangan}
            activeLeaders={leaders}
            inactiveLeader={
              isLeaderActive
                ? undefined
                : {
                    id: persidangan.id_pimpinan,
                    label:
                      persidangan.users.full_name || persidangan.users.email,
                  }
            }
            pending={mutation.isPending}
            onSubmit={(body, changed) => {
              const fields = Object.entries(body).filter(
                ([field]) => changed[field as keyof PersidanganCreate],
              )
              if (fields.length) {
                mutation.mutate(Object.fromEntries(fields) as PersidanganUpdate)
              } else {
                onClose()
              }
            }}
          />
        )}
      </DialogContent>
    </Dialog>
  )
}

function ButtonRetry({ onClick }: { onClick: () => void }) {
  return (
    <Button
      type="button"
      variant="outline"
      className="min-h-11"
      onClick={onClick}
    >
      Coba Lagi
    </Button>
  )
}
