import type { ManajemenRBACEnum, PermissionEnum } from "@/client"

export interface ManajemenModuleMeta {
  key: ManajemenRBACEnum
  label: string
  description: string
}

export const MANAJEMEN_MODULES: ManajemenModuleMeta[] = [
  {
    key: "AKUN",
    label: "M. Akun & RBAC",
    description: "Pengelolaan pengguna, role, dan hak akses sistem",
  },
  {
    key: "PROGRAM_KERJA",
    label: "M. Program Kerja",
    description: "Perencanaan, pelaksanaan, dan persetujuan program kerja",
  },
  {
    key: "REPOSITORI_DOKUMEN",
    label: "M. Repositori Dokumen",
    description: "Arsip dokumen organisasi dan riwayat versi",
  },
  {
    key: "KEUANGAN",
    label: "M. Keuangan & Anggaran",
    description: "Pengelolaan anggaran, pencairan, dan laporan keuangan",
  },
  {
    key: "EVALUASI",
    label: "M. Evaluasi Internal",
    description: "Evaluasi kinerja dan laporan internal organisasi",
  },
  {
    key: "PENGAWASAN",
    label: "M. Pengawasan (BEM/UKM)",
    description: "Pengawasan kegiatan dan kepatuhan BEM serta UKM",
  },
  {
    key: "ASPIRASI",
    label: "M. Aspirasi (Advokasi)",
    description: "Penghimpunan aspirasi mahasiswa dan tindak lanjut advokasi",
  },
  {
    key: "PERSIDANGAN",
    label: "M. Persidangan (Perkara)",
    description: "Agenda persidangan, berkas perkara, dan putusan",
  },
]

export const PERMISSION_LIST: {
  key: PermissionEnum
  short: string
  label: string
}[] = [
  { key: "CREATE", short: "C", label: "Tambah (Create)" },
  { key: "READ", short: "R", label: "Lihat (Read)" },
  { key: "UPDATE", short: "U", label: "Ubah (Update)" },
  { key: "DELETE", short: "D", label: "Hapus (Delete)" },
]

export function getModuleMeta(key: string): ManajemenModuleMeta {
  return (
    MANAJEMEN_MODULES.find((mod) => mod.key === key) ?? {
      key: key as ManajemenRBACEnum,
      label: key,
      description: "",
    }
  )
}

export function sortPermissions(
  permissions: PermissionEnum[] = [],
): PermissionEnum[] {
  const order: PermissionEnum[] = ["CREATE", "READ", "UPDATE", "DELETE"]
  return order.filter((perm) => permissions.includes(perm))
}
