import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type EvaluasiCreate,
  EvaluasiService,
  type NilaiEvaluasi,
  type StatusEvaluasi,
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
import { Textarea } from "@/components/ui/textarea"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

const schema = z.object({
  id_program_kerja: z.string().min(1, "Program kerja wajib dipilih"),
  id_user: z.string().min(1, "Evaluator wajib dipilih"),
  tanggal: z.string().min(1, "Tanggal wajib diisi"),
  capaian: z.string().min(1, "Capaian wajib diisi"),
  kendala: z.string().optional(),
  rekomendasi: z.string().optional(),
  nilai: z.enum(["sangat_baik", "baik", "cukup", "kurang", "sangat_kurang"]),
  status: z.enum(["draft", "final"]),
})
type FormData = z.infer<typeof schema>

interface AddEvaluasiProps {
  programOptions: Array<{ value: string; label: string }>
  userOptions: Array<{ value: string; label: string }>
}

const nilaiOptions: Array<{ value: NilaiEvaluasi; label: string }> = [
  { value: "sangat_baik", label: "Sangat Baik" },
  { value: "baik", label: "Baik" },
  { value: "cukup", label: "Cukup" },
  { value: "kurang", label: "Kurang" },
  { value: "sangat_kurang", label: "Sangat Kurang" },
]

const AddEvaluasi = ({ programOptions, userOptions }: AddEvaluasiProps) => {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      id_program_kerja: "",
      id_user: "",
      tanggal: new Date().toISOString().slice(0, 10),
      capaian: "",
      kendala: "",
      rekomendasi: "",
      nilai: "cukup",
      status: "draft",
    },
  })
  const mutation = useMutation({
    mutationFn: (body: EvaluasiCreate) =>
      EvaluasiService.createEvaluasi({ body }),
    onSuccess: () => {
      showSuccessToast("Evaluasi berhasil ditambahkan")
      form.reset()
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["evaluasi"] }),
  })
  const submit = (data: FormData) =>
    mutation.mutate({
      id_program_kerja: Number(data.id_program_kerja),
      id_user: data.id_user,
      tanggal: data.tanggal,
      capaian: data.capaian,
      kendala: data.kendala || null,
      rekomendasi: data.rekomendasi || null,
      nilai: data.nilai,
      status: data.status as StatusEvaluasi,
    })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="mr-2 h-4 w-4" />
          Tambah Evaluasi
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Tambah Evaluasi</DialogTitle>
          <DialogDescription>
            Lengkapi data evaluasi program kerja.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(submit)}>
            <div className="grid max-h-[65vh] gap-4 overflow-y-auto py-4">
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
                        {programOptions.map((option) => (
                          <SelectItem key={option.value} value={option.value}>
                            {option.label}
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
                name="id_user"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Evaluator <span className="text-destructive">*</span>
                    </FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger>
                          <SelectValue placeholder="Pilih evaluator" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {userOptions.map((option) => (
                          <SelectItem key={option.value} value={option.value}>
                            {option.label}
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
                name="tanggal"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Tanggal <span className="text-destructive">*</span>
                    </FormLabel>
                    <FormControl>
                      <Input type="date" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="capaian"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Capaian <span className="text-destructive">*</span>
                    </FormLabel>
                    <FormControl>
                      <Textarea
                        {...field}
                        placeholder="Uraikan capaian program kerja"
                      />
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
                        {nilaiOptions.map((option) => (
                          <SelectItem key={option.value} value={option.value}>
                            {option.label}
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
export default AddEvaluasi
