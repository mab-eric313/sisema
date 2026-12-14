import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Pencil } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type AspirasiResponse,
  AspirasiService,
  type AspirasiUpdate,
} from "@/client"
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
} from "@/components/ui/dialog"
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"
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
  status: z.string().optional(),
  prioritas: z.string().optional(),
})

type FormData = z.infer<typeof formSchema>

interface EditAspirasiProps {
  aspirasi: AspirasiResponse
  periodeOptions: Array<{ value: string; label: string }>
  onSuccess: () => void
}

const EditAspirasi = ({
  aspirasi,
  periodeOptions,
  onSuccess,
}: EditAspirasiProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const formatOptionValue = (val: string | null | undefined): string => {
    if (!val) return ""
    return val
  }

  const form = useForm<FormData>({
    resolver: zodResolver(formSchema),
    mode: "onBlur",
    criteriaMode: "all",
    defaultValues: {
      judul: aspirasi.judul,
      link_form: aspirasi.link_form || "",
      kategori: aspirasi.kategori || "",
      anonim: aspirasi.anonim,
      nama_lengkap: aspirasi.nama_lengkap || "",
      prodi: formatOptionValue(aspirasi.prodi),
      nim: aspirasi.nim || "",
      id_periode_kepengurusan:
        aspirasi.id_periode_kepengurusan?.toString() || "",
      status: aspirasi.status,
      prioritas: aspirasi.prioritas,
    },
  })

  const watchAnonim = form.watch("anonim")

  const mutation = useMutation({
    mutationFn: (data: AspirasiUpdate) =>
      AspirasiService.updateAspirasi({ path: { id: aspirasi.id }, body: data }),
    onSuccess: () => {
      showSuccessToast("Aspirasi berhasil diperbarui")
      setIsOpen(false)
      onSuccess()
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["aspirasi"] })
    },
  })

  const onSubmit = (data: FormData) => {
    const payload: AspirasiUpdate = {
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
    if (data.status) {
      payload.status = data.status as any
    }
    if (data.prioritas) {
      payload.prioritas = data.prioritas as any
    }
    mutation.mutate(payload)
  }

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => setIsOpen(true)}
      >
        <Pencil className="mr-2 h-4 w-4" />
        Edit Aspirasi
      </DropdownMenuItem>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Edit Aspirasi</DialogTitle>
          <DialogDescription>
            Perbarui informasi aspirasi di bawah ini.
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
                name="status"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Status</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih status" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="masuk">Masuk</SelectItem>
                        <SelectItem value="diverifikasi">
                          Diverifikasi
                        </SelectItem>
                        <SelectItem value="diproses">Diproses</SelectItem>
                        <SelectItem value="selesai">Selesai</SelectItem>
                        <SelectItem value="ditolak">Ditolak</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="prioritas"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Prioritas</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih prioritas" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="rendah">Rendah</SelectItem>
                        <SelectItem value="sedang">Sedang</SelectItem>
                        <SelectItem value="tinggi">Tinggi</SelectItem>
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

export default EditAspirasi
