import { Skeleton } from "@/components/ui/skeleton"

export default function RecommendationLoading() {
  return (
    <div className="space-y-8" aria-label="Đang tải trang tư vấn">
      <Skeleton className="h-12 w-3/4" />
      <Skeleton className="h-6 w-1/2" />
      <div className="grid gap-5 md:grid-cols-2">
        {Array.from({ length: 8 }).map((_, index) => <Skeleton className="h-24" key={index} />)}
      </div>
    </div>
  )
}
