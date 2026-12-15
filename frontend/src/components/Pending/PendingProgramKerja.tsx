import { Skeleton } from "@/components/ui/skeleton"

export function PendingProgramKerja() {
  return (
    <div className="grid gap-4" role="status">
      <span className="sr-only">Memuat program kerja</span>
      <Skeleton className="h-11 w-full max-w-xl motion-reduce:animate-none" />
      <Skeleton className="h-52 w-full motion-reduce:animate-none" />
    </div>
  )
}
