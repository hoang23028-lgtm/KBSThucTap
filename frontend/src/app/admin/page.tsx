import type { Metadata } from "next"

import { PageHeader } from "@/components/page-header"
import { RulesManager } from "@/components/rules-manager"

export const metadata: Metadata = {
  title: "Quản trị luật",
}

export default function AdminPage() {
  return (
    <>
      <PageHeader
        description="Theo dõi chất lượng, trạng thái và điều kiện của tập luật. Luật sửa đổi phải được kiểm định lại trước khi bật."
        eyebrow="Expert System Governance"
        title="Quản trị hệ luật chuyên gia"
      />
      <RulesManager />
    </>
  )
}
