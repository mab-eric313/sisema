import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
import { z } from "zod"

import type {
  PersidanganCreate,
  PersidanganResponse,
  PersidanganStatus,
} from "@/client"
import { Button } from "@/components/ui/button"
import { DialogClose, DialogFooter } from "@/components/ui/dialog"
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
import {
  getPersidanganDateInput,
  persidanganStatuses,
  persidanganStatusLabels,
} from "./persidangan"

const dateSchema = z
  .string()
  .min(1, "Tanggal wajib dipilih")
  .regex(/^\d{4}-\d{2}-\d{2}$/, "Pilih tanggal yang valid")
  .refine((value) => {
    if (!value) return false
    const date = new Date(`${value}T00:00:00Z`)
    return (
      Number.isFinite(date.getTime()) &&
      date.toISOString().slice(0, 10) === value
    )
  }, "Pilih tanggal yang valid")

const timeSchema = z.string().regex(/^\d{2}:\d{2}$/, "Pilih waktu yang valid")

const schema = z
  .object({
    jenis: z
      .string()
      .trim()
      .min(1, "Jenis persidangan wajib diisi")
      .max(255, "Jenis persidangan maksimal 255 karakter"),
    judul: z
      .string()
      .trim()
      .min(1, "Judul persidangan wajib diisi")
      .max(255, "Judul persidangan maksimal 255 karakter"),
    agenda: z.string().trim(),
    tanggal: dateSchema,
    waktu_mulai: timeSchema,
    waktu_berakhir: timeSchema,
    tempat: z
      .string()
      .trim()
      .min(1, "Tempat persidangan wajib diisi")
      .max(255, "Tempat maksimal 255 karakter"),
    id_pimpinan: z.string().uuid("Pilih pimpinan sidang"),
    status: z.enum(persidanganStatuses),
    hasil: z.string().trim(),
  })
  .refine(
    ({ waktu_mulai, waktu_berakhir }) =>
      !/^\d{2}:\d{2}$/.test(waktu_mulai) ||
      !/^\d{2}:\d{2}$/.test(waktu_berakhir) ||
      waktu_berakhir > waktu_mulai,
    {
      path: ["waktu_berakhir"],
      message: "Waktu berakhir harus setelah waktu mulai",
    },
  )

type FormValues = z.infer<typeof schema>

export function toPersidanganApiDate(value: string) {
  return new Date(`${value}T00:00:00+07:00`).toISOString()
}

function toFormValues(persidangan?: PersidanganResponse): FormValues {
  return {
    jenis: persidangan?.jenis ?? "",
    judul: persidangan?.judul ?? "",
    agenda: persidangan?.agenda ?? "",
    tanggal: getPersidanganDateInput(persidangan?.tanggal),
    waktu_mulai: persidangan?.waktu_mulai?.slice(0, 5) ?? "",
    waktu_berakhir: persidangan?.waktu_berakhir?.slice(0, 5) ?? "",
    tempat: persidangan?.tempat ?? "",
    id_pimpinan: persidangan?.id_pimpinan ?? "",
    status: persidangan?.status ?? "terjadwal",
    hasil: persidangan?.hasil ?? "",
  }
}

const requiredMark = (
  <span className="text-destructive" aria-hidden="true">
    *
  </span>
)

interface PersidanganFormProps {
  persidangan?: PersidanganResponse
  activeLeaders: { id: string; label: string }[]
  inactiveLeader?: { id: string; label: string }
  pending: boolean
  onSubmit: (
    body: PersidanganCreate,
    changed: Partial<Record<keyof FormValues, boolean>>,
  ) => void
}

export function PersidanganForm({
  persidangan,
  activeLeaders,
  inactiveLeader,
  pending,
  onSubmit,
}: PersidanganFormProps) {
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: toFormValues(persidangan),
  })
  const { dirtyFields } = form.formState

  function submit(values: FormValues) {
    const body: PersidanganCreate = {
      ...values,
      agenda: values.agenda || null,
      tanggal: toPersidanganApiDate(values.tanggal),
      waktu_mulai: `${values.waktu_mulai}:00`,
      waktu_berakhir: `${values.waktu_berakhir}:00`,
      hasil: values.hasil || null,
    }
    onSubmit(body, dirtyFields)
  }

  return (
    <Form {...form}>
      <form
        className="space-y-5"
        onSubmit={form.handleSubmit(submit)}
        noValidate
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            control={form.control}
            name="jenis"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Jenis Persidangan {requiredMark}</FormLabel>
                <FormControl>
                  <Input
                    {...field}
                    maxLength={255}
                    autoComplete="off"
                    className="min-h-11"
                    placeholder="Contoh: Sidang Pleno"
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="judul"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Judul Persidangan {requiredMark}</FormLabel>
                <FormControl>
                  <Input
                    {...field}
                    maxLength={255}
                    autoComplete="off"
                    className="min-h-11"
                    placeholder="Masukkan judul persidangan"
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
        </div>

        <FormField
          control={form.control}
          name="agenda"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Agenda</FormLabel>
              <FormControl>
                <Textarea
                  {...field}
                  className="min-h-24 resize-y"
                  placeholder="Tuliskan agenda persidangan"
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />

        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            control={form.control}
            name="tanggal"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Tanggal {requiredMark}</FormLabel>
                <FormControl>
                  <Input {...field} type="date" className="min-h-11" />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <div className="grid grid-cols-2 gap-3">
            <FormField
              control={form.control}
              name="waktu_mulai"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Mulai (WIB) {requiredMark}</FormLabel>
                  <FormControl>
                    <Input {...field} type="time" className="min-h-11" />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="waktu_berakhir"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Berakhir (WIB) {requiredMark}</FormLabel>
                  <FormControl>
                    <Input {...field} type="time" className="min-h-11" />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
          </div>
        </div>

        <FormField
          control={form.control}
          name="tempat"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Tempat {requiredMark}</FormLabel>
              <FormControl>
                <Input
                  {...field}
                  maxLength={255}
                  autoComplete="off"
                  className="min-h-11"
                  placeholder="Masukkan tempat persidangan"
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />

        <div className="grid gap-4 sm:grid-cols-2">
          <FormField
            control={form.control}
            name="id_pimpinan"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Pimpinan Sidang {requiredMark}</FormLabel>
                <Select value={field.value} onValueChange={field.onChange}>
                  <FormControl>
                    <SelectTrigger className="min-h-11">
                      <SelectValue placeholder="Pilih pimpinan sidang" />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    {inactiveLeader && (
                      <SelectItem value={inactiveLeader.id} disabled>
                        {inactiveLeader.label} (Tidak aktif)
                      </SelectItem>
                    )}
                    {activeLeaders.map((leader) => (
                      <SelectItem key={leader.id} value={leader.id}>
                        {leader.label}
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
                <FormLabel>Status {requiredMark}</FormLabel>
                <Select
                  value={field.value}
                  onValueChange={(value) =>
                    field.onChange(value as PersidanganStatus)
                  }
                >
                  <FormControl>
                    <SelectTrigger className="min-h-11">
                      <SelectValue />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    {persidanganStatuses.map((value) => (
                      <SelectItem key={value} value={value}>
                        {persidanganStatusLabels[value]}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
        </div>

        <FormField
          control={form.control}
          name="hasil"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Hasil Persidangan</FormLabel>
              <FormControl>
                <Textarea
                  {...field}
                  className="min-h-24 resize-y"
                  placeholder="Catat hasil persidangan"
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />

        <DialogFooter>
          <DialogClose asChild>
            <Button
              type="button"
              variant="outline"
              className="min-h-11"
              disabled={pending}
            >
              Batal
            </Button>
          </DialogClose>
          <LoadingButton
            type="submit"
            className="min-h-11 text-foreground dark:text-background"
            loading={pending}
          >
            Simpan
          </LoadingButton>
        </DialogFooter>
      </form>
    </Form>
  )
}
