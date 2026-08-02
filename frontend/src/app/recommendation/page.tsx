import type { Metadata } from "next"

import { PageHeader } from "@/components/page-header"
import { RecommendationForm } from "@/components/recommendation-form"
import { RecommendationHistory } from "@/components/recommendation-history"
import { getPublicConfig } from "@/lib/api"
import { fallbackConfig } from "@/lib/fallback-config"

export const metadata: Metadata = {
  title: "Tư vấn chuyên ngành",
}

export default async function RecommendationPage() {
  const config = await getPublicConfig().catch(() => fallbackConfig)

  return (
    <>
      <PageHeader
        description="Nhập điểm theo thang 100. Hệ thống xếp hạng bảy chuyên ngành và trình bày ba lựa chọn nổi bật nhất."
        eyebrow="Tư vấn có giải thích"
        title="Tìm ba chuyên ngành nên ưu tiên xem xét"
      />
      <RecommendationForm config={config} />
      <RecommendationHistory />
    </>
  )
}
