import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import { type AspirasiCreate, AspirasiService } from "@/client"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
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

const KATEGORI_OPTIONS = [
  { value: "akademik", label: "Akademik" },
  { value: "fasilitas", label: "Fasilitas" },
  { value: "organisasi", label: "Organisasi" },
  { value: "layanan", label: "Layanan" },
  { value: "lainnya", label: "Lainnya" },
] as const

const PRODI_OPTIONS = [
  { value: "magister_manajemen", label: "Magister Manajemen" },
  { value: "akuntansi", label: "Akuntansi" },
  { value: "manajemen_bisnis_islam", label: "Manajemen Bisnis Islam" },
  { value: "manajemen", label: "Manajemen" },
  { value: "manajemen_rekayasa", label: "Manajemen Rekayasa" },
  { value: "teknik_kimia", label: "Teknik Kimia" },
  { value: "teknik_logistik", label: "Teknik Logistik" },
  { value: "teknologi_agroindustri", label: "Teknologi Agroindustri" },
  { value: "dkv", label: "DKV" },
  { value: "informatika", label: "Informatika" },
  { value: "sistem_informasi", label: "Sistem Informasi" },
] as const

const formSchema = z.object({
  judul: z.string().min(1, { message: "Judul wajib diisi" }),
  link_form: z.string().optional().or(z.literal("")),
  kategori: z.string().optional(),
  anonim: z.boolean(),
  nama_lengkap: z.string().optional(),
  prodi: z.string().optional(),
  nim: z.string().optional(),
  id_periode_kepengurusan: z.string().optional().or(z.literal("")),
})

type FormData = z.infer<typeof formSchema>

interface AddAspirasiProps {
  periodeOptions: Array<{ value: string; label: string }>
}

const AddAspirasi = ({ periodeOptions }: AddAspirasiProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const form = useForm<FormData>({
    resolver: zodResolver(formSchema),
    mode: "onBlur",
    criteriaMode: "all",
    defaultValues: {
      judul: "",
      link_form: "",
      kategori: "lainnya",
      anonim: true,
      nama_lengkap: "",
      prodi: "",
      nim: "",
      id_periode_kepengurusan: "",
    },
  })

  const watchAnonim = form.watch("anonim")

  const mutation = useMutation({
    mutationFn: (data: AspirasiCreate) =>
      AspirasiService.createAspirasi({ body: data }),
    onSuccess: () => {
      showSuccessToast("Aspirasi berhasil ditambahkan")
      form.reset()
      setIsOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["aspirasi"] })
    },
  })

  const onSubmit = (data: FormData) => {
    const payload: AspirasiCreate = {
      judul: data.judul,
      link_form: data.link_form || null,
      kategori: data.kategori || null,
      anonim: data.anonim,
      nama_lengkap: data.nama_lengkap || null,
      prodi: (data.prodi || undefined) as any,
      nim: data.nim || null,
      id_periode_kepengurusan: data.id_periode_kepengurusan
        ? Number(data.id_periode_kepengurusan)
        : null,
    }
    mutation.mutate(payload)
  }

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="mr-2 h-4 w-4" />
          Tambah Aspirasi
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Tambah Aspirasi</DialogTitle>
          <DialogDescription>
            Lengkapi formulir di bawah ini untuk menyampaikan aspirasi baru.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)}>
            <div className="grid gap-4 py-4">
              <FormField
                control={form.control}
                name="judul"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Judul <span className="text-destructive">*</span>
                    </FormLabel>
                    <FormControl>
                      <Input placeholder="Masukkan judul aspirasi" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="link_form"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Tautan</FormLabel>
                    <FormControl>
                      <Input placeholder="https://contoh.com/form" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="kategori"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Kategori</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih kategori" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {KATEGORI_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            {opt.label}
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
                name="id_periode_kepengurusan"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Periode Kepengurusan</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih periode" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="">Tanpa Periode</SelectItem>
                        {periodeOptions.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            {opt.label}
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
                name="anonim"
                render={({ field }) => (
                  <FormItem className="flex items-center gap-3 space-y-0">
                    <FormControl>
                      <Checkbox
                        checked={field.value}
                        onCheckedChange={field.onChange}
                      />
                    </FormControl>
                    <FormLabel className="font-normal">
                      Kirim sebagai Anonim
                    </FormLabel>
                  </FormItem>
                )}
              />

              {!watchAnonim && (
                <>
                  <FormField
                    control={form.control}
                    name="nama_lengkap"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Nama Lengkap</FormLabel>
                        <FormControl>
                          <Input
                            placeholder="Nama lengkap pelapor"
                            {...field}
                          />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />

                  <FormField
                    control={form.control}
                    name="prodi"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Program Studi</FormLabel>
                        <Select
                          onValueChange={field.onChange}
                          value={field.value}
                        >
                          <FormControl>
                            <SelectTrigger className="w-full">
                              <SelectValue placeholder="Pilih program studi" />
                            </SelectTrigger>
                          </FormControl>
                          <SelectContent>
                            {PRODI_OPTIONS.map((opt) => (
                              <SelectItem key={opt.value} value={opt.value}>
                                {opt.label}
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
                    name="nim"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>NIM</FormLabel>
                        <FormControl>
                          <Input
                            placeholder="Nomor Induk Mahasiswa"
                            {...field}
                          />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                </>
              )}
            </div>

            <DialogFooter>
              <DialogClose asChild>
                <Button variant="outline" disabled={mutation.isPending}>
                  Batal
                </Button>
              </DialogClose>
              <LoadingButton type="submit" loading={mutation.isPending}>
                Simpan
              </LoadingButton>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  )
}

export default AddAspirasi
