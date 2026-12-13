import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type AnggaranResponse,
  type AnggaranUpdate,
  KeuanganService,
  type StatusAnggaran,
} from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { LoadingButton } from "@/components/ui/loading-button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

const schema = z.object({
  id_program_kerja: z.string().min(1, "Program kerja wajib dipilih"),
  tahun_anggaran: z.number().int().min(2000, "Tahun anggaran tidak valid"),
  total_anggaran: z.number().positive("Total anggaran harus lebih dari 0"),
  status: z.enum(["diajukan", "disetujui", "ditolak"]),
})
type FormData = z.infer<typeof schema>

const EditAnggaran = ({
  anggaran,
  programOptions,
}: {
  anggaran: AnggaranResponse
  programOptions: Array<{ value: string; label: string }>
}) => {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    values: {
      id_program_kerja: String(anggaran.id_program_kerja),
      tahun_anggaran: anggaran.tahun_anggaran,
      total_anggaran: anggaran.total_anggaran,
      status: anggaran.status || "diajukan",
    },
  })
  const mutation = useMutation({
    mutationFn: (body: AnggaranUpdate) =>
      KeuanganService.updateAnggaran({ path: { id: anggaran.id }, body }),
    onSuccess: () => {
      showSuccessToast("Anggaran berhasil diperbarui")
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["keuangan"] }),
  })
  const submit = (values: FormData) =>
    mutation.mutate({
      id_program_kerja: Number(values.id_program_kerja),
      tahun_anggaran: values.tahun_anggaran,
      total_anggaran: values.total_anggaran,
      status: values.status as StatusAnggaran,
    })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="ghost" className="w-full justify-start">
          Edit
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Ubah Anggaran</DialogTitle>
          <DialogDescription>
            Perbarui informasi anggaran program kerja.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(submit)} className="grid gap-4">
            <FormField
              control={form.control}
              name="id_program_kerja"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Program Kerja <span className="text-destructive">*</span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue placeholder="Pilih program kerja" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {programOptions.map((item) => (
                        <SelectItem key={item.value} value={item.value}>
                          {item.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="tahun_anggaran"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Tahun Anggaran <span className="text-destructive">*</span>
                  </FormLabel>
                  <FormControl>
                    <Input
                      type="number"
                      value={field.value}
                      onChange={(event) =>
                        field.onChange(Number(event.target.value))
                      }
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="total_anggaran"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Total Anggaran (Rp){" "}
                    <span className="text-destructive">*</span>
                  </FormLabel>
                  <FormControl>
                    <Input
                      type="number"
                      min="1"
                      value={field.value}
                      onChange={(event) =>
                        field.onChange(Number(event.target.value))
                      }
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="status"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Status</FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="diajukan">Diajukan</SelectItem>
                      <SelectItem value="disetujui">Disetujui</SelectItem>
                      <SelectItem value="ditolak">Ditolak</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setOpen(false)}
              >
                Batal
              </Button>
              <LoadingButton loading={mutation.isPending}>Simpan</LoadingButton>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  )
}
export default EditAnggaran
