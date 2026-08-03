"use client"

import {
  BarChart3,
  BookOpen,
  BrainCircuit,
  Database,
  Gauge,
  GraduationCap,
} from "lucide-react"
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { StatCard } from "@/components/stat-card"
import type { DashboardData } from "@/lib/types"
import { formatNumber, formatPercent } from "@/lib/utils"

const chartColors = [
  "var(--chart-1)",
  "var(--chart-2)",
  "var(--chart-3)",
  "var(--chart-4)",
  "var(--chart-5)",
  "#0891b2",
  "#65a30d",
]

export function DashboardView({ data }: { data: DashboardData }) {
  const accuracy = Number(data.metrics.accuracy || 0)
  const f1 = Number(data.metrics.f1_macro || 0)
  const cv = Number(data.metrics.cv_mean || 0)
  const cvStd = Number(data.metrics.cv_std || 0)

  return (
    <div className="space-y-8">
      <section aria-label="Chỉ số tổng quan" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard helper="sau khi pivot dữ liệu" icon={GraduationCap} label="Sinh viên" value={data.summary.total_students.toLocaleString("vi-VN")} />
        <StatCard helper="điểm môn học dạng dài" icon={Database} label="Bản ghi điểm" value={data.summary.total_records.toLocaleString("vi-VN")} />
        <StatCard helper="trên thang dữ liệu gốc" icon={BookOpen} label="GPA trung bình" value={formatNumber(data.summary.gpa_mean, 2)} />
        <StatCard helper={`Độ lệch ${formatNumber(data.summary.gpa_std, 2)}`} icon={Gauge} label="F1-macro" value={formatPercent(f1)} />
      </section>

      <Tabs defaultValue="model">
        <TabsList className="h-auto w-full justify-start overflow-x-auto overflow-y-hidden py-1" variant="line">
          <TabsTrigger className="min-h-11 px-4" value="model"><BrainCircuit />Đánh giá mô hình</TabsTrigger>
          <TabsTrigger className="min-h-11 px-4" value="data"><BarChart3 />Phân tích dữ liệu</TabsTrigger>
        </TabsList>

        <TabsContent className="space-y-6 pt-5" value="model">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ["Accuracy", accuracy, "Tỷ lệ dự đoán đúng"],
              ["F1-macro", f1, "Cân bằng giữa 7 nhãn"],
              ["CV F1-macro", cv, "Trung bình 5-fold"],
              ["CV Std", cvStd, "Độ dao động giữa fold"],
            ].map(([label, value, helper]) => (
              <Card key={String(label)}>
                <CardContent className="p-5">
                  <p className="text-sm text-muted-foreground">{label}</p>
                  <p className="mt-2 font-heading text-3xl font-bold tabular-nums">{formatPercent(Number(value), label === "CV Std" ? 2 : 1)}</p>
                  <Progress className="mt-4" value={Math.min(Number(value) * 100, 100)} />
                  <p className="mt-2 text-xs text-muted-foreground">{helper}</p>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Tầm quan trọng đặc trưng</CardTitle></CardHeader>
              <CardContent>
                <div aria-label="Biểu đồ tầm quan trọng của 14 môn học" className="h-[480px]">
                  <ResponsiveContainer height="100%" width="100%">
                    <BarChart data={data.feature_importance} layout="vertical" margin={{ right: 24 }}>
                      <CartesianGrid horizontal={false} stroke="var(--border)" />
                      <XAxis tickFormatter={(value) => `${Math.round(value * 100)}%`} type="number" />
                      <YAxis dataKey="course_vi" hide type="category" />
                      <Tooltip formatter={(value) => formatPercent(Number(value), 2)} labelFormatter={(_, payload) => payload?.[0]?.payload?.course_vi || ""} />
                      <Bar dataKey="importance" fill="var(--chart-1)" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader><TableRow><TableHead>Môn học</TableHead><TableHead className="text-right">Importance</TableHead></TableRow></TableHeader>
                    <TableBody>{data.feature_importance.map((item) => <TableRow key={item.course}><TableCell>{item.course_vi}</TableCell><TableCell className="text-right font-medium">{formatPercent(item.importance, 2)}</TableCell></TableRow>)}</TableBody>
                  </Table>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Ma trận nhầm lẫn</CardTitle></CardHeader>
              <CardContent>
                {data.confusion.length ? (
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[620px] border-separate border-spacing-1 text-center text-sm">
                      <caption className="mb-4 text-left text-sm text-muted-foreground">Hàng là nhãn thật, cột là nhãn dự đoán.</caption>
                      <thead><tr><th className="p-2 text-left">Thực tế \ Dự đoán</th>{data.major_labels.map((label, index) => <th className="max-w-20 p-2 text-xs font-medium" key={label} title={label}>N{index + 1}</th>)}</tr></thead>
                      <tbody>{data.confusion.map((row, rowIndex) => {
                        const max = Math.max(...row, 1)
                        return <tr key={data.major_labels[rowIndex]}><th className="max-w-40 p-2 text-left text-xs font-medium">N{rowIndex + 1}: {data.major_labels[rowIndex]}</th>{row.map((value, colIndex) => <td className="size-12 rounded-lg border font-semibold tabular-nums" key={`${rowIndex}-${colIndex}`} style={{ backgroundColor: `color-mix(in srgb, var(--primary) ${Math.round((value / max) * 70)}%, var(--card))` }}>{value}</td>)}</tr>
                      })}</tbody>
                    </table>
                  </div>
                ) : <p className="text-muted-foreground">Model chưa lưu ma trận nhầm lẫn.</p>}

                <div className="mt-6 rounded-xl border bg-muted/35 p-5">
                  <h3 className="font-heading text-xl font-bold">Cấu hình Random Forest</h3>
                  <dl className="mt-4 grid gap-3 sm:grid-cols-2">
                    {Object.entries(data.best_params).map(([key, value]) => (
                      <div key={key}><dt className="text-xs text-muted-foreground">{key}</dt><dd className="font-medium">{String(value)}</dd></div>
                    ))}
                  </dl>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent className="space-y-6 pt-5" value="data">
          <div className="grid gap-6 xl:grid-cols-2">
            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Phân bố chuyên ngành</CardTitle></CardHeader>
              <CardContent>
                <div aria-label="Biểu đồ số sinh viên theo chuyên ngành" className="h-[380px]">
                  <ResponsiveContainer height="100%" width="100%">
                    <BarChart data={data.major_distribution} margin={{ left: 4, right: 4 }}>
                      <CartesianGrid vertical={false} stroke="var(--border)" />
                      <XAxis dataKey="major_vi" hide />
                      <YAxis allowDecimals={false} />
                      <Tooltip labelFormatter={(_, payload) => payload?.[0]?.payload?.major_vi || ""} />
                      <Bar dataKey="count" name="Số sinh viên" radius={[7, 7, 0, 0]}>
                        {data.major_distribution.map((item, index) => <Cell fill={chartColors[index % chartColors.length]} key={item.major} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <Table><TableHeader><TableRow><TableHead>Chuyên ngành</TableHead><TableHead className="text-right">Sinh viên</TableHead></TableRow></TableHeader><TableBody>{data.major_distribution.map((item) => <TableRow key={item.major}><TableCell>{item.major_vi}</TableCell><TableCell className="text-right font-medium">{item.count}</TableCell></TableRow>)}</TableBody></Table>
              </CardContent>
            </Card>

            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Điểm trung bình theo môn</CardTitle></CardHeader>
              <CardContent className="max-h-[650px] overflow-auto">
                <Table><TableHeader><TableRow><TableHead>Môn học</TableHead><TableHead className="text-right">Điểm TB</TableHead></TableRow></TableHeader><TableBody>{data.course_averages.map((item) => <TableRow key={item.course}><TableCell>{item.course_vi}</TableCell><TableCell className="text-right font-medium tabular-nums">{formatNumber(item.average, 2)}</TableCell></TableRow>)}</TableBody></Table>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
