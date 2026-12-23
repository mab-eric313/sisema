import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"

import { type PersidanganCreate, PersidanganService } from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"
import { PersidanganForm } from "./PersidanganForm"
import { invalidatePersidangan } from "./persidangan"

export function AddPersidangan() {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast("id")
  const options = useQuery({
    queryKey: ["persidangan-options"],
    queryFn: async () =>
      (await PersidanganService.readPersidanganPimpinanOptions()).data,
    enabled: open,
  })
  const mutation = useMutation({
    mutationFn: (body: PersidanganCreate) =>
      PersidanganService.createPersidangan({ body }),
    onSuccess: () => {
      showSuccessToast("Persidangan berhasil ditambahkan")
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => invalidatePersidangan(queryClient),
  })
  const leaders =
    options.data?.data.map((leader) => ({
      id: leader.id,
      label: leader.full_name || leader.email,
    })) ?? []

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => !mutation.isPending && setOpen(next)}
    >
      <DialogTrigger asChild>
        <Button className="min-h-11 text-foreground dark:text-background">
          <Plus aria-hidden="true" />
          Tambah Persidangan
        </Button>
      </DialogTrigger>
      <DialogContent
        showCloseButton={false}
        className="max-h-[calc(100dvh-2rem)] overflow-y-auto motion-reduce:animate-none sm:max-w-2xl"
      >
        <DialogHeader>
          <DialogTitle>Tambah Persidangan</DialogTitle>
          <DialogDescription>
            Tentukan jadwal, agenda, dan pimpinan persidangan.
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
            <Button
              type="button"
              variant="outline"
              className="min-h-11"
              onClick={() => options.refetch()}
            >
              Coba Lagi
            </Button>
          </div>
        ) : leaders.length === 0 ? (
          <div className="space-y-4" role="status">
            <p className="text-sm text-muted-foreground">
              Belum ada pimpinan aktif yang bisa dipilih. Aktifkan akun pimpinan
              sebelum menambahkan persidangan.
            </p>
            <DialogFooter>
              <DialogClose asChild>
                <Button variant="outline" className="min-h-11">
                  Tutup
                </Button>
              </DialogClose>
            </DialogFooter>
          </div>
        ) : (
          <PersidanganForm
            activeLeaders={leaders}
            pending={mutation.isPending}
            onSubmit={(body) => mutation.mutate(body)}
          />
        )}
      </DialogContent>
    </Dialog>
  )
}
