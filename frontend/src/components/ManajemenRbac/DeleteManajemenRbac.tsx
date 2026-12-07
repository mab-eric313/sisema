import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Trash2 } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"

import { type ManajemenRBACResponse, ManajemenRbacService } from "@/client"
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
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"
import { LoadingButton } from "@/components/ui/loading-button"
import useCustomToast from "@/hooks/useCustomToast"
import { getModuleMeta } from "@/lib/rbac"
import { handleError } from "@/utils"

interface DeleteManajemenRbacProps {
  rule: ManajemenRBACResponse
  onSuccess: () => void
}

const DeleteManajemenRbac = ({ rule, onSuccess }: DeleteManajemenRbacProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const { handleSubmit } = useForm()

  const mutation = useMutation({
    mutationFn: (id: number) =>
      ManajemenRbacService.deleteManajemenRbac({ path: { id } }),
    onSuccess: () => {
      showSuccessToast("Aturan RBAC berhasil dihapus")
      setIsOpen(false)
      onSuccess()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["manajemen-rbacs"] })
      queryClient.invalidateQueries({ queryKey: ["my-manajemen-rbacs"] })
    },
  })

  const onSubmit = async () => {
    mutation.mutate(rule.id)
  }

  const moduleMeta = getModuleMeta(rule.nama)

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DropdownMenuItem
        variant="destructive"
        onSelect={(e) => e.preventDefault()}
        onClick={() => setIsOpen(true)}
      >
        <Trash2 />
        Hapus Aturan
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-md">
        <form onSubmit={handleSubmit(onSubmit)}>
          <DialogHeader>
            <DialogTitle>Hapus Aturan RBAC</DialogTitle>
            <DialogDescription>
              Anda akan menghapus hak akses role{" "}
              <strong>{rule.role_nama ?? `#${rule.id_role}`}</strong> untuk
              modul <strong>{moduleMeta.label}</strong>. Tindakan ini akan
              langsung mencabut izin akses role tersebut.
            </DialogDescription>
          </DialogHeader>

          <DialogFooter className="mt-4">
            <DialogClose asChild>
              <Button variant="outline" disabled={mutation.isPending}>
                Batal
              </Button>
            </DialogClose>
            <LoadingButton
              variant="destructive"
              type="submit"
              loading={mutation.isPending}
            >
              Hapus
            </LoadingButton>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

export default DeleteManajemenRbac
