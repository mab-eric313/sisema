import { Skeleton } from "@/components/ui/skeleton"

export function PendingPersidangan() {
  return (
    <div className="grid gap-4" role="status">
      <span className="sr-only">Memuat persidangan</span>
      <Skeleton className="h-11 w-full max-w-xl motion-reduce:animate-none" />
      <Skeleton className="h-52 w-full motion-reduce:animate-none" />
    </div>
  )
}
