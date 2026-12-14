import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Plus, Trash2 } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type AspirasiResponse,
  type AspirasiTindakLanjutCreate,
  AspirasiTindakLanjutService,
  type AspirasiTindakLanjutUpdate,
} from "@/client"
import { Badge } from "@/components/ui/badge"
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
import {
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { LoadingButton } from "@/components/ui/loading-button"
import { Textarea } from "@/components/ui/textarea"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

const actionSchema = z.object({
  tanggal: z.string().min(1, { message: "Tanggal wajib diisi" }),
  tindakan: z.string().min(1, { message: "Tindakan wajib diisi" }),
  hasil: z.string().optional(),
})

type ActionFormData = z.infer<typeof actionSchema>

interface ActionItem {
  id: number
  tanggal: string
  tindakan: string
  hasil: string | null
}

interface ActionItemComponentProps {
  item: ActionItem
  onEdit: (item: ActionItem) => void
  onDelete: (id: number) => void
}

const ActionItem = ({ item, onEdit, onDelete }: ActionItemComponentProps) => (
  <div className="rounded-lg border p-4 space-y-2">
    <div className="flex items-center justify-between">
      <Badge variant="outline">
        {new Date(item.tanggal).toLocaleDateString("id-ID", {
          day: "numeric",
          month: "long",
          year: "numeric",
        })}
      </Badge>
      <div className="flex gap-1">
        <Button variant="ghost" size="icon" onClick={() => onEdit(item)}>
          <Plus className="h-3 w-3 rotate-45" />
        </Button>
        <Button variant="ghost" size="icon" onClick={() => onDelete(item.id)}>
          <Trash2 className="h-3 w-3 text-destructive" />
        </Button>
      </div>
    </div>
    <p className="text-sm font-medium">{item.tindakan}</p>
    {item.hasil && (
      <p className="text-sm text-muted-foreground">Hasil: {item.hasil}</p>
    )}
  </div>
)

interface DetailAspirasiProps {
  aspirasi: AspirasiResponse
}

const formatProdi = (val: string | null): string => {
  if (!val) return "-"
  return val.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())
}

const DetailAspirasi = ({ aspirasi }: DetailAspirasiProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const { data: actionsData } = useQuery({
    queryKey: ["tindak-lanjut", aspirasi.id],
    queryFn: async () =>
      (
        await AspirasiTindakLanjutService.readAspirasiTindakLanjuts({
          path: { aspirasi_id: aspirasi.id },
        })
      ).data,
    enabled: isOpen,
  })

  const [editingAction, setEditingAction] = useState<{
    id: number
    tanggal: string
    tindakan: string
    hasil: string
  } | null>(null)

  const actionForm = useForm<ActionFormData>({
    resolver: zodResolver(actionSchema),
    mode: "onBlur",
    criteriaMode: "all",
    defaultValues: {
      tanggal: new Date().toISOString().split("T")[0],
      tindakan: "",
      hasil: "",
    },
  })

  const actionMutation = useMutation({
    mutationFn: (payload: {
      id?: number
      body: AspirasiTindakLanjutCreate | AspirasiTindakLanjutUpdate
    }) => {
      if (payload.id) {
        return AspirasiTindakLanjutService.updateAspirasiTindakLanjut({
          path: { aspirasi_id: aspirasi.id, id: payload.id },
          body: payload.body as AspirasiTindakLanjutUpdate,
        })
      }
      return AspirasiTindakLanjutService.createAspirasiTindakLanjut({
        path: { aspirasi_id: aspirasi.id },
        body: payload.body as AspirasiTindakLanjutCreate,
      })
    },
    onSuccess: () => {
      showSuccessToast(
        editingAction
          ? "Tindak lanjut berhasil diperbarui"
          : "Tindak lanjut berhasil ditambahkan",
      )
      actionForm.reset()
      setEditingAction(null)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({
        queryKey: ["tindak-lanjut", aspirasi.id],
      })
    },
  })

  const deleteActionMutation = useMutation({
    mutationFn: (id: number) =>
      AspirasiTindakLanjutService.deleteAspirasiTindakLanjut({
        path: { aspirasi_id: aspirasi.id, id },
      }),
    onSuccess: () => {
      showSuccessToast("Tindak lanjut berhasil dihapus")
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({
        queryKey: ["tindak-lanjut", aspirasi.id],
      })
    },
  })

  const submitAction = (data: ActionFormData) => {
    if (editingAction) {
      actionMutation.mutate({
        id: editingAction.id,
        body: { ...data } as AspirasiTindakLanjutUpdate,
      })
    } else {
      actionMutation.mutate({
        body: { ...data } as AspirasiTindakLanjutCreate,
      })
    }
  }

  const handleEditAction = (item: {
    id: number
    tanggal: string
    tindakan: string
    hasil: string | null
  }) => {
    setEditingAction({
      id: item.id,
      tanggal: new Date(item.tanggal).toISOString().split("T")[0],
      tindakan: item.tindakan,
      hasil: item.hasil || "",
    })
    actionForm.reset({
      tanggal: new Date(item.tanggal).toISOString().split("T")[0],
      tindakan: item.tindakan,
      hasil: item.hasil || "",
    })
  }

  const statusLabels: Record<string, string> = {
    masuk: "Masuk",
    diverifikasi: "Diverifikasi",
    diproses: "Diproses",
    selesai: "Selesai",
    ditolak: "Ditolak",
  }

  const prioritasLabels: Record<string, string> = {
    rendah: "Rendah",
    sedang: "Sedang",
    tinggi: "Tinggi",
  }

  return (
    <>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => setIsOpen(true)}
      >
        Lihat Detail
      </DropdownMenuItem>
      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="sm:max-w-xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{aspirasi.judul}</DialogTitle>
            <DialogDescription>
              Detail aspirasi dan daftar tindak lanjut
            </DialogDescription>
          </DialogHeader>

          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-muted-foreground">Kategori:</span>{" "}
                <Badge variant="outline" className="ml-1 capitalize">
                  {aspirasi.kategori || "-"}
                </Badge>
              </div>
              <div>
                <span className="text-muted-foreground">Prioritas:</span>{" "}
                <Badge variant="outline" className="ml-1">
                  {prioritasLabels[aspirasi.prioritas] || aspirasi.prioritas}
                </Badge>
              </div>
              <div>
                <span className="text-muted-foreground">Status:</span>{" "}
                <Badge variant="secondary" className="ml-1">
                  {statusLabels[aspirasi.status] || aspirasi.status}
                </Badge>
              </div>
              <div>
                <span className="text-muted-foreground">Pelapor:</span>{" "}
                {aspirasi.anonim ||
                (!aspirasi.nama_lengkap && !aspirasi.prodi && !aspirasi.nim) ? (
                  <Badge variant="outline" className="ml-1">
                    Anonim
                  </Badge>
                ) : (
                  <span className="ml-1">
                    {aspirasi.nama_lengkap || "-"} {formatProdi(aspirasi.prodi)}
                    {aspirasi.nim && ` (${aspirasi.nim})`}
                  </span>
                )}
              </div>
              <div className="col-span-2">
                <span className="text-muted-foreground">Tanggal Masuk:</span>{" "}
                <span className="ml-1">
                  {new Date(aspirasi.tanggal_masuk).toLocaleDateString(
                    "id-ID",
                    {
                      day: "numeric",
                      month: "long",
                      year: "numeric",
                    },
                  )}
                </span>
              </div>
              {aspirasi.link_form && (
                <div className="col-span-2">
                  <span className="text-muted-foreground">Tautan:</span>{" "}
                  <span className="ml-1">
                    <a
                      href={aspirasi.link_form}
                      target="_blank"
                      rel="noreferrer"
                      className="text-primary underline"
                    >
                      {aspirasi.link_form}
                    </a>
                  </span>
                </div>
              )}
            </div>

            <div className="border-t pt-4 mt-2">
              <div className="flex items-center justify-between mb-4">
                <h4 className="text-sm font-semibold">Tindak Lanjut</h4>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => {
                    setEditingAction(null)
                    actionForm.reset({
                      tanggal: new Date().toISOString().split("T")[0],
                      tindakan: "",
                      hasil: "",
                    })
                  }}
                >
                  <Plus className="mr-1 h-3 w-3" /> Tambah
                </Button>
              </div>

              <form onSubmit={actionForm.handleSubmit(submitAction)}>
                <div className="space-y-3 mb-4">
                  <FormField
                    control={actionForm.control}
                    name="tanggal"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Tanggal</FormLabel>
                        <FormControl>
                          <Input type="date" {...field} />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                  <FormField
                    control={actionForm.control}
                    name="tindakan"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>
                          Tindakan <span className="text-destructive">*</span>
                        </FormLabel>
                        <FormControl>
                          <Textarea
                            placeholder="Deskripsi tindakan yang diambil"
                            {...field}
                          />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                  <FormField
                    control={actionForm.control}
                    name="hasil"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Hasil</FormLabel>
                        <FormControl>
                          <Textarea
                            placeholder="Hasil dari tindakan (opsional)"
                            {...field}
                          />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                  <LoadingButton
                    type="submit"
                    loading={actionMutation.isPending}
                  >
                    {editingAction
                      ? "Simpan Perubahan"
                      : "Simpan Tindak Lanjut"}
                  </LoadingButton>
                </div>
              </form>

              {actionsData?.data.length === 0 && (
                <p className="text-sm text-muted-foreground text-center py-4">
                  Belum ada tindak lanjut.
                </p>
              )}

              <div className="space-y-3">
                {actionsData?.data.map((item) => (
                  <ActionItem
                    key={item.id}
                    item={{
                      id: item.id,
                      tanggal: item.tanggal,
                      tindakan: item.tindakan,
                      hasil: item.hasil ?? null,
                    }}
                    onEdit={handleEditAction}
                    onDelete={(id) => deleteActionMutation.mutate(id)}
                  />
                ))}
              </div>
            </div>
          </div>

          <DialogFooter>
            <DialogClose asChild>
              <Button variant="outline">Tutup</Button>
            </DialogClose>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}

export default DetailAspirasi
