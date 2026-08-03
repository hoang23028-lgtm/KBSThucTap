import {
  ArrowRight,
  BarChart3,
  BookOpenCheck,
  BrainCircuit,
  Database,
  Layers3,
  Scale,
  ShieldCheck,
} from "lucide-react"
import Link from "next/link"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

const steps = [
  {
    title: "Nhập bảng điểm",
    description: "Cung cấp điểm 14 môn học được mô hình sử dụng.",
    icon: BookOpenCheck,
  },
  {
    title: "Đối chiếu hai nguồn",
    description: "Random Forest xếp hạng, hệ chuyên gia kiểm tra bằng chứng.",
    icon: BrainCircuit,
  },
  {
    title: "Nhận danh sách Top-3",
    description: "So sánh lựa chọn cùng giải thích và luật đã kích hoạt.",
    icon: Layers3,
  },
]

export default function HomePage() {
  return (
    <div className="space-y-20 pb-8">
      <section className="grid items-center gap-10 py-6 lg:grid-cols-[1.15fr_0.85fr] lg:py-12">
        <div>
          <Badge className="mb-5" variant="secondary">
            Hệ hỗ trợ quyết định trong giáo dục
          </Badge>
          <h1 className="max-w-4xl text-balance font-heading text-5xl font-bold leading-[0.98] tracking-tight sm:text-6xl lg:text-7xl">
            Chọn chuyên ngành dựa trên dữ liệu,
            <span className="text-primary"> không dựa vào cảm tính.</span>
          </h1>
          <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground sm:text-xl">
            Hệ thống kết hợp Random Forest và luật chuyên gia để tạo danh sách ba chuyên ngành cần ưu tiên trao đổi với cố vấn học tập.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Button
              className="h-12 cursor-pointer px-6 text-base shadow-md shadow-primary/20"
              render={<Link href="/recommendation" />}
              size="lg"
            >
              Bắt đầu tư vấn
              <ArrowRight aria-hidden="true" />
            </Button>
            <Button
              className="h-12 cursor-pointer px-6 text-base"
              render={<Link href="/dashboard" />}
              size="lg"
              variant="outline"
            >
              <BarChart3 aria-hidden="true" />
              Xem chất lượng mô hình
            </Button>
          </div>
          <div className="mt-8 flex flex-wrap gap-x-6 gap-y-3 text-sm text-muted-foreground">
            <span className="flex items-center gap-2"><ShieldCheck className="size-4 text-primary" /> Có giải thích kết quả</span>
            <span className="flex items-center gap-2"><Scale className="size-4 text-primary" /> Luật tự tắt khi bằng chứng yếu</span>
            <span className="flex items-center gap-2"><Database className="size-4 text-primary" /> Lưu dữ liệu có sự đồng ý</span>
          </div>
        </div>

        <Card className="overflow-hidden border-primary/25 bg-card/95 shadow-xl shadow-primary/10">
          <CardHeader className="border-b bg-primary/5">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-primary">Minh họa kết quả</p>
                <CardTitle className="mt-1 font-heading text-2xl">Top-3 chuyên ngành</CardTitle>
              </div>
              <span className="grid size-11 place-items-center rounded-xl bg-primary text-primary-foreground">
                <BrainCircuit aria-hidden="true" className="size-5" />
              </span>
            </div>
          </CardHeader>
          <CardContent className="space-y-4 p-5 sm:p-6">
            {[
              ["01", "Khoa học Dữ liệu", "32,4%", "32.4%"],
              ["02", "Hệ thống Thông minh", "27,8%", "27.8%"],
              ["03", "Kỹ thuật Phần mềm", "18,6%", "18.6%"],
            ].map(([rank, major, score, barWidth], index) => (
              <div className="flex items-center gap-4 rounded-xl border bg-background/70 p-4" key={rank}>
                <span className={index === 0 ? "font-heading text-3xl font-bold text-primary" : "font-heading text-2xl font-bold text-muted-foreground"}>{rank}</span>
                <div className="min-w-0 flex-1">
                  <p className="truncate font-semibold">{major}</p>
                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-muted">
                    <div className="h-full rounded-full bg-primary" style={{ width: barWidth }} />
                  </div>
                </div>
                <span className="font-semibold tabular-nums">{score}</span>
              </div>
            ))}
            <p className="text-sm leading-relaxed text-muted-foreground">
              Điểm xếp hạng dùng để so sánh tương đối, không phải xác suất chắc chắn về sự phù hợp nghề nghiệp.
            </p>
          </CardContent>
        </Card>
      </section>

      <section aria-labelledby="process-title">
        <div className="max-w-2xl">
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-primary">Quy trình minh bạch</p>
          <h2 className="mt-3 font-heading text-4xl font-bold" id="process-title">Ba bước để có một danh sách đáng xem xét</h2>
        </div>
        <div className="mt-8 grid gap-5 md:grid-cols-3">
          {steps.map((step, index) => {
            const Icon = step.icon
            return (
              <Card className="group border-border/80 bg-card/90 transition-[transform,box-shadow] duration-200 hover:-translate-y-1 hover:shadow-lg motion-reduce:transform-none" key={step.title}>
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <span className="grid size-12 place-items-center rounded-xl bg-primary/10 text-primary"><Icon aria-hidden="true" /></span>
                    <span className="font-heading text-3xl font-bold text-border">0{index + 1}</span>
                  </div>
                  <h3 className="mt-6 font-heading text-2xl font-bold">{step.title}</h3>
                  <p className="mt-2 leading-relaxed text-muted-foreground">{step.description}</p>
                </CardContent>
              </Card>
            )
          })}
        </div>
      </section>

      <section className="grid gap-5 sm:grid-cols-3">
        {[
          ["14", "môn học đầu vào"],
          ["7", "chuyên ngành công nghệ"],
          ["Top-3", "kết quả để so sánh"],
        ].map(([value, label]) => (
          <div className="rounded-2xl border bg-card/70 p-6 text-center" key={label}>
            <p className="font-heading text-4xl font-bold text-primary">{value}</p>
            <p className="mt-1 text-muted-foreground">{label}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
