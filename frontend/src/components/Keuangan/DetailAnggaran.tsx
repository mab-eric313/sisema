import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type AnggaranResponse,
  ProgramKerjaService,
  RepositoriService,
  type TransaksiKeuanganCreate,
  type TransaksiKeuanganResponse,
  TransaksiKeuanganService,
  type TransaksiKeuanganUpdate,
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import useCustomToast from "@/hooks/useCustomToast"
import { useRbac } from "@/hooks/useRbac"
import { handleError } from "@/utils"

const schema = z.object({
  tanggal: z.string().min(1, "Tanggal wajib diisi"),
  jenis: z.enum(["pemasukan", "pengeluaran"]),
  nominal: z.number().positive("Nominal harus lebih dari 0"),
  id_bukti_dokumen: z.string().min(1, "Bukti dokumen wajib dipilih"),
  keterangan: z.string().optional(),
})
type FormData = z.infer<typeof schema>
const rupiah = new Intl.NumberFormat("id-ID", {
  style: "currency",
  currency: "IDR",
  maximumFractionDigits: 0,
})

const AddTransaksi = ({ anggaranId }: { anggaranId: number }) => {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const documents = useQuery({
    queryKey: ["keuangan", "dokumen"],
    queryFn: async () =>
      (await RepositoriService.readRepositories()).data?.data || [],
    enabled: open,
  })
  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      tanggal: new Date().toISOString().slice(0, 10),
      jenis: "pengeluaran",
      nominal: 0,
      id_bukti_dokumen: "",
      keterangan: "",
    },
  })
  const mutation = useMutation({
    mutationFn: (body: TransaksiKeuanganCreate) =>
      TransaksiKeuanganService.createTransaksiKeuangan({
        path: { anggaran_id: anggaranId },
        body,
      }),
    onSuccess: () => {
      showSuccessToast("Transaksi berhasil ditambahkan")
      form.reset()
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () =>
      queryClient.invalidateQueries({
        queryKey: ["keuangan", "transaksi", anggaranId],
      }),
  })
  const submit = (values: FormData) =>
    mutation.mutate({
      ...values,
      id_anggaran: anggaranId,
      tanggal: new Date(`${values.tanggal}T00:00:00`).toISOString(),
      keterangan: values.keterangan || null,
    })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button size="sm">
          <Plus className="mr-2 h-4 w-4" />
          Tambah Transaksi
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Tambah Transaksi</DialogTitle>
          <DialogDescription>
            Catat pemasukan atau pengeluaran anggaran.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(submit)} className="grid gap-4">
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
              name="jenis"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Jenis <span className="text-destructive">*</span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="pemasukan">Pemasukan</SelectItem>
                      <SelectItem value="pengeluaran">Pengeluaran</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="nominal"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Nominal (Rp) <span className="text-destructive">*</span>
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
              name="id_bukti_dokumen"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Bukti Dokumen <span className="text-destructive">*</span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue placeholder="Pilih dokumen" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {documents.data?.map((doc) => (
                        <SelectItem key={doc.id} value={doc.id}>
                          {doc.nama_dokumen} ({doc.jenis_dokumen})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FormMessage />
                  {documents.isError && (
                    <p className="text-sm text-destructive">
                      Daftar dokumen gagal dimuat.
                    </p>
                  )}
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="keterangan"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Keterangan</FormLabel>
                  <FormControl>
                    <Input {...field} />
                  </FormControl>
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

const EditTransaksi = ({
  anggaranId,
  transaksi,
}: {
  anggaranId: number
  transaksi: TransaksiKeuanganResponse
}) => {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const documents = useQuery({
    queryKey: ["keuangan", "dokumen"],
    queryFn: async () =>
      (await RepositoriService.readRepositories()).data?.data || [],
    enabled: open,
  })
  const form = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      tanggal: new Date(transaksi.tanggal).toISOString().slice(0, 10),
      jenis: transaksi.jenis,
      nominal: transaksi.nominal,
      id_bukti_dokumen: transaksi.id_bukti_dokumen,
      keterangan: transaksi.keterangan || "",
    },
  })
  const mutation = useMutation({
    mutationFn: (body: TransaksiKeuanganUpdate) =>
      TransaksiKeuanganService.updateTransaksiKeuangan({
        path: { anggaran_id: anggaranId, id: transaksi.id },
        body,
      }),
    onSuccess: () => {
      showSuccessToast("Transaksi berhasil diperbarui")
      setOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () =>
      queryClient.invalidateQueries({
        queryKey: ["keuangan", "transaksi", anggaranId],
      }),
  })
  const submit = (values: FormData) =>
    mutation.mutate({
      tanggal: new Date(`${values.tanggal}T00:00:00`).toISOString(),
      jenis: values.jenis,
      nominal: values.nominal,
      id_bukti_dokumen: values.id_bukti_dokumen,
      keterangan: values.keterangan || null,
    })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button size="sm" variant="outline">
          Edit
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Ubah Transaksi</DialogTitle>
          <DialogDescription>
            Perbarui catatan transaksi keuangan.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(submit)} className="grid gap-4">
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
              name="jenis"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Jenis <span className="text-destructive">*</span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="pemasukan">Pemasukan</SelectItem>
                      <SelectItem value="pengeluaran">Pengeluaran</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="nominal"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Nominal (Rp) <span className="text-destructive">*</span>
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
              name="id_bukti_dokumen"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    Bukti Dokumen <span className="text-destructive">*</span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue placeholder="Pilih dokumen" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {documents.data?.map((doc) => (
                        <SelectItem key={doc.id} value={doc.id}>
                          {doc.nama_dokumen} ({doc.jenis_dokumen})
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
              name="keterangan"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Keterangan</FormLabel>
                  <FormControl>
                    <Input {...field} />
                  </FormControl>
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

const DeleteTransaksi = ({
  anggaranId,
  id,
}: {
  anggaranId: number
  id: number
}) => {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const { hasPermission } = useRbac()
  const mutation = useMutation({
    mutationFn: () =>
      TransaksiKeuanganService.deleteTransaksiKeuangan({
        path: { anggaran_id: anggaranId, id },
      }),
    onSuccess: () => showSuccessToast("Transaksi berhasil dihapus"),
    onError: handleError.bind(showErrorToast),
    onSettled: () =>
      queryClient.invalidateQueries({
        queryKey: ["keuangan", "transaksi", anggaranId],
      }),
  })
  if (!hasPermission("KEUANGAN", "DELETE")) return null
  return (
    <Button
      size="sm"
      variant="ghost"
      className="text-destructive"
      disabled={mutation.isPending}
      onClick={() => mutation.mutate()}
    >
      Hapus
    </Button>
  )
}

const DetailAnggaran = ({
  anggaran,
  trigger,
}: {
  anggaran: AnggaranResponse
  trigger?: React.ReactNode
}) => {
  const [open, setOpen] = useState(false)
  const { hasPermission } = useRbac()
  const transactions = useQuery({
    queryKey: ["keuangan", "transaksi", anggaran.id],
    queryFn: async () =>
      (
        await TransaksiKeuanganService.readTransaksiAnggaran({
          path: { anggaran_id: anggaran.id },
        })
      ).data?.data || [],
    enabled: open,
    initialData: [],
  })
  const program = useQuery({
    queryKey: ["keuangan", "program", anggaran.id_program_kerja],
    queryFn: async () =>
      (
        await ProgramKerjaService.readProgramKerja({
          path: { id: anggaran.id_program_kerja },
        })
      ).data,
    enabled: open,
  })
  const realisasi = transactions.data.reduce(
    (total, item) =>
      total + (item.jenis === "pemasukan" ? item.nominal : -item.nominal),
    0,
  )
  const saldo =
    anggaran.total_anggaran -
    transactions.data.reduce(
      (total, item) =>
        total + (item.jenis === "pengeluaran" ? item.nominal : -item.nominal),
      0,
    )
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        {trigger || <Button variant="outline">Detail</Button>}
      </DialogTrigger>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-3xl">
        <DialogHeader>
          <DialogTitle>Detail Anggaran</DialogTitle>
          <DialogDescription>
            Informasi anggaran dan riwayat transaksi.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-2 rounded-lg border p-4 text-sm sm:grid-cols-2">
          <p>
            <span className="text-muted-foreground">Program Kerja: </span>
            {program.data?.nama || `Program #${anggaran.id_program_kerja}`}
          </p>
          <p>
            <span className="text-muted-foreground">Tahun Anggaran: </span>
            {anggaran.tahun_anggaran}
          </p>
          <p>
            <span className="text-muted-foreground">Total Anggaran: </span>
            {rupiah.format(anggaran.total_anggaran)}
          </p>
          <p>
            <span className="text-muted-foreground">Status: </span>
            {anggaran.status || "diajukan"}
          </p>
          <p>
            <span className="text-muted-foreground">Realisasi Bersih: </span>
            {rupiah.format(realisasi)}
          </p>
          <p>
            <span className="text-muted-foreground">Saldo Anggaran: </span>
            {rupiah.format(saldo)}
          </p>
        </div>
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Transaksi</h3>
          {hasPermission("KEUANGAN", "CREATE") && (
            <AddTransaksi anggaranId={anggaran.id} />
          )}
        </div>
        {transactions.isLoading ? (
          <p className="py-8 text-center text-sm text-muted-foreground">
            Memuat transaksi...
          </p>
        ) : transactions.isError ? (
          <p className="py-8 text-center text-sm text-destructive">
            Transaksi gagal dimuat.
          </p>
        ) : transactions.data.length === 0 ? (
          <p className="py-8 text-center text-sm text-muted-foreground">
            Belum ada transaksi.
          </p>
        ) : (
          <div className="overflow-x-auto rounded-md border">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Tanggal</TableHead>
                  <TableHead>Jenis</TableHead>
                  <TableHead>Nominal</TableHead>
                  <TableHead>Keterangan</TableHead>
                  <TableHead>Bukti</TableHead>
                  <TableHead>Aksi</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {transactions.data.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell>
                      {new Date(item.tanggal).toLocaleDateString("id-ID")}
                    </TableCell>
                    <TableCell>{item.jenis}</TableCell>
                    <TableCell>{rupiah.format(item.nominal)}</TableCell>
                    <TableCell>{item.keterangan || "-"}</TableCell>
                    <TableCell>
                      <span className="font-mono text-xs">
                        {item.id_bukti_dokumen}
                      </span>
                    </TableCell>
                    <TableCell className="flex gap-2">
                      {hasPermission("KEUANGAN", "UPDATE") && (
                        <EditTransaksi
                          anggaranId={anggaran.id}
                          transaksi={item}
                        />
                      )}
                      <DeleteTransaksi anggaranId={anggaran.id} id={item.id} />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
export default DetailAnggaran
