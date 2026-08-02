import type { Metadata } from "next"

import { DashboardView } from "@/components/dashboard-view"
import { PageHeader } from "@/components/page-header"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { getDashboard } from "@/lib/api"

export const metadata: Metadata = {
  title: "Dashboard mô hình",
}

export default async function DashboardPage() {
  const data = await getDashboard().catch(() => null)

  return (
    <>
      <PageHeader
        description="Theo dõi dữ liệu huấn luyện, độ đo Random Forest và các đặc trưng ảnh hưởng đến xếp hạng."
        eyebrow="Model & Data Monitoring"
        title="Dashboard đánh giá mô hình"
      />
      {data ? (
        <DashboardView data={data} />
      ) : (
        <Alert variant="destructive">
          <AlertTitle>Không kết nối được backend</AlertTitle>
          <AlertDescription>Khởi động FastAPI hoặc kiểm tra biến NEXT_PUBLIC_API_URL rồi tải lại trang.</AlertDescription>
        </Alert>
      )}
    </>
  )
}
