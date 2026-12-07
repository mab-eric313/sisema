import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { useEffect } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import {
  type ManajemenRBACCreate,
  type ManajemenRBACEnum,
  type ManajemenRBACResponse,
  type ManajemenRBACUpdate,
  ManajemenRbacService,
  type PermissionEnum,
  type RoleResponse,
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
import useCustomToast from "@/hooks/useCustomToast"
import { MANAJEMEN_MODULES, PERMISSION_LIST } from "@/lib/rbac"
import { handleError } from "@/utils"

const permissionEnumSchema = z.enum(["CREATE", "READ", "UPDATE", "DELETE"])
const moduleEnumSchema = z.enum([
  "AKUN",
  "PROGRAM_KERJA",
  "REPOSITORI_DOKUMEN",
  "KEUANGAN",
  "EVALUASI",
  "PENGAWASAN",
  "ASPIRASI",
  "PERSIDANGAN",
])

const formSchema = z.object({
  nama: moduleEnumSchema,
  id_role: z.string().min(1, { message: "Role wajib dipilih" }),
  permission: z.array(permissionEnumSchema),
})

type FormData = z.infer<typeof formSchema>

interface RbacRuleDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  roles: RoleResponse[]
  existingRule?: ManajemenRBACResponse | null
  presetModule?: ManajemenRBACEnum
  presetRoleId?: number
}

export const RbacRuleDialog = ({
  open,
  onOpenChange,
  roles,
  existingRule,
  presetModule,
  presetRoleId,
}: RbacRuleDialogProps) => {
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()
  const isEditMode = Boolean(existingRule)
  const isTargetLocked =
    isEditMode || (Boolean(presetModule) && presetRoleId !== undefined)

  const form = useForm<FormData>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      nama: (existingRule?.nama as ManajemenRBACEnum) ?? presetModule ?? "AKUN",
      id_role: existingRule
        ? String(existingRule.id_role)
        : presetRoleId !== undefined
          ? String(presetRoleId)
          : roles[0]
            ? String(roles[0].id)
            : "",
      permission: existingRule?.permission ?? [],
    },
  })

  useEffect(() => {
    if (!open) return
    form.reset({
      nama: (existingRule?.nama as ManajemenRBACEnum) ?? presetModule ?? "AKUN",
      id_role: existingRule
        ? String(existingRule.id_role)
        : presetRoleId !== undefined
          ? String(presetRoleId)
          : roles[0]
            ? String(roles[0].id)
            : "",
      permission: existingRule?.permission ?? [],
    })
  }, [open, existingRule, presetModule, presetRoleId, roles, form])

  const createMutation = useMutation({
    mutationFn: (data: ManajemenRBACCreate) =>
      ManajemenRbacService.createManajemenRbac({ body: data }),
    onSuccess: () => {
      showSuccessToast("Aturan RBAC berhasil ditambahkan")
      onOpenChange(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["manajemen-rbacs"] })
      queryClient.invalidateQueries({ queryKey: ["my-manajemen-rbacs"] })
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: number; body: ManajemenRBACUpdate }) =>
      ManajemenRbacService.updateManajemenRbac({ path: { id }, body }),
    onSuccess: () => {
      showSuccessToast("Aturan RBAC berhasil diperbarui")
      onOpenChange(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["manajemen-rbacs"] })
      queryClient.invalidateQueries({ queryKey: ["my-manajemen-rbacs"] })
    },
  })

  const isPending = createMutation.isPending || updateMutation.isPending

  const onSubmit = (data: FormData) => {
    if (existingRule) {
      updateMutation.mutate({
        id: existingRule.id,
        body: {
          nama: data.nama,
          id_role: Number(data.id_role),
          permission: data.permission,
        },
      })
      return
    }

    createMutation.mutate({
      nama: data.nama,
      id_role: Number(data.id_role),
      permission: data.permission,
    })
  }

  const togglePermission = (
    current: PermissionEnum[],
    perm: PermissionEnum,
    checked: boolean,
  ): PermissionEnum[] => {
    if (checked) {
      return current.includes(perm) ? current : [...current, perm]
    }
    return current.filter((item) => item !== perm)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>
            {isEditMode ? "Edit Hak Akses RBAC" : "Atur Hak Akses RBAC"}
          </DialogTitle>
          <DialogDescription>
            Tentukan modul manajemen, role, dan izin aksi CRUD yang diberikan.
          </DialogDescription>
        </DialogHeader>

        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)}>
            <div className="grid gap-4 py-4">
              <FormField
                control={form.control}
                name="nama"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Modul Manajemen{" "}
                      <span className="text-destructive">*</span>
                    </FormLabel>
                    <Select
                      onValueChange={field.onChange}
                      value={field.value}
                      disabled={isTargetLocked}
                    >
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih modul manajemen" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {MANAJEMEN_MODULES.map((mod) => (
                          <SelectItem key={mod.key} value={mod.key}>
                            {mod.label}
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
                name="id_role"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Role <span className="text-destructive">*</span>
                    </FormLabel>
                    <Select
                      onValueChange={field.onChange}
                      value={field.value}
                      disabled={isTargetLocked}
                    >
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Pilih role" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {roles.map((role) => (
                          <SelectItem key={role.id} value={String(role.id)}>
                            {role.nama}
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
                name="permission"
                render={({ field }) => (
                  <FormItem>
                    <div className="flex items-center justify-between">
                      <FormLabel>Hak Akses (CRUD)</FormLabel>
                      <div className="flex items-center gap-2">
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2 text-xs"
                          onClick={() =>
                            field.onChange([
                              "CREATE",
                              "READ",
                              "UPDATE",
                              "DELETE",
                            ])
                          }
                        >
                          Pilih Semua
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2 text-xs"
                          onClick={() => field.onChange([])}
                        >
                          Kosongkan
                        </Button>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2.5 pt-1">
                      {PERMISSION_LIST.map((perm) => {
                        const checked = field.value.includes(perm.key)
                        const checkboxId = `rbac-perm-${perm.key}`
                        return (
                          <label
                            key={perm.key}
                            htmlFor={checkboxId}
                            className="flex cursor-pointer items-center gap-2.5 rounded-md border p-2.5 text-sm hover:bg-muted/50"
                          >
                            <Checkbox
                              id={checkboxId}
                              checked={checked}
                              onCheckedChange={(val) =>
                                field.onChange(
                                  togglePermission(
                                    field.value,
                                    perm.key,
                                    Boolean(val),
                                  ),
                                )
                              }
                            />
                            <span>{perm.label}</span>
                          </label>
                        )
                      })}
                    </div>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <DialogFooter>
              <DialogClose asChild>
                <Button variant="outline" disabled={isPending}>
                  Batal
                </Button>
              </DialogClose>
              <LoadingButton type="submit" loading={isPending}>
                Simpan
              </LoadingButton>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  )
}
