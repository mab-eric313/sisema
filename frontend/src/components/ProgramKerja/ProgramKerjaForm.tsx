import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
import { z } from "zod"
import type { ProgramKerjaCreate, ProgramKerjaResponse } from "@/client"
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
  type ProgramKerjaFormOptions,
  type ProgramKerjaOption,
  programKerjaStatuses,
  statusOptions,
} from "./programKerja"

const dateTime = z
  .string()
  .refine((value) => Number.isFinite(Date.parse(value)), {
    message: "Masukkan tanggal dan waktu yang valid",
  })

const schema = z
  .object({
    nama: z
      .string()
      .trim()
      .min(1, "Nama program kerja wajib diisi")
      .max(255, "Nama maksimal 255 karakter"),
    id_unit: z.string().min(1, "Pilih unit"),
    id_periode_kepengurusan: z.string().min(1, "Pilih periode kepengurusan"),
    deskripsi: z.string().trim(),
    tujuan: z.string().trim().min(1, "Tujuan wajib diisi"),
    tanggal_mulai: dateTime,
    tanggal_berakhir: dateTime,
    status: z.enum(programKerjaStatuses),
    indikator_keberhasilan: z.string().trim(),
  })
  .refine(
    ({ tanggal_mulai, tanggal_berakhir }) =>
      !Number.isFinite(Date.parse(tanggal_mulai)) ||
      !Number.isFinite(Date.parse(tanggal_berakhir)) ||
      Date.parse(tanggal_berakhir) > Date.parse(tanggal_mulai),
    {
      path: ["tanggal_berakhir"],
      message: "Tanggal berakhir harus setelah tanggal mulai",
    },
  )

type FormValues = z.infer<typeof schema>

function toLocalInput(value?: string) {
  if (!value) return ""
  const date = new Date(value)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60_000)
    .toISOString()
    .slice(0, 23)
}

function toApiDate(value: string, previous?: string) {
  if (previous && Date.parse(value) === Date.parse(toLocalInput(previous))) {
    return previous
  }
  return new Date(value).toISOString()
}

const requiredMark = (
  <span className="text-destructive" aria-hidden="true">
    *
  </span>
)

interface ProgramKerjaFormProps {
  options: ProgramKerjaFormOptions
  program?: ProgramKerjaResponse
  pending: boolean
  onSubmit: (
    body: ProgramKerjaCreate,
    changed: Partial<Record<keyof FormValues, boolean>>,
  ) => void
}

export function ProgramKerjaForm({
  options,
  program,
  pending,
  onSubmit,
}: ProgramKerjaFormProps) {
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      nama: program?.nama ?? "",
      id_unit: program ? String(program.id_unit) : "",
      id_periode_kepengurusan: program?.id_periode_kepengurusan
        ? String(program.id_periode_kepengurusan)
        : "",
      deskripsi: program?.deskripsi ?? "",
      tujuan: program?.tujuan ?? "",
      tanggal_mulai: toLocalInput(
        program ? program.tanggal_mulai : new Date().toISOString(),
      ),
      tanggal_berakhir: toLocalInput(program?.tanggal_berakhir),
      status: program?.status ?? "rencana",
      indikator_keberhasilan: program?.indikator_keberhasilan ?? "",
    },
  })
  const { dirtyFields } = form.formState

  function selectField(
    name: "id_unit" | "id_periode_kepengurusan" | "status",
    label: string,
    choices: ProgramKerjaOption[],
    placeholder: string,
  ) {
    return (
      <FormField
        control={form.control}
        name={name}
        render={({ field }) => (
          <FormItem className="min-w-0">
            <FormLabel>
              {label} {requiredMark}
            </FormLabel>
            <Select
              value={field.value}
              onValueChange={field.onChange}
              disabled={pending}
            >
              <FormControl>
                <SelectTrigger
                  ref={field.ref}
                  onBlur={field.onBlur}
                  aria-required="true"
                  className="min-h-11 w-full cursor-pointer"
                >
                  <SelectValue placeholder={placeholder} />
                </SelectTrigger>
              </FormControl>
              <SelectContent>
                {choices.map((option) => (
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
    )
  }

  const missingOptions = !options.units.length || !options.periods.length

  return (
    <Form {...form}>
      <form
        noValidate
        className="grid gap-4"
        onSubmit={form.handleSubmit((values) => {
          if (missingOptions || pending) return
          onSubmit(
            {
              ...values,
              id_unit: Number(values.id_unit),
              id_periode_kepengurusan: Number(values.id_periode_kepengurusan),
              tanggal_mulai: toApiDate(
                values.tanggal_mulai,
                program?.tanggal_mulai,
              ),
              tanggal_berakhir: toApiDate(
                values.tanggal_berakhir,
                program?.tanggal_berakhir,
              ),
            },
            dirtyFields,
          )
        })}
      >
        <fieldset disabled={pending} className="grid min-w-0 gap-4">
          <FormField
            control={form.control}
            name="nama"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Nama Program Kerja {requiredMark}</FormLabel>
                <FormControl>
                  <Input {...field} required maxLength={255} className="h-11" />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <div className="grid gap-4 md:grid-cols-2">
            {selectField("id_unit", "Unit", options.units, "Pilih unit")}
            {selectField(
              "id_periode_kepengurusan",
              "Periode Kepengurusan",
              options.periods,
              "Pilih periode",
            )}
          </div>
          {missingOptions && (
            <p className="text-sm text-muted-foreground">
              Pilihan unit atau periode belum tersedia. Hubungi pengelola data
              untuk melengkapinya.
            </p>
          )}
          <div className="grid gap-4 md:grid-cols-2">
            {(
              [
                ["tanggal_mulai", "Tanggal Mulai"],
                ["tanggal_berakhir", "Tanggal Berakhir"],
              ] as const
            ).map(([name, label]) => (
              <FormField
                key={name}
                control={form.control}
                name={name}
                render={({ field }) => (
                  <FormItem className="min-w-0">
                    <FormLabel>
                      {label} {requiredMark}
                    </FormLabel>
                    <FormControl>
                      <Input
                        {...field}
                        type="datetime-local"
                        step="0.001"
                        required
                        className="h-11 min-w-0"
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            ))}
          </div>
          {selectField("status", "Status", statusOptions, "Pilih status")}
          {(
            [
              ["deskripsi", "Deskripsi", false],
              ["tujuan", "Tujuan", true],
              ["indikator_keberhasilan", "Indikator Keberhasilan", false],
            ] as const
          ).map(([name, label, required]) => (
            <FormField
              key={name}
              control={form.control}
              name={name}
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    {label} {required && requiredMark}
                  </FormLabel>
                  <FormControl>
                    <Textarea {...field} required={required} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
          ))}
        </fieldset>
        <DialogFooter>
          <DialogClose asChild>
            <Button
              type="button"
              variant="outline"
              className="h-11"
              disabled={pending}
            >
              Batal
            </Button>
          </DialogClose>
          <LoadingButton
            type="submit"
            loading={pending}
            disabled={missingOptions}
            className="h-11 text-foreground dark:text-background"
          >
            Simpan
          </LoadingButton>
        </DialogFooter>
      </form>
    </Form>
  )
}
