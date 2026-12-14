import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Pencil } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type EvaluasiResponse,
  EvaluasiService,
  type EvaluasiUpdate,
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
import { LoadingButton } from "@/components/ui/loading-button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

const schema = z.object({
  capaian: z.string().min(1, "Capaian wajib diisi"),
  kendala: z.string(),
  rekomendasi: z.string(),
  nilai: z.enum(["sangat_baik", "baik", "cukup", "kurang", "sangat_kurang"]),
  status: z.enum(["draft", "final"]),
})
type FormData = z.infer<typeof schema>

const EditEvaluasi = ({ evaluasi }: { evaluasi: EvaluasiResponse }) => {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    values: {
      capaian: evaluasi.capaian,
      kendala: evaluasi.kendala || "",
      rekomendasi: evaluasi.rekomendasi || "",
      nilai: evaluasi.nilai,
      status: evaluasi.status || "draft",
    },
  })
  const mutation = useMutation({
    mutationFn: (body: EvaluasiUpdate) =>
      EvaluasiService.updateEvaluasi({ path: { id: evaluasi.id }, body }),
    onSuccess: () => {
      showSuccessToast("Evaluasi berhasil diperbarui")
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["evaluasi"] }),
  })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="ghost" className="w-full justify-start">
          <Pencil className="mr-2 h-4 w-4" />
          Ubah
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Ubah Evaluasi</DialogTitle>
          <DialogDescription>
            Perbarui capaian dan penilaian evaluasi.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit((data) => mutation.mutate(data))}>
            <div className="grid gap-4 py-4">
              <FormField
                control={form.control}
                name="capaian"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Capaian <span className="text-destructive">*</span>
                    </FormLabel>
                    <FormControl>
                      <Textarea {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="kendala"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Kendala</FormLabel>
                    <FormControl>
                      <Textarea {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="rekomendasi"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Rekomendasi</FormLabel>
                    <FormControl>
                      <Textarea {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="nilai"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Nilai <span className="text-destructive">*</span>
                    </FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger>
                          <SelectValue />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="sangat_baik">Sangat Baik</SelectItem>
                        <SelectItem value="baik">Baik</SelectItem>
                        <SelectItem value="cukup">Cukup</SelectItem>
                        <SelectItem value="kurang">Kurang</SelectItem>
                        <SelectItem value="sangat_kurang">
                          Sangat Kurang
                        </SelectItem>
                      </SelectContent>
                    </Select>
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
                        <SelectItem value="draft">Draft</SelectItem>
                        <SelectItem value="final">Final</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>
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
export default EditEvaluasi
