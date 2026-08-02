import { Skeleton } from "@/components/ui/skeleton"

export default function DashboardLoading() {
  return <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4" aria-label="Đang tải dashboard">{Array.from({ length: 8 }).map((_, index) => <Skeleton className="h-36" key={index} />)}</div>
}
