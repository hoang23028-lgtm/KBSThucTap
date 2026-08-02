"use client"

import {
  BarChart3,
  BookOpenCheck,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  History,
  LoaderCircle,
  Scale,
  Sparkles,
} from "lucide-react"
import { useMemo, useState } from "react"
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"
import { toast } from "sonner"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { Slider } from "@/components/ui/slider"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { createRecommendation } from "@/lib/api"
import type {
  PublicConfig,
  RecommendationResponse,
} from "@/lib/types"
import { formatNumber, formatPercent } from "@/lib/utils"

export function RecommendationForm({ config }: { config: PublicConfig }) {
  const initialScores = useMemo(
    () => Object.fromEntries(config.courses.map((course) => [course.key, course.default])),
    [config.courses],
  )
  const [scores, setScores] = useState<Record<string, number>>(initialScores)
  const [studentId, setStudentId] = useState("")
  const [saveHistory, setSaveHistory] = useState(false)
  const [response, setResponse] = useState<RecommendationResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  function setScore(course: string, rawValue: number) {
    const value = Number.isFinite(rawValue) ? Math.max(0, Math.min(100, rawValue)) : 0
    setScores((current) => ({ ...current, [course]: value }))
  }

  function resetScores() {
    setScores(initialScores)
    setResponse(null)
    setError("")
  }

  async function submit() {
    setLoading(true)
    setError("")
    try {
      const data = await createRecommendation({
        scores,
        student_id: studentId,
        save_history: saveHistory,
      })
      setResponse(data)
      if (saveHistory) {
        window.dispatchEvent(new Event("recommendation-history-updated"))
      }
      toast.success("Đã hoàn tất xếp hạng Top-3 chuyên ngành.")
      window.setTimeout(() => {
        document.getElementById("recommendation-result")?.focus()
      }, 50)
    } catch (requestError) {
      const message = requestError instanceof Error ? requestError.message : "Không thể kết nối backend."
      setError(`${message} Kiểm tra backend FastAPI rồi thử lại.`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid gap-8 xl:grid-cols-[minmax(0,1fr)_22rem]">
      <div className="min-w-0 space-y-8">
        <Card className="border-border/80 bg-card/95 shadow-sm">
          <CardHeader className="border-b bg-primary/5">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-sm font-semibold text-primary">Bước 1 · Bảng điểm</p>
                <CardTitle className="mt-1 font-heading text-3xl">Điểm 14 môn học</CardTitle>
              </div>
              <Button className="h-11 cursor-pointer" onClick={resetScores} variant="outline">
                Đặt lại điểm
              </Button>
            </div>
          </CardHeader>
          <CardContent className="grid gap-x-8 gap-y-6 p-5 sm:p-6 md:grid-cols-2">
            {config.courses.map((course) => (
              <div className="space-y-3" key={course.key}>
                <div className="flex items-center justify-between gap-4">
                  <Label className="text-base font-semibold" htmlFor={`score-${course.key}`}>
                    {course.label}
                  </Label>
                  <Input
                    aria-label={`Điểm môn ${course.label}`}
                    className="h-11 w-20 text-center font-semibold tabular-nums"
                    id={`score-${course.key}`}
                    inputMode="decimal"
                    max={course.max}
                    min={course.min}
                    onBlur={(event) => setScore(course.key, Number(event.target.value))}
                    onChange={(event) => setScore(course.key, Number(event.target.value))}
                    step={course.step}
                    type="number"
                    value={scores[course.key]}
                  />
                </div>
                <Slider
                  aria-label={`Điều chỉnh điểm môn ${course.label}`}
                  className="py-2"
                  max={course.max}
                  min={course.min}
                  onValueChange={(value) =>
                    setScore(course.key, typeof value === "number" ? value : value[0])
                  }
                  step={course.step}
                  value={[scores[course.key]]}
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>0</span>
                  <span>100</span>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        {error && (
          <Alert role="alert" variant="destructive">
            <AlertTitle>Không thể tạo kết quả</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {response && <RecommendationResultView response={response} />}
      </div>

      <aside className="min-w-0 space-y-5 xl:sticky xl:top-24 xl:self-start">
        <Card className="border-primary/25 bg-card/95 shadow-lg shadow-primary/5">
          <CardHeader>
            <p className="text-sm font-semibold text-primary">Bước 2 · Phân tích</p>
            <CardTitle className="font-heading text-2xl">Thông tin phiên tư vấn</CardTitle>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <Label htmlFor="student-id">Mã sinh viên</Label>
              <Input
                className="h-11"
                id="student-id"
                maxLength={100}
                onChange={(event) => setStudentId(event.target.value)}
                placeholder="Ví dụ: SV2026001"
                value={studentId}
              />
              <p className="text-sm text-muted-foreground">Không bắt buộc nếu không lưu lịch sử.</p>
            </div>

            <div className="flex items-start gap-3 rounded-xl border bg-muted/45 p-4">
              <Checkbox
                checked={saveHistory}
                className="mt-1 size-5"
                id="save-history"
                onCheckedChange={setSaveHistory}
              />
              <div>
                <Label className="cursor-pointer" htmlFor="save-history">Lưu lịch sử gợi ý</Label>
                <p className="mt-1 text-sm leading-relaxed text-muted-foreground">
                  Chỉ bật khi sinh viên đồng ý lưu điểm và kết quả vào Supabase.
                </p>
              </div>
            </div>

            <div className="rounded-xl border border-primary/20 bg-primary/5 p-4 text-sm">
              <div className="flex items-center justify-between gap-3">
                <span>Random Forest</span>
                <strong>{formatPercent(config.weights.ai, 0)}</strong>
              </div>
              <div className="mt-2 flex items-center justify-between gap-3">
                <span>Hệ chuyên gia</span>
                <strong>{formatPercent(config.weights.expert, 0)}</strong>
              </div>
              <p className="mt-3 leading-relaxed text-muted-foreground">
                Luật chỉ được trộn khi đồng thuận với AI và đã đạt ngưỡng chất lượng.
              </p>
            </div>

            <Button
              className="h-12 w-full cursor-pointer text-base shadow-md shadow-primary/20"
              disabled={loading}
              onClick={submit}
              size="lg"
            >
              {loading ? (
                <>
                  <LoaderCircle aria-hidden="true" className="animate-spin" />
                  Đang phân tích
                </>
              ) : (
                <>
                  <Sparkles aria-hidden="true" />
                  Phân tích Top-3
                </>
              )}
            </Button>
            <Button
              className="h-11 w-full cursor-pointer"
              render={<a href="#recommendation-history" />}
              variant="outline"
            >
              <History aria-hidden="true" />
              Xem lịch sử gần đây
            </Button>
          </CardContent>
        </Card>
      </aside>
    </div>
  )
}

function RecommendationResultView({ response }: { response: RecommendationResponse }) {
  const { result, comparison } = response
  const majorNameByKey = new Map(
    result.ranking.map((item) => [item.major.trim().toUpperCase(), item.major_vi]),
  )
  const displayMajor = (major: string | null) => {
    if (!major) return "Không đủ bằng chứng"
    return majorNameByKey.get(major.trim().toUpperCase()) || major
  }
  const chartData = result.ranking.map((item) => ({
    name: item.major_vi,
    "Điểm xếp hạng": Math.round(item.final_score * 1000) / 10,
    AI: Math.round(item.ai_score * 1000) / 10,
    "Chuyên gia": Math.round(item.expert_score * 1000) / 10,
  }))

  return (
    <section aria-labelledby="result-title" id="recommendation-result" tabIndex={-1}>
      <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold text-primary">Bước 3 · Kết quả</p>
          <h2 className="mt-1 font-heading text-4xl font-bold" id="result-title">Top-3 chuyên ngành</h2>
        </div>
        {result.expert_applied && (
          <Badge className="w-fit gap-1.5" variant="secondary">
            <CheckCircle2 aria-hidden="true" /> AI và luật đồng thuận
          </Badge>
        )}
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {result.top_recommendations.map((item, index) => (
          <Card
            className={index === 0 ? "border-primary/50 bg-primary/5 shadow-lg shadow-primary/10" : "border-border/80 bg-card/95"}
            key={item.major}
          >
            <CardContent className="p-5 sm:p-6">
              <div className="flex items-center justify-between gap-4">
                <Badge variant={index === 0 ? "default" : "outline"}>Hạng {index + 1}</Badge>
                <span className="font-heading text-3xl font-bold text-primary tabular-nums">{formatPercent(item.final_score)}</span>
              </div>
              <h3 className="mt-5 min-h-16 font-heading text-2xl font-bold leading-tight">{item.major_vi}</h3>
              <Progress className="mt-5" value={item.final_score * 100} />
              <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                <div className="rounded-lg bg-muted/70 p-3"><span className="block text-muted-foreground">AI</span><strong>{formatPercent(item.ai_score)}</strong></div>
                <div className="rounded-lg bg-muted/70 p-3"><span className="block text-muted-foreground">Chuyên gia</span><strong>{formatPercent(item.expert_score)}</strong></div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <p className="mt-5 max-w-4xl text-sm leading-relaxed text-muted-foreground">
        Điểm số phản ánh mức tương đồng với dữ liệu lịch sử và được dùng để xếp hạng. Kết quả không thay thế sở thích, mục tiêu nghề nghiệp hoặc trao đổi với cố vấn.
      </p>

      <Tabs className="mt-8 min-w-0 max-w-full" defaultValue="chart">
        <TabsList className="h-auto w-full max-w-full justify-start overflow-x-auto overflow-y-hidden py-1" variant="line">
          <TabsTrigger className="min-h-11 px-3" value="chart"><BarChart3 />Biểu đồ</TabsTrigger>
          <TabsTrigger className="min-h-11 px-3" value="explain"><BrainCircuit />Giải thích</TabsTrigger>
          <TabsTrigger className="min-h-11 px-3" value="rules"><Scale />Luật kích hoạt</TabsTrigger>
          <TabsTrigger className="min-h-11 px-3" value="compare"><BookOpenCheck />Đối chiếu</TabsTrigger>
        </TabsList>

        <TabsContent className="pt-5" value="chart">
          <Card>
            <CardHeader><CardTitle className="font-heading text-2xl">So sánh điểm xếp hạng</CardTitle></CardHeader>
            <CardContent>
              <div aria-label="Biểu đồ cột so sánh điểm của bảy chuyên ngành" className="h-[420px] w-full">
                <ResponsiveContainer height="100%" width="100%">
                  <BarChart data={chartData} layout="vertical" margin={{ left: 12, right: 24 }}>
                    <CartesianGrid horizontal={false} stroke="var(--border)" />
                    <XAxis domain={[0, 100]} tickFormatter={(value) => `${value}%`} type="number" />
                    <YAxis dataKey="name" hide type="category" />
                    <Tooltip formatter={(value) => `${value}%`} />
                    <Legend />
                    <Bar dataKey="Điểm xếp hạng" fill="var(--chart-1)" radius={[0, 6, 6, 0]} />
                    <Bar dataKey="AI" fill="var(--chart-3)" radius={[0, 6, 6, 0]} />
                    <Bar dataKey="Chuyên gia" fill="var(--chart-2)" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-6 overflow-x-auto">
                <Table>
                  <TableHeader><TableRow><TableHead>Chuyên ngành</TableHead><TableHead>AI</TableHead><TableHead>Chuyên gia</TableHead><TableHead>Kết hợp</TableHead></TableRow></TableHeader>
                  <TableBody>
                    {result.ranking.map((item) => (
                      <TableRow key={item.major}><TableCell className="font-medium">{item.major_vi}</TableCell><TableCell>{formatPercent(item.ai_score)}</TableCell><TableCell>{formatPercent(item.expert_score)}</TableCell><TableCell className="font-semibold">{formatPercent(item.final_score)}</TableCell></TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent className="pt-5" value="explain">
          <div className="grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Cách hệ thống suy luận</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                {result.explanations.map((line, index) => (
                  <div className="flex gap-3" key={`${index}-${line}`}><ChevronRight className="mt-1 size-4 shrink-0 text-primary" /><p>{line}</p></div>
                ))}
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle className="font-heading text-2xl">Môn quan trọng toàn cục</CardTitle></CardHeader>
              <CardContent className="space-y-5">
                {result.top_features.map((feature) => (
                  <div key={feature.course}>
                    <div className="mb-2 flex items-center justify-between gap-3"><span className="font-medium">{feature.course_vi}</span><span className="tabular-nums">{formatNumber(feature.score)} điểm</span></div>
                    <Progress value={feature.importance * 100} />
                    <p className="mt-1 text-xs text-muted-foreground">Importance {formatNumber(feature.importance, 3)}</p>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent className="pt-5" value="rules">
          <div className="grid gap-4">
            {result.fired_rules.length ? result.fired_rules.map((rule) => (
              <Card key={rule.rule_id}>
                <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-start sm:justify-between">
                  <div><Badge variant="outline">Luật #{rule.rule_id}</Badge><h3 className="mt-3 font-heading text-xl font-bold">{rule.name}</h3><p className="mt-1 text-muted-foreground">{rule.description}</p></div>
                  <Badge className="shrink-0" variant={rule.action_type === "exclude" ? "destructive" : "secondary"}>{rule.action_type === "exclude" ? "Loại trừ" : `Cộng ${formatPercent(rule.weight, 0)}`}</Badge>
                </CardContent>
              </Card>
            )) : (
              <Card><CardContent className="p-8 text-center text-muted-foreground">Không có luật đạt chuẩn được kích hoạt với bộ điểm này.</CardContent></Card>
            )}
          </div>
        </TabsContent>

        <TabsContent className="pt-5" value="compare">
          <Card>
            <CardHeader><CardTitle className="font-heading text-2xl">Kết quả theo từng phương pháp</CardTitle></CardHeader>
            <CardContent className="grid gap-4 md:grid-cols-3">
              {[
                ["Chỉ Random Forest", displayMajor(comparison.ai_only)],
                ["Chỉ hệ chuyên gia", displayMajor(comparison.expert_only)],
                ["Kết quả Hybrid", displayMajor(comparison.hybrid)],
              ].map(([method, major]) => (
                <div className="rounded-xl border bg-muted/35 p-5" key={method}><p className="text-sm text-muted-foreground">{method}</p><p className="mt-2 font-heading text-xl font-bold">{major}</p></div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </section>
  )
}
