import { useMemo, useState } from "react"

import type {
  ManajemenRBACEnum,
  ManajemenRBACResponse,
  PermissionEnum,
  RoleResponse,
} from "@/client"
import { Badge } from "@/components/ui/badge"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip"
import { MANAJEMEN_MODULES, PERMISSION_LIST, sortPermissions } from "@/lib/rbac"
import { cn } from "@/lib/utils"
import { RbacRuleDialog } from "./RbacRuleDialog"

interface RbacMatrixProps {
  roles: RoleResponse[]
  rules: ManajemenRBACResponse[]
  canCreate: boolean
  canUpdate: boolean
}

interface SelectedCell {
  moduleKey: ManajemenRBACEnum
  roleId: number
  existingRule: ManajemenRBACResponse | null
}

const PERMISSION_BADGE_MAP: Record<PermissionEnum, string> = {
  CREATE:
    "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300",
  READ: "border-primary/30 bg-primary/10 text-primary",
  UPDATE:
    "border-amber-500/30 bg-amber-500/10 text-amber-700 dark:text-amber-300",
  DELETE: "border-destructive/30 bg-destructive/10 text-destructive",
}

export function RbacMatrix({
  roles,
  rules,
  canCreate,
  canUpdate,
}: RbacMatrixProps) {
  const [selectedCell, setSelectedCell] = useState<SelectedCell | null>(null)

  const ruleMap = useMemo(() => {
    const map = new Map<string, ManajemenRBACResponse>()
    for (const rule of rules) {
      map.set(`${rule.nama}:${rule.id_role}`, rule)
    }
    return map
  }, [rules])

  const handleCellClick = (
    moduleKey: ManajemenRBACEnum,
    roleId: number,
    existingRule: ManajemenRBACResponse | null,
  ) => {
    const allowed = existingRule ? canUpdate : canCreate
    if (!allowed) return
    setSelectedCell({ moduleKey, roleId, existingRule })
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted-foreground">
        <div className="flex flex-wrap items-center gap-3">
          <span className="font-medium text-foreground">Keterangan:</span>
          {PERMISSION_LIST.map((perm) => (
            <span key={perm.key} className="inline-flex items-center gap-1.5">
              <Badge
                variant="outline"
                className={cn(
                  "px-1.5 py-0 font-mono text-[11px]",
                  PERMISSION_BADGE_MAP[perm.key],
                )}
              >
                {perm.short}
              </Badge>
              <span>{perm.label}</span>
            </span>
          ))}
        </div>
        {(canCreate || canUpdate) && (
          <span>Klik sel pada matriks untuk mengubah hak akses</span>
        )}
      </div>

      <div className="overflow-x-auto rounded-lg border bg-card">
        <Table>
          <TableHeader className="bg-muted/40">
            <TableRow className="hover:bg-transparent">
              <TableHead className="sticky left-0 z-10 min-w-[230px] border-r bg-muted/80 backdrop-blur-xs">
                Modul Manajemen
              </TableHead>
              {roles.map((role) => (
                <TableHead
                  key={role.id}
                  className="min-w-[116px] text-center align-middle"
                >
                  <div className="flex flex-col items-center gap-0.5 py-1">
                    <span className="font-semibold text-foreground">
                      {role.nama}
                    </span>
                    {role.is_unique && (
                      <span className="text-[10px] font-normal text-muted-foreground">
                        Unik
                      </span>
                    )}
                  </div>
                </TableHead>
              ))}
            </TableRow>
          </TableHeader>
          <TableBody>
            {MANAJEMEN_MODULES.map((mod) => (
              <TableRow key={mod.key} className="hover:bg-muted/20">
                <TableCell className="sticky left-0 z-10 border-r bg-card align-top">
                  <div className="flex flex-col gap-0.5 py-0.5">
                    <span className="font-medium text-foreground">
                      {mod.label}
                    </span>
                    <span className="text-xs text-muted-foreground">
                      {mod.description}
                    </span>
                  </div>
                </TableCell>
                {roles.map((role) => {
                  const rule = ruleMap.get(`${mod.key}:${role.id}`) ?? null
                  const perms = sortPermissions(rule?.permission ?? [])
                  const isEditable = rule ? canUpdate : canCreate

                  return (
                    <TableCell key={role.id} className="p-1.5 text-center">
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <button
                            type="button"
                            disabled={!isEditable}
                            onClick={() =>
                              handleCellClick(mod.key, role.id, rule)
                            }
                            className={cn(
                              "flex min-h-10 w-full flex-wrap items-center justify-center gap-1 rounded-md px-2 py-1.5 transition-colors",
                              isEditable
                                ? "cursor-pointer hover:bg-accent"
                                : "cursor-default",
                            )}
                          >
                            {perms.length > 0 ? (
                              perms.map((perm) => {
                                const meta = PERMISSION_LIST.find(
                                  (p) => p.key === perm,
                                )
                                return (
                                  <Badge
                                    key={perm}
                                    variant="outline"
                                    className={cn(
                                      "px-1.5 py-0 font-mono text-[11px]",
                                      PERMISSION_BADGE_MAP[perm],
                                    )}
                                  >
                                    {meta?.short ?? perm[0]}
                                  </Badge>
                                )
                              })
                            ) : (
                              <span className="text-sm text-muted-foreground">
                                -
                              </span>
                            )}
                          </button>
                        </TooltipTrigger>
                        <TooltipContent>
                          <p className="font-medium">
                            {role.nama} · {mod.label}
                          </p>
                          <p className="text-xs opacity-85">
                            {perms.length > 0
                              ? perms.join(", ")
                              : "Tidak ada hak akses"}
                          </p>
                        </TooltipContent>
                      </Tooltip>
                    </TableCell>
                  )
                })}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      <RbacRuleDialog
        open={Boolean(selectedCell)}
        onOpenChange={(open) => {
          if (!open) setSelectedCell(null)
        }}
        roles={roles}
        existingRule={selectedCell?.existingRule}
        presetModule={selectedCell?.moduleKey}
        presetRoleId={selectedCell?.roleId}
      />
    </div>
  )
}
